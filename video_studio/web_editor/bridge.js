/* Transporte local. Los gestos se confirman al terminar, fuera del arrastre. */
(() => {
  const files = new Map();
  document.addEventListener('change', e => {
    if (e.target.matches('input[type=file][data-field]'))
      files.set(e.target.dataset.field, e.target.files[0]);
  }, true);
  function get(path) {
    const xhr=new XMLHttpRequest();xhr.open('GET',path,false);xhr.send();
    if(xhr.status>=400) throw Error('No se pudieron cargar los datos');
    return JSON.parse(xhr.responseText);
  }
  function request(path, body) {
    const xhr = new XMLHttpRequest();
    xhr.open('POST', path, false);
    xhr.setRequestHeader('Content-Type', 'application/json');
    xhr.setRequestHeader('X-Video-Studio', '1');
    xhr.send(JSON.stringify(body));
    const data = JSON.parse(xhr.responseText || '{}');
    if (xhr.status >= 400) throw Error(data.detail || data.error || 'Operación fallida');
    return data;
  }
  async function upload(kind, key, scene, frame, replacement={}) {
    const file = files.get(key);
    if (!file) throw Error('Selecciona un archivo');
    const params = new URLSearchParams({kind, filename:file.name, scene:scene||'', frame:String(frame||0)});
    if(replacement.replaceToken) params.set('replaceToken',replacement.replaceToken);
    if(replacement.discard) params.set('discard','true');
    const response = await fetch('/api/upload?'+params, {method:'POST',
      headers:{'X-Video-Studio':'1'}, body:file});
    const result = await response.json();
    if (!response.ok) throw Error(result.detail || 'No se pudo importar');
    files.delete(key);
    return result;
  }
  async function download() {
    const response = await fetch('/api/save', {method:'POST',headers:{'X-Video-Studio':'1'}});
    if (!response.ok) throw Error((await response.json()).detail || 'No se pudo guardar');
    const blob = await response.blob(), url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href=url;
    const disposition=response.headers.get('content-disposition')||'';
    const encoded=disposition.match(/filename\*=utf-8''([^;]+)/i)?.[1];
    const plain=disposition.match(/filename="([^"]+)"/i)?.[1];
    a.download=encoded?decodeURIComponent(encoded):(plain||'proyecto.zip');
    a.click(); setTimeout(()=>URL.revokeObjectURL(url), 1000);
  }
  let preparedFile=null, preparationId=null;
  async function prepare() {
    const file=files.get('originalFile');
    if(!file) {if(preparationId) return preparationId; throw Error('Selecciona el vídeo original');}
    if(file===preparedFile&&preparationId) return preparationId;
    const r=await fetch('/api/prepare?'+new URLSearchParams({filename:file.name}),
      {method:'POST',headers:{'X-Video-Studio':'1'},body:file});
    const result=await r.json();if(!r.ok) throw Error(result.detail||'Vídeo inválido');
    preparedFile=file;preparationId=result.id;return preparationId;
  }
  async function packageDownload(variant, values) {
    const id=await prepare();
    const r=await fetch('/api/prepare-package',{method:'POST',headers:{'Content-Type':'application/json','X-Video-Studio':'1'},
      body:JSON.stringify({id,variant,profile:values.sessionProfile,policy:values.policy})});
    if(!r.ok) throw Error((await r.json()).detail||'No se pudo preparar el paquete');
    const blob=await r.blob(), url=URL.createObjectURL(blob), a=document.createElement('a');
    a.href=url;a.download=variant==='proxy'?'VideoStudio-analisis.mp4':'VideoStudio-IA.zip';a.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  async function importSession(replacement={}) {
    const id=await prepare(), file=files.get('fileName');
    if(!file) throw Error('Selecciona el ZIP de respuesta');
    const params=new URLSearchParams({id,...replacement});
    const r=await fetch('/api/import-session?'+params,{method:'POST',
      headers:{'X-Video-Studio':'1'},body:file});
    const result=await r.json();if(!r.ok) throw Error(result.detail||'ZIP inválido');return result;
  }
  async function capture(values, frame) {
    if(!navigator.mediaDevices?.getDisplayMedia) throw Error('Captura de pantalla no disponible');
    const stream=await navigator.mediaDevices.getDisplayMedia({video:true,audio:false});
    try {
      const video=document.createElement('video');video.srcObject=stream;video.muted=true;
      await video.play();
      const canvas=document.createElement('canvas'), ctx=canvas.getContext('2d');
      const partial=values.captureArea==='Región parcial';
      const x=partial?Math.min(99,Number(values.regionX)||0)/100:0;
      const y=partial?Math.min(99,Number(values.regionY)||0)/100:0;
      const w=partial?Math.min(1-x,Number(values.regionW)/100):1;
      const h=partial?Math.min(1-y,Number(values.regionH)/100):1;
      canvas.width=Math.max(2,Math.floor(video.videoWidth*w));canvas.height=Math.max(2,Math.floor(video.videoHeight*h));
      const draw=()=>ctx.drawImage(video,video.videoWidth*x,video.videoHeight*y,video.videoWidth*w,video.videoHeight*h,
        0,0,canvas.width,canvas.height);
      draw();
      let blob,kind,filename;
      if(values.captureMode==='Vídeo sin audio') {
        const output=canvas.captureStream(30), recorder=new MediaRecorder(output);
        const chunks=[];recorder.ondataavailable=e=>{if(e.data.size) chunks.push(e.data);};
        const done=new Promise(resolve=>{recorder.onstop=()=>resolve(new Blob(chunks,{type:recorder.mimeType}));});
        const timer=setInterval(draw,33);recorder.start();
        // La grabación termina al dejar de compartir la superficie.
        await new Promise(resolve=>{stream.getVideoTracks()[0].addEventListener('ended',resolve,{once:true});
          const stop=document.createElement('button');stop.className='capture-stop';stop.textContent='Terminar captura';
          document.body.append(stop);stop.onclick=()=>{stop.remove();resolve();};
          stream.getVideoTracks()[0].addEventListener('ended',()=>stop.remove(),{once:true});});
        clearInterval(timer);recorder.stop();blob=await done;output.getTracks().forEach(t=>t.stop());
        kind='capture_video';filename='captura.webm';
      } else {
        blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));kind='image';filename='captura.png';
      }
      const params=new URLSearchParams({kind,filename,frame:String(frame||0)});
      const r=await fetch('/api/upload?'+params,{method:'POST',headers:{'X-Video-Studio':'1'},body:blob});
      const result=await r.json();if(!r.ok) throw Error(result.detail||'Captura inválida');return result;
    } finally {stream.getTracks().forEach(t=>t.stop());}
  }
  window.realTransport = {get, request, upload, download, packageDownload, importSession, capture, prepare, clear:()=>{files.clear();preparedFile=null;preparationId=null;}};
})();
