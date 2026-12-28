/* Prueba del transporte con reloj y medios simulados, sin dependencias externas. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
let now = 0, next = 0, observer;
const callbacks = new Map(), events = {}, reports = [], created = [];
class Element {
  constructor(tag = 'div') {
    this.tagName = tag.toUpperCase(); this.style = {}; this.dataset = {}; this.listeners = {};
    this.className = ''; this.paused = true; this.currentTime = 0; this.duration = 20;
    this.readyState = 0; this.seeking = false;
    this.classList = {contains: name => this.className.split(' ').includes(name)};
  }
  querySelectorAll(selector) { return selector === '[data-live-action]' ? buttons : []; }
  addEventListener(name, fn) { this.listeners[name] = fn; }
  fire(name) { this.listeners[name]?.(); }
  setAttribute(name, value) { this[name] = value; }
  removeAttribute(name) { delete this[name]; }
  appendChild(el) { (this.children ||= []).push(el); }
  remove() {}
  pause() { this.paused = true; }
  play() { this.paused = false; return Promise.resolve(); }
  load() {}
}
let host = new Element(), stage = new Element(), message = new Element(), subtitle = new Element();
const buttons = ['start','play','pause','end'].map(action => {
  const button = new Element('button'); button.dataset.liveAction = action; return button;
});
let marker = new Element(), canvas = new Element();
canvas.dataset.scale = '70'; canvas.querySelector = () => marker;
host.querySelector = selector => ({
  '[data-live-stage]':stage, '[data-live-message]':message, '[data-live-subtitle]':subtitle,
}[selector]);
const plan = {
  token:'project', revision:'one', fps:30, end:120, frame:0,
  visual:[{id:'a',kind:'image',url:'/a',start:0,end:60,offset:0,fade:0},
          {id:'b',kind:'video',url:'/b',start:60,end:120,offset:30,fade:15}],
  audio:[{id:'voice',kind:'audio',url:'/voice',start:30,end:90,offset:15,volume:.5}],
  cues:[{start:30,end:60,text:'Frase'}], subtitle:{size:4.5,color:'white',opacity:.68}
};
host.dataset.livePlan = JSON.stringify(plan);
const document = {
  documentElement:{},
  querySelector: () => host,
  querySelectorAll: () => [canvas],
  createElement: tag => { const el = new Element(tag); created.push(el); return el; },
  addEventListener: (name, fn) => { events[name] = fn; }
};
const window = {};
const context = {window, document, performance:{now:()=>now},
  MutationObserver: class {constructor(fn) { observer = fn; } observe() {}},
  requestAnimationFrame: fn => { callbacks.set(++next, fn); return next; },
  cancelAnimationFrame: id => callbacks.delete(id),
  emitEvent: (name, data) => reports.push([name, data])
};
vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'), context);
function tick(ms) {
  now += ms;
  const pending = [...callbacks.values()]; callbacks.clear();
  pending.forEach(fn => fn(now));
}
function load(el) { el.readyState = 2; el.fire(el.tagName === 'IMG' ? 'load' : 'loadeddata'); }
load(created[0]);
assert.equal(message.textContent, '');
window.videoStudioLive.seek(40);
assert.equal(subtitle.textContent, 'Frase');
assert.equal(marker.style.left, (126+40*70/30)+'px');
let prevented = false;
events.keydown({code:'Space', target:{closest:()=>true}, preventDefault:()=>{prevented=true;}});
assert.equal(prevented, false);
events.keydown({code:'Space', target:{closest:()=>false}, preventDefault:()=>{prevented=true;}});
assert.equal(prevented, true);
tick(16);
const voice = created.find(el => el.tagName === 'AUDIO');
load(voice);
tick(16); tick(34);
assert.equal(voice.paused, false);
window.videoStudioLive.toggle();
assert.equal(voice.paused, true);
const paused = reports.at(-1)[1].frame;
tick(1000);
assert.equal(reports.at(-1)[1].frame, paused);
window.videoStudioLive.seek(65);
const video = created.find(el => el.tagName === 'VIDEO');
load(video);
assert.equal(video.muted, true);
assert.equal(video.currentTime, (30+5)/30);
assert.equal(video.style.opacity, 5/15);
window.videoStudioLive.toggle();
tick(16); tick(16);
const old = host;
host = new Element();
host.querySelector = old.querySelector;
host.dataset.livePlan = JSON.stringify({...plan,token:'other',revision:'two',frame:10});
observer();
assert.equal(video.paused, true);
window.videoStudioLive.prepared('project','one','b','/stale');
assert.equal(marker.style.left, (126+10*70/30)+'px');
window.videoStudioLive.toggle();
tick(16);
window.videoStudioLive.seek(119);
tick(100);
assert.equal(reports.at(-1)[1].frame, 120);
assert.equal(buttons[1].disabled, false);
assert.equal(buttons[2].disabled, true);
window.videoStudioLive.seek(120, true);
window.videoStudioLive.toggle();
tick(100);
assert.equal(buttons[1].disabled, true);
window.videoStudioLive.toggle();
window.videoStudioLive.transport?.('start');
assert.equal(buttons[1].disabled, false);
assert.equal(buttons[2].disabled, true);

(async () => {
  await new Promise(resolve => setImmediate(resolve));
  host = new Element();
  host.querySelector = old.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan,token:'abort-test',frame:40});
  observer();
  load(created.filter(el => el.tagName === 'IMG').at(-1));
  window.videoStudioLive.toggle();
  tick(16);
  const lastVoice = created.filter(el => el.tagName === 'AUDIO').at(-1);
  load(lastVoice);
  let reject;
  lastVoice.play = () => new Promise((_, fail) => { reject = fail; });
  tick(16); tick(16);
  window.videoStudioLive.seek(45, true);
  reject(Object.assign(new Error('interrupted'), {name:'AbortError'}));
  await new Promise(resolve => setImmediate(resolve));
  lastVoice.play = () => { lastVoice.paused = false; return Promise.resolve(); };
  window.videoStudioLive.toggle();
  tick(16); tick(16);
  assert.equal(lastVoice.paused, false);
  assert.equal(message.textContent, '');
  window.videoStudioLive.toggle();

  // Una carga anterior no debe cambiar la posición elegida después.
  host = new Element();
  host.querySelector = old.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'loading-test', frame:70});
  observer();
  const delayedVideo = created.filter(el => el.tagName === 'VIDEO').at(-1);
  assert.equal(message.textContent, '');
  window.videoStudioLive.seek(10, true);
  load(created.filter(el => el.tagName === 'IMG').at(-1));
  load(delayedVideo);
  assert.equal(marker.style.left, (126+10*70/30)+'px');
  assert.equal(delayedVideo.style.display, 'none');
  assert.equal(message.textContent, '');

  // Un medio ausente informa del error y permite volver a una posición válida.
  host = new Element();
  host.querySelector = old.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'missing-test', frame:70,
    visual:[plan.visual[0], {...plan.visual[1], url:null, fade:0}]});
  observer();
  assert.equal(message.textContent, 'Recurso no disponible en esta posición');
  window.videoStudioLive.seek(10, true);
  load(created.filter(el => el.tagName === 'IMG').at(-1));
  assert.equal(message.textContent, '');

  // Las pistas mantienen sus ganancias y siguen al agotarse una de ellas.
  host = new Element();
  host.querySelector = old.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'mix-test', frame:40,
    audio:[...plan.audio, {id:'music',kind:'music',url:'/music',start:0,end:120,offset:0,volume:.2},
      {id:'sound',kind:'video_audio',url:'/sound',start:0,end:120,offset:0,volume:.3}]});
  observer();
  load(created.filter(el => el.tagName === 'IMG').at(-1));
  window.videoStudioLive.toggle();
  tick(16);
  const mix = created.filter(el => el.tagName === 'AUDIO').slice(-3);
  mix.forEach(load);
  mix[0].duration = .5;
  tick(16); tick(16);
  assert.deepEqual(mix.map(el => el.volume), [undefined, .2, .3]);
  assert.equal(mix[0].paused, true);
  assert.equal(mix[1].paused, false);
  assert.equal(mix[2].paused, false);
  assert.equal(subtitle.textContent, 'Frase');
  window.videoStudioLive.toggle();
  assert.ok(mix.every(el => el.paused));

  // Espacio conserva su acción nativa en campos y controles.
  for (const selector of ['input', 'textarea', 'button', '[contenteditable]', '[role=slider]']) {
    let intercepted = false;
    events.keydown({code:'Space', target:{closest: selectors =>
      selectors.split(',').includes(selector) ? {} : null},
      preventDefault: () => { intercepted = true; }});
    assert.equal(intercepted, false, selector);
    assert.equal(buttons[1].disabled, false);
assert.equal(buttons[2].disabled, true);
  }

  // La disolución avanza hasta el corte y respeta su desactivación.
  host = new Element();
  host.querySelector = old.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'fade-test', frame:60});
  observer();
  const fadeVideo = created.filter(el => el.tagName === 'VIDEO').at(-1);
  load(fadeVideo);
  load(created.filter(el => el.tagName === 'IMG').at(-1));
  window.videoStudioLive.seek(67, true);
  assert.equal(fadeVideo.style.opacity, 7/15);
  window.videoStudioLive.seek(75, true);
  assert.equal(fadeVideo.style.opacity, 1);
  const edited = host;
  host = new Element();
  host.querySelector = edited.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'fade-test', revision:'edited',
    visual:[plan.visual[0], {...plan.visual[1], fade:0, url:'/replacement'}]});
  observer();
  const replacement = created.filter(el => el.tagName === 'VIDEO').at(-1);
  load(replacement);
  assert.equal(replacement.src, '/replacement');
  assert.equal(replacement.style.opacity, 1);
  assert.equal(marker.style.left, (126+75*70/30)+'px');
})().catch(error => { console.error(error); process.exitCode = 1; });
