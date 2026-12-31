const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const text=fs.readFileSync('video_studio/web_editor/studio.js','utf8');
const start=text.indexOf('    const tracks=['),end=text.indexOf('    for(const [type,label,ico,actions] of tracks)',start);
assert.ok(start>=0&&end>start);
const tracks=vm.runInNewContext(text.slice(start,end)+'; tracks');
for(const [type,volume] of [['video_audio','videoVolume'],['music','musicVolume']]) {
  const actions=tracks.find(row=>row[0]===type)[3];
  assert.equal(actions.filter(a=>a[2]==='volume').length,1);
  assert.ok(actions.some(a=>a[0]===volume));
  assert.ok(actions.some(a=>a[0]==='visibility:'+type));
}
assert.ok(tracks.find(row=>row[0]==='music')[3].some(a=>a[0]==='music'));
