const fs=require('fs'), vm=require('vm'), assert=require('assert');
const text=fs.readFileSync('video_studio/web_editor/studio.js','utf8');
const block=text.slice(text.indexOf('  let audioContext=null'),text.indexOf('  function syncZoomControl()'));
const started=[];
class AudioContext {
  constructor(){this.destination={};}
  createGain(){return {gain:{value:1},connect(){},disconnect(){}};}
  createBufferSource(){return {connect(){},disconnect(){},stop(){},start(_,offset){started.push(offset);}};}
  async decodeAudioData(){return {duration:10};}
  async resume(){}
}
const context=vm.createContext({
  window:{AudioContext}, FPS:30, clamp:(x,a,b)=>Math.max(a,Math.min(b,x)),
  $:()=>({value:100}), message:()=>{}, config:{}, sessionToken:'test', sessionRevision:'rev',
  playing:true, head:0, clips:[
    {id:'a',type:'voice',src:'/a',start:0,end:90,source:0},
    {id:'b',type:'voice',src:'/b',start:90,end:180,source:30}],
  enabled:{}, visible:{}, fetch:async()=>({ok:true,arrayBuffer:async()=>new ArrayBuffer(4)}),
  requestAnimationFrame:()=>{}, performance:{now:()=>0}, document:{querySelectorAll:()=>[]}
});
vm.runInContext(block,context);
(async()=>{
  vm.runInContext('ensureAudioContext();syncMedia()',context);
  await new Promise(resolve=>setImmediate(resolve));
  assert.deepStrictEqual(started,[0]);
  vm.runInContext('head=105;syncMedia()',context);
  await new Promise(resolve=>setImmediate(resolve));
  assert.deepStrictEqual(started,[0,1.5]);
  assert.strictEqual(vm.runInContext('audioSources.size',context),1);
  vm.runInContext("visible.voice=false;syncMedia()",context);
  assert.strictEqual(vm.runInContext('audioSources.size',context),0);
  vm.runInContext("visible.voice=true;syncMedia()",context);
  await new Promise(resolve=>setImmediate(resolve));
  assert.deepStrictEqual(started,[0,1.5,1.5]);
  vm.runInContext("visible.voice=false;syncMedia();visible.voice=true;syncMedia();visible.voice=false;syncMedia()",context);
  await new Promise(resolve=>setImmediate(resolve));
  assert.strictEqual(vm.runInContext('audioSources.size',context),0);
  vm.runInContext("enabled.voice=false;visible.voice=true;syncMedia()",context);
  await new Promise(resolve=>setImmediate(resolve));
  assert.strictEqual(vm.runInContext('audioSources.size',context),0);
  vm.runInContext('clearAudio()',context);
  assert.strictEqual(vm.runInContext('audioSources.size',context),0);
})().catch(error=>{console.error(error);process.exitCode=1;});
