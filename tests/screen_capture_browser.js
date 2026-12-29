/* Prueba del flujo del navegador con superficies y grabador simulados. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

class Element {
  constructor(tag) {
    this.tag = tag; this.children = []; this.events = {}; this.style = {};
    this.dataset = {}; this.isConnected = false; this.videoWidth = 800; this.videoHeight = 600;
  }
  appendChild(el) { this.children.push(el); el.parent = this; el.isConnected = true; return el; }
  addEventListener(name, fn) { (this.events[name] ||= []).push(fn); }
  dispatch(name, event = {}) { for (const fn of this.events[name] || []) fn(event); }
  showModal() { this.open = true; }
  close() { this.open = false; }
  remove() { this.isConnected = false; if (this.parent) this.parent.children = this.parent.children.filter(x => x !== this); }
  setAttribute(name, value) { this[name] = value; }
  focus() {}
  pause() {}
  async play() {}
  setPointerCapture() {}
  getBoundingClientRect() { return {left:0, top:0, width:400, height:300}; }
  getContext() { return {drawImage:(...args) => { this.draw = args; }}; }
  toBlob(cb, type) { cb({type, size:10}); }
  captureStream() { this.onCapture?.(this.width, this.height); return {getTracks:() => [{stop(){}}]}; }
  find(tag, text) {
    if (this.tag === tag && (text === undefined || this.textContent === text)) return this;
    for (const child of this.children) { const result = child.find(tag, text); if (result) return result; }
  }
}

async function run(mode) {
  const document = new Element('document');
  document.head = new Element('head'); document.body = new Element('body');
  document.createElement = tag => { const el = new Element(tag);
    el.onCapture = (w,h) => { outputSize = [w,h]; }; return el; };
  const target = {frame:75, token:'a'.repeat(32), url:'/upload'};
  document.querySelector = () => ({dataset:{uploadToken:target.token}});
  let stopped = false, uploads = [], recordings = 0, outputSize;
  const track = {stop(){ stopped = true; }, addEventListener() {},
    getSettings:() => ({displaySurface:mode === 'image-window' ? 'window' : 'monitor'})};
  const stream = {getTracks:() => [track], getVideoTracks:() => [track]};
  class Recorder {
    static isTypeSupported() { return true; }
    constructor() { this.state = 'inactive'; this.mimeType = 'video/webm'; }
    start() { this.state = 'recording'; recordings++; }
    stop() {
      this.state = 'inactive';
      this.ondataavailable?.({data:{size:20}});
      this.onstop?.();
    }
  }
  class FormData { append(...args) { this.args = args; } }
  const window = {videoStudioCapturePosition:() => target, MediaRecorder:Recorder};
  const context = {document, window, navigator:{mediaDevices:{getDisplayMedia:async () => stream}},
    MediaRecorder:Recorder, FormData, Blob, setInterval:() => 1, clearInterval(){},
    fetch:async (_, options) => { uploads.push(options.body.args); return {ok:true}; }};
  vm.runInNewContext(fs.readFileSync('video_studio/screen_capture.js', 'utf8'), context);
  document.dispatch('click', {target:{closest:() => true}});
  document.body.find('button', mode.startsWith('image') ? 'Imagen' : 'Vídeo').dispatch('click');
  if (mode.startsWith('video') || mode === 'cancel') {
    document.body.find('button', mode === 'video-full' ? 'Pantalla o ventana completa' : 'Área parcial').dispatch('click');
  }
  await new Promise(resolve => setImmediate(resolve));
  if (mode === 'image-window') {
    assert.equal(document.body.find('canvas'), undefined);
  } else if (mode === 'video-full') {
    assert.equal(recordings, 1); assert.deepEqual(outputSize, [800,600]);
    document.body.find('button', 'Detener').dispatch('click');
  } else if (mode === 'video-partial' || mode === 'cancel') {
    assert.equal(recordings, 0);
    if (mode === 'cancel') {
      document.body.find('button', 'Cancelar').dispatch('click');
      assert.equal(stopped, true); assert.equal(uploads.length, 0); return;
    }
    // La primera esquina se desplaza antes de confirmar.
    function findBox(el) {
      if (el.className === 'vs-capture-adjust') return el;
      for (const child of el.children) { const result = findBox(child); if (result) return result; }
    }
    const box = findBox(document.body);
    const corner = box.children[0];
    const pointer = (x,y) => ({button:0,pointerId:1,clientX:x,clientY:y,target:corner,preventDefault(){}});
    box.dispatch('pointerdown', pointer(40,30));
    box.dispatch('pointermove', pointer(80,60));
    box.dispatch('pointerup', pointer(80,60));
    for (const [index, keys] of [[0,['ArrowLeft','ArrowUp']], [1,['ArrowRight','ArrowUp']],
                                  [2,['ArrowLeft','ArrowDown']], [3,['ArrowRight','ArrowDown']]]) {
      for (const key of keys) box.children[index].dispatch('keydown', {key,preventDefault(){}});
    }
    assert.equal(recordings, 0);
    document.body.find('button', 'Confirmar región').dispatch('click');
    assert.equal(recordings, 1); assert.ok(outputSize[0] > 560 && outputSize[1] > 420);
    document.body.find('button', 'Detener').dispatch('click');
  } else {
    const canvas = document.body.find('canvas');
    const pointer = (x,y) => ({button:0,pointerId:1,clientX:x,clientY:y,preventDefault(){}});
    canvas.dispatch('pointerdown', pointer(100,50));
    canvas.dispatch('pointermove', pointer(300,200));
    canvas.dispatch('pointerup', pointer(300,200));
  }
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(stopped, true); assert.equal(uploads.length, 1);
  assert.equal(uploads[0][2], 'vscapture-'+target.token+'-75.'+(mode.startsWith('image') ? 'png' : 'webm'));
}
(async () => { for (const mode of ['image','image-window','video-full','video-partial','cancel']) await run(mode); })()
  .catch(error => { console.error(error); process.exitCode = 1; });
