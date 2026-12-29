/* Captura de una región autorizada por el navegador. */
(() => {
  let active = false;
  const style = document.createElement('style');
  style.textContent = `
    .vs-capture-dialog {background:#172033;color:#f8fafc;border:1px solid #64748b;border-radius:12px;
      padding:20px;max-width:96vw;max-height:94vh;overflow:auto;box-shadow:0 12px 40px #0008}
    .vs-capture-dialog::backdrop {background:#0009}
    .vs-capture-dialog h2 {font-size:20px;font-weight:600;margin:0 0 12px}
    .vs-capture-dialog p {margin:8px 0 14px}
    .vs-capture-buttons {display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
    .vs-capture-dialog button,.vs-capture-float button {border:1px solid #64748b;border-radius:8px;
      padding:8px 14px;background:#334155;color:white;cursor:pointer}
    .vs-capture-dialog button:focus-visible,.vs-capture-float button:focus-visible {outline:2px solid #38bdf8}
    .vs-capture-region {position:relative;display:block;width:fit-content;max-width:88vw;line-height:0;touch-action:none;cursor:crosshair}
    .vs-capture-region canvas {display:block;max-width:88vw;max-height:70vh;width:auto;height:auto}
    .vs-capture-box {position:absolute;display:none;border:2px solid #38bdf8;background:#38bdf82a;
      pointer-events:none;box-sizing:border-box}
    .vs-capture-adjust {position:absolute;border:2px solid #38bdf8;background:#38bdf81c;
      box-sizing:border-box;cursor:move;touch-action:none}
    .vs-capture-adjust button {position:absolute;width:18px;height:18px;padding:0;border:2px solid white;
      border-radius:3px;background:#0284c7;touch-action:none}
    .vs-capture-adjust [data-corner="tl"] {left:0;top:0;transform:translate(-50%,-50%);cursor:nwse-resize}
    .vs-capture-adjust [data-corner="tr"] {right:0;top:0;transform:translate(50%,-50%);cursor:nesw-resize}
    .vs-capture-adjust [data-corner="bl"] {left:0;bottom:0;transform:translate(-50%,50%);cursor:nesw-resize}
    .vs-capture-adjust [data-corner="br"] {right:0;bottom:0;transform:translate(50%,50%);cursor:nwse-resize}
    .vs-capture-float {position:fixed;top:12px;right:12px;z-index:99999;background:#172033;color:white;
      border-radius:10px;padding:8px;display:flex;align-items:center;gap:8px;box-shadow:0 3px 14px #0008}
  `;
  document.head.appendChild(style);

  function dialog(title) {
    const d = document.createElement('dialog');
    d.className = 'vs-capture-dialog';
    const heading = document.createElement('h2');
    heading.textContent = title;
    d.appendChild(heading);
    document.body.appendChild(d);
    d.showModal();
    return d;
  }
  function button(parent, label, action) {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = label;
    b.addEventListener('click', action);
    parent.appendChild(b);
    return b;
  }
  function paragraph(parent, label) {
    const p = document.createElement('p'); p.textContent = label; parent.appendChild(p); return p;
  }
  function close(d) { if (d?.isConnected) { d.close(); d.remove(); } }
  function error(message) {
    const d = dialog('Captura de pantalla');
    paragraph(d, message);
    const row = document.createElement('div'); row.className = 'vs-capture-buttons'; d.appendChild(row);
    button(row, 'Cerrar', () => close(d));
    d.addEventListener('cancel', () => d.remove());
  }
  function stopTracks(stream) { stream?.getTracks().forEach(t => t.stop()); }
  async function upload(target, blob, extension) {
    const canvas = document.querySelector('.vs-canvas[data-upload-token]');
    if (!canvas || canvas.dataset.uploadToken !== target.token) {
      error('El proyecto cambió o la carga no es válida'); return;
    }
    const form = new FormData();
    form.append('file', blob, 'vscapture-'+target.token+'-'+target.frame+'.'+extension);
    try {
      const response = await fetch((window.path_prefix || '') + target.url, {method:'POST', body:form});
      if (!response.ok) throw Error('HTTP '+response.status);
    } catch (e) { error('No se pudo enviar el archivo: '+e.message); }
  }
  function chooseRegion(video, mode, onSelect, onCancel) {
    const d = dialog('Seleccionar región');
    paragraph(d, 'Arrastra sobre la superficie compartida y suelta para confirmar.');
    const area = document.createElement('div'); area.className = 'vs-capture-region'; d.appendChild(area);
    const frozen = document.createElement('canvas');
    frozen.width = video.videoWidth; frozen.height = video.videoHeight;
    frozen.getContext('2d').drawImage(video, 0, 0);
    area.appendChild(frozen);
    const box = document.createElement('div'); box.className = 'vs-capture-box'; area.appendChild(box);
    const row = document.createElement('div'); row.className = 'vs-capture-buttons'; d.appendChild(row);
    const cancel = () => { close(d); onCancel(); };
    button(row, 'Cancelar', cancel);
    d.addEventListener('cancel', e => { e.preventDefault(); cancel(); });
    let origin = null;
    const point = e => {
      const r = frozen.getBoundingClientRect();
      return {x:Math.max(0, Math.min(r.width, e.clientX-r.left)),
              y:Math.max(0, Math.min(r.height, e.clientY-r.top)), r};
    };
    const rect = p => ({x:Math.min(origin.x,p.x), y:Math.min(origin.y,p.y),
                        w:Math.abs(p.x-origin.x), h:Math.abs(p.y-origin.y)});
    frozen.addEventListener('pointerdown', e => {
      if (e.button !== 0 || origin) return;
      e.preventDefault(); origin = point(e); frozen.setPointerCapture(e.pointerId);
    });
    frozen.addEventListener('pointermove', e => {
      if (!origin) return;
      const r = rect(point(e));
      Object.assign(box.style, {display:'block',left:r.x+'px',top:r.y+'px',width:r.w+'px',height:r.h+'px'});
    });
    frozen.addEventListener('pointerup', e => {
      if (!origin) return;
      const p = point(e), r = rect(p);
      origin = null; box.style.display = 'none';
      if (r.w < 2 || r.h < 2) return;
      const x = Math.floor(r.x * frozen.width / p.r.width);
      const y = Math.floor(r.y * frozen.height / p.r.height);
      const right = Math.min(frozen.width, Math.ceil((r.x+r.w)*frozen.width/p.r.width));
      const bottom = Math.min(frozen.height, Math.ceil((r.y+r.h)*frozen.height/p.r.height));
      close(d);
      onSelect({x,y,w:right-x,h:bottom-y}, frozen);
    });
    frozen.addEventListener('pointercancel', () => { origin = null; box.style.display = 'none'; });
    return cancel;
  }
  function adjustRegion(video, onSelect, onCancel) {
    const d = dialog('Ajustar región de vídeo');
    paragraph(d, 'Mueve las cuatro esquinas o arrastra el marco. Confirma para empezar a grabar.');
    const area = document.createElement('div'); area.className = 'vs-capture-region'; d.appendChild(area);
    const frozen = document.createElement('canvas');
    frozen.width = video.videoWidth; frozen.height = video.videoHeight;
    frozen.getContext('2d').drawImage(video, 0, 0); area.appendChild(frozen);
    const box = document.createElement('div'); box.className = 'vs-capture-adjust'; area.appendChild(box);
    let bounds = {left:0.1, top:0.1, right:0.9, bottom:0.9}, drag = null;
    const clamp = (v, min, max) => Math.max(min, Math.min(max, v));
    const minX = Math.min(1, Math.max(2/frozen.width, 0.005));
    const minY = Math.min(1, Math.max(2/frozen.height, 0.005));
    function paint() {
      Object.assign(box.style, {left:bounds.left*100+'%', top:bounds.top*100+'%',
        width:(bounds.right-bounds.left)*100+'%', height:(bounds.bottom-bounds.top)*100+'%'});
    }
    function resize(corner, x, y) {
      if (corner.includes('l')) bounds.left = clamp(x, 0, bounds.right-minX);
      if (corner.includes('r')) bounds.right = clamp(x, bounds.left+minX, 1);
      if (corner.includes('t')) bounds.top = clamp(y, 0, bounds.bottom-minY);
      if (corner.includes('b')) bounds.bottom = clamp(y, bounds.top+minY, 1);
    }
    for (const [corner, label] of [['tl','Esquina superior izquierda'],['tr','Esquina superior derecha'],
                                   ['bl','Esquina inferior izquierda'],['br','Esquina inferior derecha']]) {
      const handle = document.createElement('button'); handle.type = 'button';
      handle.dataset.corner = corner; handle.setAttribute('aria-label', label); box.appendChild(handle);
      handle.addEventListener('keydown', e => {
        const delta = {ArrowLeft:[-0.01,0],ArrowRight:[0.01,0],ArrowUp:[0,-0.01],ArrowDown:[0,0.01]}[e.key];
        if (!delta) return;
        e.preventDefault();
        resize(corner, (corner.includes('l') ? bounds.left : bounds.right)+delta[0],
                       (corner.includes('t') ? bounds.top : bounds.bottom)+delta[1]); paint();
      });
    }
    box.addEventListener('pointerdown', e => {
      if (e.button !== 0 || drag) return;
      e.preventDefault();
      const corner = e.target.dataset.corner;
      drag = {corner, x:e.clientX, y:e.clientY, bounds:{...bounds}, pointer:e.pointerId};
      box.setPointerCapture(e.pointerId);
    });
    box.addEventListener('pointermove', e => {
      if (!drag || drag.pointer !== e.pointerId) return;
      const r = frozen.getBoundingClientRect();
      const dx = (e.clientX-drag.x)/r.width, dy = (e.clientY-drag.y)/r.height;
      bounds = {...drag.bounds};
      if (drag.corner) {
        resize(drag.corner, (drag.corner.includes('l') ? bounds.left : bounds.right)+dx,
                            (drag.corner.includes('t') ? bounds.top : bounds.bottom)+dy);
      } else {
        const x = clamp(dx, -bounds.left, 1-bounds.right), y = clamp(dy, -bounds.top, 1-bounds.bottom);
        bounds.left += x; bounds.right += x; bounds.top += y; bounds.bottom += y;
      }
      paint();
    });
    const endDrag = () => { drag = null; };
    box.addEventListener('pointerup', endDrag); box.addEventListener('pointercancel', endDrag);
    const row = document.createElement('div'); row.className = 'vs-capture-buttons'; d.appendChild(row);
    const cancel = () => { close(d); onCancel(); };
    button(row, 'Confirmar región', () => {
      const x = Math.floor(bounds.left*frozen.width), y = Math.floor(bounds.top*frozen.height);
      const right = Math.min(frozen.width, Math.ceil(bounds.right*frozen.width));
      const bottom = Math.min(frozen.height, Math.ceil(bounds.bottom*frozen.height));
      close(d); onSelect({x,y,w:right-x,h:bottom-y}, frozen);
    });
    button(row, 'Cancelar', cancel);
    d.addEventListener('cancel', e => { e.preventDefault(); cancel(); });
    paint(); return cancel;
  }
  async function start(mode, target) {
    if (!navigator.mediaDevices?.getDisplayMedia) {
      active = false; error('La captura requiere un navegador compatible y una conexión segura o localhost.'); return;
    }
    let stream, video, cancelSelection, recorder, timer, floating, discarded = false;
    const cleanup = () => {
      clearInterval(timer); floating?.remove(); stopTracks(stream);
      if (video) { video.pause(); video.srcObject = null; video.remove(); }
      active = false;
    };
    try {
      // Debe ejecutarse directamente desde el clic que elige el tipo.
      stream = await navigator.mediaDevices.getDisplayMedia({video:true, audio:false});
      video = document.createElement('video'); video.muted = true; video.playsInline = true;
      video.srcObject = stream;
      await video.play();
      if (!video.videoWidth || !video.videoHeight) throw Error('La superficie no tiene imagen disponible');
      const track = stream.getVideoTracks()[0];
      track.addEventListener('ended', () => {
        discarded = true;
        if (recorder && recorder.state !== 'inactive') recorder.stop();
        else { cancelSelection?.(); cleanup(); }
        error('Se interrumpió la superficie compartida');
      }, {once:true});
      const onCancel = () => { discarded = true; cleanup(); };
      const useRegion = (region, frozen) => {
        try {
          const output = document.createElement('canvas');
          output.width = region.w; output.height = region.h;
          const ctx = output.getContext('2d');
          if (mode === 'image') {
            ctx.drawImage(frozen, region.x,region.y,region.w,region.h,0,0,region.w,region.h);
            cleanup();
            output.toBlob(blob => blob ? upload(target, blob, 'png') : error('No se pudo crear la imagen'), 'image/png');
            return;
          }
          if (!window.MediaRecorder || !output.captureStream) throw Error('La grabación no está disponible en este navegador');
          const mime = ['video/webm;codecs=vp8','video/webm','video/mp4'].find(t => MediaRecorder.isTypeSupported(t));
          if (!mime) throw Error('La grabación no está disponible en este navegador');
          const draw = () => {
            if (video.videoWidth !== frozen.width || video.videoHeight !== frozen.height) {
              discarded = true;
              if (recorder?.state === 'recording') recorder.stop();
              error('Cambió el tamaño de la superficie compartida');
              return;
            }
            ctx.drawImage(video,region.x,region.y,region.w,region.h,0,0,region.w,region.h);
          };
          draw();
          const cropped = output.captureStream(30);
          recorder = new MediaRecorder(cropped, {mimeType:mime});
          const chunks = [];
          let bytes = 0;
          recorder.ondataavailable = e => {
            bytes += e.data.size;
            if (bytes > 256 * 1024 * 1024) {
              discarded = true;
              if (recorder.state === 'recording') recorder.stop();
              error('La captura supera 256 MiB');
            } else if (e.data.size) chunks.push(e.data);
          };
          recorder.onerror = () => { discarded = true; if (recorder.state !== 'inactive') recorder.stop();
            else { stopTracks(cropped); cleanup(); } error('Falló la grabación'); };
          recorder.onstop = () => {
            stopTracks(cropped); cleanup();
            if (!discarded && chunks.length) {
              const type = recorder.mimeType || mime;
              upload(target, new Blob(chunks, {type}), type.includes('mp4') ? 'mp4' : 'webm');
            } else if (!discarded) error('No se pudo crear el vídeo');
          };
          recorder.start(1000);
          timer = setInterval(draw, 33);
          floating = document.createElement('div'); floating.className = 'vs-capture-float';
          const status = document.createElement('span'); status.textContent = 'Grabando pantalla'; floating.appendChild(status);
          button(floating, 'Detener', () => { if (recorder.state !== 'inactive') recorder.stop(); });
          button(floating, 'Cancelar', () => { discarded = true; if (recorder.state !== 'inactive') recorder.stop(); });
          document.body.appendChild(floating);
        } catch (e) { discarded = true; cleanup(); error(e.message); }
      };
      const full = {x:0, y:0, w:video.videoWidth, h:video.videoHeight};
      const dimensions = {width:video.videoWidth, height:video.videoHeight};
      if (mode === 'video-full') useRegion(full, dimensions);
      else if (mode === 'video-partial') cancelSelection = adjustRegion(video, useRegion, onCancel);
      else if (track.getSettings?.().displaySurface === 'window') useRegion(full, video);
      else cancelSelection = chooseRegion(video, mode, useRegion, onCancel);
    } catch (e) {
      cleanup();
      error(e.name === 'NotAllowedError' ? 'Se canceló o denegó el permiso de captura' : e.message);
    }
  }
  document.addEventListener('click', e => {
    if (!e.target.closest('[data-vs-screen-capture]')) return;
    if (active) return;
    const target = window.videoStudioCapturePosition?.();
    if (!target?.token || !target.url) return;
    active = true;
    const d = dialog('Captura de pantalla');
    paragraph(d, 'Elige qué quieres capturar. El vídeo se graba sin audio.');
    const row = document.createElement('div'); row.className = 'vs-capture-buttons'; d.appendChild(row);
    const select = mode => { close(d); start(mode, target); };
    const image = button(row, 'Imagen', () => select('image'));
    button(row, 'Vídeo', () => {
      close(d);
      const v = dialog('Tipo de grabación');
      paragraph(v, 'Elige una superficie completa o delimita una región.');
      const actions = document.createElement('div'); actions.className = 'vs-capture-buttons'; v.appendChild(actions);
      button(actions, 'Pantalla o ventana completa', () => { close(v); start('video-full', target); });
      button(actions, 'Área parcial', () => { close(v); start('video-partial', target); });
      button(actions, 'Cancelar', () => { close(v); active = false; });
      v.addEventListener('cancel', () => { v.remove(); active = false; });
    });
    button(row, 'Cancelar', () => { close(d); active = false; });
    d.addEventListener('cancel', () => { d.remove(); active = false; });
    image.focus();
  });
})();
