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
  setAttribute(name, value) { (this.attributes ||= {})[name] = value; }
  removeAttribute(name) { delete this[name]; }
  appendChild(el) { (this.children ||= []).push(el); }
  remove() {}
  pause() { this.paused = true; }
  play() { this.paused = false; return Promise.resolve(); }
  load() {}
}
let host = new Element(), stage = new Element(), message = new Element(), subtitle = new Element();
const buttons = ['start','play','end'].map(action => {
  const button = new Element('button'); button.dataset.liveAction = action; return button;
});
let marker = new Element(), canvas = new Element();
canvas.dataset.headerWidth = '180'; canvas.dataset.scale = '70'; canvas.querySelector = () => marker;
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
assert.equal(marker.style.left, (180+40*70/30)+'px');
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
assert.equal(marker.style.left, (180+10*70/30)+'px');
window.videoStudioLive.toggle();
tick(16);
window.videoStudioLive.seek(119);
load(created.filter(el => el.tagName === 'VIDEO').at(-1));
tick(16);
tick(100);
assert.equal(reports.at(-1)[1].frame, 120);
assert.equal(buttons[1].disabled, false);
assert.equal(buttons[2].disabled, true);
window.videoStudioLive.seek(120, true);
window.videoStudioLive.toggle();
tick(100);
assert.equal(buttons[1].disabled, false);
assert.equal(buttons[1].attributes['aria-label'], 'Detener el montaje');
window.videoStudioLive.toggle();
window.videoStudioLive.transport?.('start');
assert.equal(buttons[1].disabled, false);
assert.equal(buttons[2].disabled, false);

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
  assert.equal(message.textContent, 'Cargando medios de la vista previa…');
  window.videoStudioLive.seek(10, true);
  load(created.filter(el => el.tagName === 'IMG').at(-1));
  load(delayedVideo);
  assert.equal(marker.style.left, (180+10*70/30)+'px');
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
  const loadedMix = created.filter(el => el.tagName === 'AUDIO').slice(-3);
  const mix = ['/voice', '/music', '/sound'].map(src => loadedMix.find(el => el.src === src));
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
    assert.equal(buttons[1].attributes['aria-label'], 'Reproducir el montaje');
    assert.equal(buttons[2].disabled, false);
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
  assert.equal(marker.style.left, (180+75*70/30)+'px');

  // Una revisión conserva el medio cargado y sustituye solo recursos cambiados.
  const image = created.filter(el => el.tagName === 'IMG').at(-1);
  const before = created.length;
  host = new Element();
  host.querySelector = edited.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'fade-test', revision:'three',
    visual:[plan.visual[0], {...plan.visual[1], fade:0, url:'/replacement'}]});
  observer();
  assert.equal(created.length, before);
  window.videoStudioLive.seek(10, true);
  assert.equal(image.style.display, 'block');
  host = new Element();
  host.querySelector = edited.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'fade-test', revision:'four',
    visual:[{...plan.visual[0], url:'/new-image'}, plan.visual[1]]});
  observer();
  assert.equal(created.filter(el => el.tagName === 'IMG').at(-1).src, '/new-image');

  host = new Element();
  host.querySelector = edited.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'large-video', frame:75});
  observer();
  const large = created.filter(el => el.tagName === 'VIDEO').at(-1);
  large.videoWidth = 3840; large.videoHeight = 2160;
  load(large);
  assert.equal(reports.at(-1)[0], 'vs_live_prepare');
  window.videoStudioLive.toggle();
  tick(16);
  assert.equal(large.style.display, 'block');
  window.videoStudioLive.prepared('large-video', 'one', 'b', '/proxy');
  assert.equal(large.src, '/b');
  window.videoStudioLive.seek(10, true);
  assert.equal(large.src, '/proxy');

  host = new Element();
  host.querySelector = edited.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'codec-test', frame:75, audio:[]});
  observer();
  const incompatible = created.filter(el => el.tagName === 'VIDEO').at(-1);
  load(incompatible);
  incompatible.play = () => Promise.reject(Object.assign(new Error('codec'), {name:'NotSupportedError'}));
  window.videoStudioLive.toggle();
  tick(16); tick(16);
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(reports.at(-1)[0], 'vs_live_prepare');
  assert.equal(reports.at(-1)[1].id, 'b');
  window.videoStudioLive.prepared('codec-test', 'one', 'b', '/compatible');
  tick(16);
  assert.equal(incompatible.src, '/compatible');
  assert.equal(message.textContent, 'Cargando medios de la vista previa…');
  incompatible.play = () => { incompatible.paused = false; return Promise.resolve(); };
  load(incompatible);
  tick(16); tick(16);
  assert.equal(incompatible.paused, false);
  assert.equal(message.textContent, '');
  window.videoStudioLive.toggle();

  host = new Element();
  host.querySelector = edited.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'safari-policy', frame:75, audio:[]});
  observer();
  const restricted = created.filter(el => el.tagName === 'VIDEO').at(-1);
  let attempts = 0;
  restricted.play = () => {
    attempts++;
    return Promise.reject(Object.assign(new Error('policy'), {name:'NotAllowedError'}));
  };
  load(restricted);
  window.videoStudioLive.toggle();
  tick(16); tick(16);
  await new Promise(resolve => setImmediate(resolve));
  tick(40); tick(40);
  assert.equal(attempts, 1);
  assert.equal(message.textContent, '');
  assert.ok(restricted.currentTime > (30+15)/30);
  window.videoStudioLive.toggle();

  host = new Element();
  host.querySelector = edited.querySelector;
  host.dataset.livePlan = JSON.stringify({...plan, token:'blocked-seek', frame:75, audio:[]});
  observer();
  const blocked = created.filter(el => el.tagName === 'VIDEO').at(-1);
  load(blocked);
  blocked.seeking = true;
  window.videoStudioLive.toggle();
  tick(16); tick(4100);
  assert.equal(reports.at(-1)[0], 'vs_live_prepare');
  window.videoStudioLive.prepared('blocked-seek', 'one', 'b', '/trimmed');
  assert.equal(blocked.src, '/trimmed');
  blocked.seeking = false;
  load(blocked);
  tick(16); tick(16);
  assert.ok(Math.abs(blocked.currentTime - .5) < .05);
  assert.equal(message.textContent, '');
  window.videoStudioLive.toggle();

  host = new Element();
  const slider = {value:'100', matches:s=>s === '[data-live-volume]', setAttribute() {}};
  const icon = {}, mute = {setAttribute() {}, querySelector:()=>icon};
  const bar = {style:{}}, meter = {setAttribute() {}, querySelector:()=>bar, classList:{toggle(){}}};
  const readout = {textContent:'100 %'};
  host.contains = el => [slider, mute].includes(el);
  host.querySelector = s => ({'[data-live-volume]':slider, '[data-live-mute]':mute,
    '[data-live-meter]':meter, '[data-live-volume-value]':readout}[s] || old.querySelector(s));
  host.dataset.livePlan = JSON.stringify({...plan, token:'volume-test', frame:40});
  observer();
  load(created.filter(el => el.tagName === 'IMG').at(-1));
  window.videoStudioLive.toggle();
  tick(16);
  const voice = created.filter(el => el.tagName === 'AUDIO').at(-1);
  load(voice);
  slider.value = '40'; events.input({target:slider});
  tick(16);
  assert.equal(voice.volume, .2);
  assert.equal(meter.title, 'Medidor no disponible en este navegador');
  assert.equal(readout.textContent, '40 %');
  events.click({target:{closest:s=>s === '[data-live-mute]' ? mute : null}});
  assert.equal(voice.volume, 0);
  assert.equal(icon.textContent, 'volume_off');
  events.click({target:{closest:s=>s === '[data-live-mute]' ? mute : null}});
  assert.equal(voice.volume, .2);
  window.videoStudioLive.toggle();
})().catch(error => { console.error(error); process.exitCode = 1; });
