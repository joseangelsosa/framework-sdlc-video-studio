/* Arrastre de la regla con el código de la línea de tiempo real. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const events = {}, marks = [], seeks = [];
const marker = {style:{left:'180px'}}, hover = {style:{}}, other = {style:{}};
const canvas = {
  dataset:{scale:'30', layout:'{"clips":[]}'}, clientWidth:500,
  getBoundingClientRect:()=>({left:-80,top:0}),
  querySelector:s=>s==='.vs-playhead' ? marker : s==='.vs-hover' ? hover : other,
  querySelectorAll:()=>[], focus(){}, setPointerCapture(){}
};
const ruler = {closest:s=>s==='.vs-canvas' || s==='.vs-ruler' ? (s==='.vs-canvas' ? canvas : ruler) : null};
const document = {documentElement:{}, addEventListener:(name, fn)=>{events[name]=fn;}};
const window = {videoStudioLive:{seek:(frame, inspect)=>{seeks.push([frame,inspect]); return {token:'p'};}}};
const context = {window, document, MutationObserver:class {observe(){}},
  emitEvent:(name,data)=>{if(name==='vs_mark') marks.push(data);},
  cancelAnimationFrame(){}, requestAnimationFrame(){}, CSS:{escape:s=>s}};
vm.runInNewContext(fs.readFileSync(0,'utf8'), context);
function pointer(x) {
  return {target:ruler, clientX:x, clientY:10, pointerId:1, button:0, shiftKey:false, preventDefault(){}};
}
events.pointerdown(pointer(130));
assert.equal(seeks.at(-1)[0],30);
events.pointermove(pointer(160));
assert.equal(seeks.at(-1)[0],60);
assert.equal(seeks.at(-1)[1],true);
assert.equal(marks.length,0);
events.pointerup(pointer(170));
assert.equal(marks.at(-1).frame,70);
assert.equal(marker.style.left,'250px');
events.pointerdown(pointer(140));
events.pointermove(pointer(150));
events.pointercancel(pointer(150));
assert.equal(marks.at(-1).frame,70);
assert.equal(marker.style.left,'250px');
