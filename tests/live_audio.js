const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const starts = [], stops = [], requests = [], fetched = [];
let currentContext, rejectStart = false;
const gains = [], connections = [];
class Context {
  constructor() { currentContext = this; this.state = 'running'; this.currentTime = 10; this.destination = {}; }
  resume() { return Promise.resolve(); }
  decodeAudioData(data, ok, fail) {
    if (data === '/bad') fail(new Error('decode'));
    else ok({duration: 8, length: 384000, numberOfChannels: 2});
  }
  createBufferSource() {
    return {connect() {}, disconnect() {}, start(...args) {
      if (rejectStart) throw new Error('output unavailable');
      starts.push([this.loop, ...args]);
    },
      stop() { stops.push(true); }};
  }
  createGain() {
    const node = {gain: {value: 1}, connect(target) { connections.push([node, target]); }, disconnect() {}};
    gains.push(node); return node;
  }
  createAnalyser() {
    const node = {fftSize: 0, connect(target) { connections.push([node, target]); },
      getFloatTimeDomainData(samples) { samples.fill(-.25); }};
    return node;
  }
}
const window = {AudioContext: Context};
const fetch = url => {
  fetched.push(url);
  return Promise.resolve({ok: true, arrayBuffer: () => Promise.resolve(url)});
};
vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'),
  {window, fetch, Promise, Map, Set, Error, setTimeout, clearTimeout, Float32Array});
const engine = window.videoStudioAudioFactory(data => requests.push(data));
const plan = {token:'t', revision:'r', fps:30, audio:[
  {id:'voice', kind:'audio', url:'/voice', start:0, end:60, offset:15, volume:.8},
  {id:'next', kind:'audio', url:'/next', start:60, end:120, offset:0, volume:1},
  {id:'music', kind:'music', url:'/music', start:0, end:300, offset:270, volume:.2},
  {id:'video', kind:'video_audio', url:'/movie', start:30, end:60, offset:90, volume:1},
  {id:'bad', kind:'audio', url:'/bad', start:90, end:120, offset:0, volume:1}
]};
const flush = () => new Promise(resolve => setImmediate(resolve));
(async () => {
  assert.equal(engine.clock(), null);
  assert.equal(engine.level(), null);
  engine.setVolume(.4);
  await engine.resume();
  assert.equal(engine.sync(plan, 0, true, 3).ready, false);
  assert.equal(engine.clock(), 10);
  assert.equal(gains[0].gain.value, .4);
  assert.equal(engine.level(), .25);
  engine.setVolume(0);
  assert.equal(gains[0].gain.value, 0);
  engine.setVolume(2);
  assert.equal(gains[0].gain.value, 1);
  await flush();
  assert.ok(requests.some(r => r.id === 'video'));
  assert.ok(requests.some(r => r.id === 'bad'));
  assert.ok(!fetched.includes('/movie'));
  engine.prepared('video', '/movie-audio');
  engine.prepared('bad', '/fixed');
  await flush();
  assert.equal(engine.sync(plan, 0, false, 3).ready, true);
  assert.equal(starts.length, 5);
  assert.ok(connections.some(([source, target]) => source !== gains[0] && target === gains[0]));
  assert.deepEqual(starts[0], [false, 10, .5, 2]);
  assert.deepEqual(starts[1], [false, 12, 0, 2]);
  assert.deepEqual(starts[2], [true, 10, 1, 10]);
  // El WAV empieza en el recorte de fuente, aunque el clip original tenga desplazamiento.
  assert.deepEqual(starts[3], [false, 11, 0, 1]);
  engine.sync(plan, 1, false, 3);
  assert.equal(starts.length, 5);
  engine.stop();
  assert.equal(stops.length, 5);
  engine.sync(plan, 30, true, 3);
  assert.equal(starts.length, 5);
  engine.sync(plan, 30, false, 3);
  assert.ok(starts.length > 5);
  engine.reset(true);
  const missing = {token:'t', revision:'r', fps:30, audio:[
    {id:'missing', kind:'video_audio', url:'/movie', start:0, end:30, offset:60, volume:1}
  ]};
  engine.sync(missing, 0, true, 3);
  engine.prepared('missing', null);
  assert.equal(engine.sync(missing, 0, true, 3).failedKind, 'video_audio');
  engine.reset(true);
  currentContext.state = 'suspended';
  assert.equal(engine.clock(), null);
  const single = {...plan, audio:[plan.audio[0]]};
  assert.equal(engine.sync(single, 0, true, 3).ready, false);
  currentContext.state = 'running';
  await flush();
  rejectStart = true;
  const failure = engine.sync(single, 0, false, 3);
  assert.equal(failure.failed, true);
  assert.equal(failure.failedKind, 'audio');
})().catch(error => { console.error(error); process.exitCode = 1; });
