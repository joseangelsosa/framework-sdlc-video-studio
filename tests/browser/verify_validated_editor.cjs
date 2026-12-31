// Ejecutar con Playwright y un servidor Video Studio de prueba desechable.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_EXECUTABLE||undefined,args:['--no-proxy-server']});
 const page=await browser.newPage({viewport:{width:1440,height:900},baseURL:process.env.VIDEO_STUDIO_URL||'http://127.0.0.1:18889'});
 await page.addInitScript(()=>{
   window.testMediaPlayed=[];
   const play=HTMLMediaElement.prototype.play;
   HTMLMediaElement.prototype.play=function(...args){
     const result=play.apply(this,args);
     result?.then(()=>window.testMediaPlayed.push(this)).catch(()=>{});
     return result;
   };
 });
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 try {
  const reset=await page.request.post('/api/action',{headers:{'X-Video-Studio':'1'},
    data:{name:'new',data:{title:'Preparación de prueba'}}});
  assert.equal(reset.status(),200);
  const saved=await page.request.post('/api/save',{headers:{'X-Video-Studio':'1'}});
  assert.equal(saved.status(),200);
  await page.goto(process.env.VIDEO_STUDIO_URL||'http://127.0.0.1:18889');
  await page.getByText('Nuevo',{exact:true}).click();
  await page.getByRole('button',{name:'Edición manual',exact:true}).click();
  await page.getByRole('textbox',{name:'Título del vídeo',exact:true}).fill('Prueba integrada');
  await page.getByRole('button',{name:'Guardar',exact:true}).click();
  await page.getByRole('button',{name:'Añadir bloque',exact:true}).last().click();
  await page.locator('.clip.image').first().waitFor();
  const chooserCancel=page.waitForEvent('filechooser');
  await page.getByRole('button',{name:'Abrir',exact:true}).click();
  await (await chooserCancel).setFiles([]);
  assert.equal(await page.locator('#panelDialog').evaluate(el=>el.open),false);
  assert.equal(await page.locator('#confirmDialog').evaluate(el=>el.open),false);
  await page.locator('header').getByRole('button',{name:'Subtítulos',exact:true}).click();
  assert.equal(await page.locator('#panelTitle').innerText(),'Subtítulos de voz');
  await page.locator('#cancelPanel').click();
  await page.locator('.clip.image').first().click();
  assert.ok(await page.locator('#inspectorBody').innerText());
  await page.locator('#propLength').fill('4');
  await page.locator('#propLength').press('Tab');
  await page.getByRole('button',{name:'Configuración de aplicación'}).click();
  await page.locator('#cancelPanel').click();
  await page.locator('#undo').click();
  await page.locator('#redo').click();
  const state=await (await page.request.get('/api/state')).json();
  const scene=state.clips.find(c=>c.type==='image').group;
  const headers={'X-Video-Studio':'1'};
  const png=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAI0lEQVR4nGNkYGhgIAUwkaSaYVQDcYCJSHVwMKqBGEByKAEAup8AoAnpagsAAAAASUVORK5CYII=','base64');
  let upload=await page.request.post('/api/upload?'+new URLSearchParams({kind:'image',filename:'imagen.png',scene}),{headers,data:png});
  assert.equal(upload.status(),200,await upload.text());
  const rate=24000, samples=rate*3, wav=Buffer.alloc(44+samples*2);
  wav.write('RIFF',0);wav.writeUInt32LE(36+samples*2,4);wav.write('WAVEfmt ',8);
  wav.writeUInt32LE(16,16);wav.writeUInt16LE(1,20);wav.writeUInt16LE(1,22);
  wav.writeUInt32LE(rate,24);wav.writeUInt32LE(rate*2,28);wav.writeUInt16LE(2,32);
  wav.writeUInt16LE(16,34);wav.write('data',36);wav.writeUInt32LE(samples*2,40);
  for(let i=0;i<samples;i++) wav.writeInt16LE(Math.round(1000*Math.sin(2*Math.PI*440*i/rate)),44+i*2);
  upload=await page.request.post('/api/upload?'+new URLSearchParams({kind:'audio',filename:'voz.wav',scene}),{headers,data:wav});
  assert.equal(upload.status(),200,await upload.text());
  await page.reload();
  await page.waitForFunction(()=>{const img=document.querySelector('#frame');return img.complete&&img.naturalWidth===16;});
  await page.locator('#play').click();
  await page.waitForFunction(()=>window.testMediaPlayed.some(m=>!m.paused&&m.currentTime>0.1));
  await page.locator('#play').click();
  assert.equal(await page.locator('#play').getAttribute('aria-label'),'Reproducir');
  await page.locator('#toStart').click();
  const replacement=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAACAAAAAQCAIAAAD4YuoOAAAAJUlEQVR4nGP8z0BbwERj8xlGLSAIRoOIIBgNIoJgNIgIgqEfRABwWwEf8KXAjQAAAABJRU5ErkJggg==','base64');
  upload=await page.request.post('/api/upload?'+new URLSearchParams({kind:'image',filename:'otra.png',scene}),{headers,data:replacement});
  assert.equal(upload.status(),200,await upload.text());
  await page.reload();
  await page.waitForFunction(()=>document.querySelector('#frame').naturalWidth===32);
  const action=async(name,data={})=>{
    const r=await page.request.post('/api/action',{headers,data:{name,data}});
    assert.equal(r.status(),200,await r.text());return r.json();
  };
  let next=await action('block');
  const visuals=next.clips.filter(c=>c.type==='image').sort((a,b)=>a.start-b.start);
  const [left,right]=visuals;
  upload=await page.request.post('/api/upload?'+new URLSearchParams({kind:'image',filename:'segunda.png',scene:right.group}),{headers,data:png});
  assert.equal(upload.status(),200,await upload.text());
  await action('seek',{frame:right.start+4});
  await page.reload();
  await page.waitForFunction(()=>!!document.querySelector('.previous-visual'));
  const opacity=Number(await page.locator('#frame').evaluate(el=>el.style.opacity));
  assert.ok(opacity>0&&opacity<1);
  await action('dissolve',{left:left.id,right:right.id});
  await page.reload();
  assert.equal(await page.locator('.previous-visual').count(),0);
  await page.locator('#toStart').click();
  await page.getByRole('button',{name:'Guardar proyecto',exact:true}).click();
  const download=page.waitForEvent('download');
  await page.locator('#savePanel').click();
  const archive=await download;
  assert.match(archive.suggestedFilename(),/\.zip$/);
  const choosing=page.waitForEvent('filechooser');
  await page.getByRole('button',{name:'Abrir',exact:true}).click();
  const chooser=await choosing;
  const reopening=page.waitForResponse(r=>r.url().includes('/api/upload?')&&r.url().includes('kind=open'));
  await chooser.setFiles(await archive.path());
  assert.equal((await reopening).status(),200);
  await page.waitForFunction(()=>document.querySelector('.project-name strong').textContent==='Prueba integrada');
  await page.locator('#play').click();
  await page.getByText('Nuevo',{exact:true}).click();
  await page.getByRole('button',{name:'Edición manual',exact:true}).click();
  await page.getByRole('textbox',{name:'Título del vídeo',exact:true}).fill('Segundo proyecto');
  await page.getByRole('button',{name:'Guardar',exact:true}).click();
  assert.equal(await page.locator('#play').getAttribute('aria-label'),'Reproducir');
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'video-studio-browser-'));
  try {
    const video=path.join(tmp,'prueba.mp4');
    execFileSync(process.env.FFMPEG||'ffmpeg',['-v','error','-y','-f','lavfi','-i','testsrc2=size=320x180:rate=30',
      '-f','lavfi','-i','sine=frequency=440:sample_rate=24000','-t','3','-c:v','libx264','-threads','1',
      '-pix_fmt','yuv420p','-c:a','aac',video]);
    upload=await page.request.post('/api/upload?'+new URLSearchParams({kind:'video',filename:'prueba.mp4'}),
      {headers,data:fs.readFileSync(video)});
    assert.equal(upload.status(),200,await upload.text());
    await action('seek',{frame:45});
    await page.reload();
    await page.waitForFunction(()=>{const v=document.querySelector('video.current-visual');
      return v&&v.readyState>=2&&Math.abs(v.currentTime-1.5)<.05;});
    await page.locator('#play').click();
    await page.waitForFunction(()=>window.testMediaPlayed.some(m=>m.tagName==='VIDEO'&&!m.paused&&m.currentTime>1.6)
      &&window.testMediaPlayed.some(m=>m.tagName==='AUDIO'&&!m.paused&&m.currentTime>1.6));
    await page.locator('#play').click();
  } finally {fs.rmSync(tmp,{recursive:true,force:true});}
  await page.setViewportSize({width:390,height:844});
  assert.deepEqual(errors,[]);
  console.log('Editor validado: inicio, edición, historial, reproducción y ZIP.');
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
