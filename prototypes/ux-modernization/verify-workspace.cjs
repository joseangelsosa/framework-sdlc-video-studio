const assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
async function main() {
  const browser=await chromium.launch({executablePath:process.env.CHROME_EXECUTABLE||undefined,args:['--no-proxy-server']});
  const page=await browser.newPage({viewport:{width:1440,height:900}}), errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.addInitScript(()=>{
    window.__sources=[];window.__stops=0;
    const start=AudioBufferSourceNode.prototype.start,stop=AudioBufferSourceNode.prototype.stop,
      connect=AudioBufferSourceNode.prototype.connect;
    AudioBufferSourceNode.prototype.connect=function(destination,...args){
      this.__gain=destination.gain;return connect.call(this,destination,...args);
    };
    AudioBufferSourceNode.prototype.start=function(...args){
      const samples=this.buffer.getChannelData(0).subarray(0,Math.floor(this.buffer.sampleRate*.09));
      window.__sources.push({kind:samples.some(x=>x!==0)?'music':'voice',gain:this.__gain});
      return start.apply(this,args);
    };
    AudioBufferSourceNode.prototype.stop=function(...args){window.__stops++;return stop.apply(this,args);};
  });
  const selected=()=>page.locator('.clip.selected').evaluateAll(es=>es.map(e=>e.dataset.id).sort());
  try {
    await page.goto(process.env.PROTOTYPE_URL||'http://127.0.0.1:8765');
    for(const id of ['i1','i2','i3']) await page.locator('[data-id='+id+']').click({modifiers:id==='i1'?[]:['Shift']});
    assert.deepEqual(await selected(),['i1','i2','i3']);
    await page.locator('[data-id=i2]').click({modifiers:['Shift']});
    assert.deepEqual(await selected(),['i1','i3']);
    await page.locator('[data-id=i1]').click();assert.deepEqual(await selected(),['i1']);
    await page.locator('[data-id=i2]').click();
    await page.locator('[data-id=i3]').click({modifiers:['Shift']});
    const old=await page.locator('[data-id=i3]').evaluate(e=>parseFloat(e.style.left));
    const b=await page.locator('[data-id=i3]').boundingBox();
    await page.mouse.move(b.x+b.width/2,b.y+b.height/2);await page.mouse.down();
    await page.mouse.move(b.x+b.width/2+20,b.y+b.height/2,{steps:5});await page.mouse.up();
    const moved=await page.locator('[data-id=i3]').evaluate(e=>parseFloat(e.style.left));
    assert.ok(moved>old,'La selección se mueve en conjunto');
    await page.locator('#undo').click();
    for(const panel of ['settings','language','help','about','coverage']) {
      const button=page.locator('.topbar [data-panel='+panel+']');
      assert.ok(await button.isVisible(),panel);await button.click();
      assert.ok(await page.locator('#panelDialog').evaluate(e=>e.open));await page.locator('#cancelPanel').click();
    }
    assert.equal(await page.locator('.track-row [data-command=toggleVideo]').count(),0);
    const history=await page.locator('.timeline-history').boundingBox(), tracks=await page.locator('#timelineScroll').boundingBox();
    assert.ok(history.width>=300&&history.x>=tracks.x+tracks.width-1);
    assert.ok(Number(await page.locator('#zoom').inputValue())<54);
    assert.equal(await page.locator('.ruler .tick').last().innerText(),'32s');
    assert.equal(await page.locator('#duration').innerText(),'00:18:00');
    await page.locator('[data-id=v1]').click();
    await page.locator('[data-visibility=voice]').click();
    assert.equal(await page.locator('.clip.selected').count(),0);
    await page.locator('#undo').click();
    assert.equal(await page.locator('[data-id=v1].selected').count(),1);

    await page.locator('[data-visibility=voice]').click();
    await page.locator('[data-asset=voice]').click();await page.locator('#addAsset').click();
    assert.equal(await page.locator('.clip.selected').count(),0);
    await page.locator('#undo').click();await page.locator('#undo').click();

    for(const [panel,track] of [['videoVolume','video_audio'],['musicVolume','music']]) {
      const row=page.locator('.track-row').filter({has:page.locator('[data-visibility='+track+']')});
      assert.equal(await row.locator('use[href="#i-volume"]').count(),1);
      const eye=page.locator('[data-visibility='+track+']');
      const prior=await eye.getAttribute('aria-pressed');
      await page.locator('[data-panel='+panel+']').click();
      assert.equal(await eye.getAttribute('aria-pressed'),prior);
      await page.locator('#cancelPanel').click();
    }
    await page.locator('#play').click();await page.waitForFunction(()=>window.__sources.length>=5);
    const before=await page.evaluate(()=>({count:window.__sources.length,stops:window.__stops,
      levels:window.__sources.map(s=>s.gain.value)}));
    await page.locator('[data-visibility=voice]').click();
    assert.equal(await page.locator('#play').getAttribute('aria-label'),'Pausar');
    const muted=await page.evaluate(()=>({count:window.__sources.length,stops:window.__stops,
      levels:window.__sources.map(s=>s.gain.value),kinds:window.__sources.map(s=>s.kind)}));
    assert.equal(muted.count,before.count);assert.equal(muted.stops,before.stops);
    muted.levels.forEach((v,i)=>assert.ok(Math.abs(v-(muted.kinds[i]==='voice'?0:before.levels[i]))<.001));
    await page.locator('[data-visibility=voice]').click();
    const restored=await page.evaluate(()=>window.__sources.map(s=>s.gain.value));
    restored.forEach((v,i)=>assert.ok(Math.abs(v-before.levels[i])<.001));
    await page.locator('[data-visibility=voice]').click();
    await page.locator('#export').click();await page.locator('#savePanel').click();
    assert.doesNotMatch(await page.locator('#exportMixSummary').innerText(),/Narración/);
    await page.locator('#cancelExport').click();
    await page.setViewportSize({width:390,height:844});
    for(const id of ['settings','language','help','about','coverage']) {
      const button=page.locator('.topbar [data-panel='+id+']');
      assert.ok(await button.isVisible(),id);await button.click();
      assert.ok(await page.locator('#panelDialog').evaluate(e=>e.open));await page.locator('#cancelPanel').click();
    }
    assert.deepEqual(errors,[]);
    console.log('Cabecera, selección y silencio verificados en Chrome.');
  } finally {await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
