const assert=require('node:assert/strict');
const s=require('../video_studio/web_editor/timeline_scale.js');
assert.equal(s.scale(0),1);
assert.equal(s.scale(999),160);
assert.equal(s.fromPosition(0),1);
assert.equal(s.fromPosition(100),160);
assert.equal(s.tickSeconds(1),100);
assert.equal(s.tickSeconds(24),5);
assert.equal(s.tickSeconds(160),1);
for(let p=1;p<=160;p++) {
  const step=s.tickSeconds(p);
  assert.ok(Number.isInteger(step)&&step*p>=64);
  assert.ok(Math.abs(s.fromPosition(s.position(p))-p)<=5);
}
