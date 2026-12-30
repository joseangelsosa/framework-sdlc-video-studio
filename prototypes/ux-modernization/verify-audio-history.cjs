const assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
async function main() {
  const browser=await chromium.launch({executablePath:process.env.CHROME_EXECUTABLE||undefined,args:['--no-proxy-server']});
  const page=await browser.newPage({viewport:{width:1668,height:900}});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.addInitScript(()=>{
    window.__audioStarted=0;
    const start=AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start=function(...args){window.__audioStarted++;return start.apply(this,args);};
  });
  try {
    await page.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:8765');
    const history=await page.locator('.timeline-history').boundingBox();
    const tracks=await page.locator('#timelineScroll').boundingBox();
    assert.ok(history.x>=tracks.x+tracks.width-1);
    assert.ok(Math.abs(history.y-tracks.y)<2);
    await page.locator('#zoomIn').click();await page.locator('#zoomIn').click();
    const after=await page.locator('.timeline-history').boundingBox();
    assert.equal(after.width,history.width);assert.equal(after.x,history.x);
    const audio=await page.evaluate(async()=>{
      const ctx=new AudioContext(), out={};
      for(const kind of ['voice','music']) {
        const response=await fetch(kind+'-test.wav');
        const b=await ctx.decodeAudioData(await response.arrayBuffer()), s=b.getChannelData(0);
        let peak=0,quiet=0;
        for(let i=0;i<s.length;i++) {peak=Math.max(peak,Math.abs(s[i]));if(Math.abs(s[i])<.001) quiet++;}
        out[kind]={duration:b.duration,peak,quiet:quiet/s.length};
      }
      await ctx.close();return out;
    });
    assert.ok(audio.voice.peak>.1&&audio.voice.quiet>.15,'Voz con pausas y señal audible');
    assert.ok(audio.music.peak>.1&&audio.music.duration>=17.9,'Música decodificable');
    const voiceEye=page.locator('[data-visibility=voice]');
    await voiceEye.click();assert.equal(await voiceEye.getAttribute('aria-pressed'),'false');
    assert.equal(await page.locator('[data-id=v1]').count(),0);
    await page.locator('[data-visibility=music]').click();
    await page.locator('[data-visibility=video_audio]').click();
    await page.locator('[data-command=toggleSubtitle]').click();
    await page.locator('#play').click();
    const initial=await page.locator('#current').innerText();
    await page.waitForTimeout(500);
    assert.notEqual(await page.locator('#current').innerText(),initial);
    await voiceEye.click();assert.equal(await voiceEye.getAttribute('aria-pressed'),'true');
    const clock=await page.locator('#current').innerText();
    await page.waitForTimeout(350);
    assert.notEqual(await page.locator('#current').innerText(),clock);
    await page.locator('[data-command=toggleSubtitle]').click();
    await page.locator('[data-visibility=music]').click();
    assert.equal(await page.locator('#play').getAttribute('aria-label'),'Pausar');
    const before=await page.locator('#current').innerText();
    await page.waitForTimeout(300);
    assert.notEqual(await page.locator('#current').innerText(),before);
    await page.locator('.ruler').evaluate(el=>{
      const r=el.getBoundingClientRect();
      el.dispatchEvent(new PointerEvent('pointerdown',{clientX:r.left+18*Number(document.getElementById('zoom').value),clientY:r.top+10,bubbles:true}));
    });
    assert.equal(await page.locator('#current').innerText(),'00:18:00');
    assert.equal(await page.locator('#play').getAttribute('aria-label'),'Reproducir');
    await voiceEye.focus();await page.keyboard.press('Space');
    assert.equal(await voiceEye.getAttribute('aria-pressed'),'false');
    assert.equal(await page.evaluate(()=>document.activeElement.dataset.visibility),'voice');
    await page.setViewportSize({width:320,height:844});
    await page.locator('#timelineScroll').scrollIntoViewIfNeeded();
    const narrow=await page.locator('#timelineScroll').boundingBox();
    const label=await page.locator('.ruler-row .track-label').boundingBox();
    assert.ok(narrow.width-label.width>=80,'La regla sigue accesible en una ventana estrecha');
    await page.setViewportSize({width:1668,height:900});
    await page.route('**/music-test.wav',async route=>{
      await new Promise(resolve=>setTimeout(resolve,2500));await route.continue();
    });
    await page.reload();await page.locator('#play').click();
    await page.waitForFunction(()=>window.__audioStarted>0,null,{timeout:1800});
    await page.waitForFunction(()=>window.__audioStarted>=4,null,{timeout:6000});
    await page.locator('#play').click();
    assert.deepEqual(errors,[]);
    console.log('Audio, visibilidad e historial lateral verificados en Chrome.');
  } finally {await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
