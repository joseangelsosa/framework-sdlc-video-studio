const assert = require('node:assert/strict');
const fs = require('node:fs'), vm = require('node:vm');
const elements = [], requests = [];
let blocked = false;
class Audio {
  constructor() { this.readyState=4; this.duration=30; this.time=0; this.paused=true; this.seeks=0; this.pauses=0; }
  get currentTime() { return this.time; }
  set currentTime(value) { this.time=value; this.seeks++; }
  advance(seconds) { if (!this.paused) this.time += seconds; }
  play() {
    if (blocked && this.src === '/voice') return Promise.reject(Object.assign(new Error('blocked'), {name:'NotAllowedError'}));
    this.paused=false; this.plays=(this.plays || 0)+1; return Promise.resolve();
  }
  pause() { this.paused=true; this.pauses++; }
  removeAttribute(key) { delete this[key]; }
  load() {}
  remove() {}
}
const window = {navigator:{userAgent:'Mozilla/5.0 (Macintosh) AppleWebKit/605.1.15 Version/18.0 Safari/605.1.15'}};
const document = {createElement:()=>new Audio(), body:{appendChild:el=>elements.push(el)}};
vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'),
  {window, document, performance:{now:()=>1000}, setTimeout, clearTimeout, Date});
const engine = window.videoStudioNativeAudioFactory(r=>requests.push(r));
const plan = {token:'t', revision:'r', fps:30, audio:[
  {id:'voice', kind:'audio', url:'/voice', start:0, end:120, offset:15, volume:.8},
  {id:'music', kind:'music', url:'/music', start:0, end:300, offset:0, volume:.2},
  {id:'video', kind:'video_audio', url:'/video', start:60, end:120, offset:300, volume:.5}
]};
(async()=>{
  assert.equal(engine.clock(), null);
  const resumed = engine.resume();
  assert.equal(elements.length, 6);
  assert.ok(elements.every(e=>e.plays === 1)); // play síncrono en el gesto
  assert.equal(await resumed, true);
  assert.equal(engine.clock(), 1);
  assert.equal(engine.sync(plan,0,true,3).ready,true);
  assert.equal(requests[0].id,'video');
  engine.prepared('video','/video.wav');
  engine.setVolume(.5);
  assert.equal(engine.sync(plan,0,false,3).ready,true);
  const voice = elements.find(e=>e.src === '/voice');
  const music = elements.find(e=>e.src === '/music');
  assert.equal(voice.volume,.4); assert.equal(music.volume,.1);
  assert.equal(voice.currentTime,.5);
  assert.equal(voice.paused,false);
  engine.stop(); assert.equal(voice.paused,true);
  engine.sync(plan,60,true,3); engine.sync(plan,60,false,3);
  const video = elements.find(e=>e.src === '/video.wav');
  assert.equal(video.currentTime,0); assert.equal(video.volume,.25);
  engine.reset(); assert.ok(elements.every(e=>e.paused));
  assert.equal(engine.level(),null);
  // El reloj de medios puede avanzar más despacio que requestAnimationFrame.
  const continuous = {...plan, audio:plan.audio.slice(0,2).map(c=>({...c, end:900}))};
  engine.sync(continuous,0,true,3);
  engine.sync(continuous,0,false,3);
  await new Promise(resolve=>setImmediate(resolve));
  const active = elements.filter(e=>e.src === '/voice' || e.src === '/music');
  const counts = active.map(e=>[e.seeks,e.pauses,e.plays]);
  for (let frame=1; frame<300; frame++) {
    for (const e of active) {
      e.advance(.012);
      e.readyState = frame % 17 === 0 ? 1 : 4;
    }
    assert.equal(engine.sync(continuous,frame,false,3).ready,true);
  }
  assert.deepEqual(active.map(e=>[e.seeks,e.pauses,e.plays]),counts);
  engine.stop();
  engine.sync(continuous,90,true,3);
  assert.equal(voice.currentTime,3.5);
  engine.sync(continuous,90,false,3);
  assert.equal(voice.paused,false);
  engine.reset();
  blocked = true;
  const voiceOnly = {...plan, audio:[plan.audio[0]]};
  engine.sync(voiceOnly,0,true,3);
  engine.sync(voiceOnly,0,false,3);
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(engine.sync(voiceOnly,0,false,3).failedKind,'native-policy');
  engine.reset();
  const other = {navigator:{userAgent:'Chrome AppleWebKit Safari'}};
  vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'), {window:other});
  assert.equal(other.videoStudioNativeAudioFactory(()=>{}),null);
})().catch(e=>{ console.error(e); process.exitCode=1; });
