/* El reloj de audio manda aunque el reloj de animación avance a otra velocidad. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
let wall = 0, audioTime = 10, callback, observer;
const reports = [], syncs = [];
const element = () => ({style:{}, dataset:{}, classList:{contains:()=>false},
  addEventListener(name, fn) { this[name] = fn; }, remove() {}, pause() {}, removeAttribute() {}});
const image = element(), stage = {appendChild() {}}, message = {}, subtitle = {style:{}};
const plan = {token:'t', revision:'r', fps:30, end:300, frame:0,
  visual:[{id:'image',kind:'image',url:'/image',start:0,end:300,offset:0}],
  audio:[], cues:[], subtitle:{size:4,color:'white',opacity:.5}};
const host = {dataset:{livePlan:JSON.stringify(plan)}, querySelector: key => ({
  '[data-live-stage]':stage, '[data-live-message]':message, '[data-live-subtitle]':subtitle
}[key]), querySelectorAll:()=>[]};
const engine = {clock:()=>audioTime, resume:()=>Promise.resolve(), stop() {}, reset() {},
  sync(_plan, frame, waiting) { syncs.push({frame, waiting}); return {ready:true, failed:false}; }};
const window = {videoStudioAudioFactory:()=>engine};
const document = {documentElement:{}, querySelector:()=>host, querySelectorAll:()=>[],
  createElement:()=>image, addEventListener() {}};
vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'), {window, document,
  performance:{now:()=>wall}, MutationObserver:class {constructor(fn){observer=fn;} observe(){}},
  requestAnimationFrame:fn=>{callback=fn; return 1;}, cancelAnimationFrame:()=>{callback=null;},
  emitEvent:(name,data)=>reports.push([name,data])});
image.load();
window.videoStudioLive.toggle();
function tick() { const fn=callback; callback=null; fn?.(); }
tick();
assert.ok(syncs.some(s=>s.waiting) && syncs.some(s=>!s.waiting));
wall += 5000; audioTime += 1; tick();
assert.equal(reports.at(-1)[1].frame, 30);
audioTime = null; wall += 5000; tick();
assert.equal(reports.at(-1)[1].frame, 30);
audioTime = 12; tick();
wall += 5000; audioTime += 1; tick();
assert.equal(reports.at(-1)[1].frame, 60);
window.videoStudioLive.toggle();
