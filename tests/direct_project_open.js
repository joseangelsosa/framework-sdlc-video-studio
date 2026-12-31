const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const elements=new Map(), calls=[];
function element(id) {
  if(!elements.has(id)) elements.set(id,{open:false,files:[],value:'',handlers:{},
    addEventListener(name,fn){this.handlers[name]=fn;},
    click(){calls.push(['click',id]);},close(){this.open=false;}});
  return elements.get(id);
}
const window={realTransport:{get:()=>({defaults:{},profiles:[],prompts:{},defaultPrompts:{},help:[]})},
  studioEditor:{apply:(...args)=>calls.push(['apply',...args])}};
const document={getElementById:element,addEventListener(){}};
vm.runInNewContext(fs.readFileSync('video_studio/web_editor/panels.js','utf8'),{window,document});
window.StudioPanels.open('open');
assert.deepEqual(calls,[['click','projectFile']]);
const input=element('projectFile');
input.handlers.change({target:input});
assert.equal(calls.length,1);
input.files=[{name:'project.zip'}];input.value='project.zip';
input.handlers.change({target:input});
assert.equal(input.value,'');
assert.equal(calls[1][0],'apply');
assert.equal(calls[1][1],'open');
