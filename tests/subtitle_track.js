const assert=require('node:assert/strict');
const track=require('../video_studio/web_editor/subtitle_track.js');
const clip={start:9000,end:9900,source:0};
const cues=Array.from({length:15},(_,i)=>({start:i*2,end:i*2+1,text:'Frase '+i}));
assert.equal(track.occurrences(clip,cues).length,15);
assert.equal(track.occurrences(clip,cues)[14].visibleStart,9840);
const cut={start:100,end:160,source:45};
const source=[{start:1,end:2,text:'A'},{start:2,end:4,text:'B'},{start:4,end:5,text:'C'}];
assert.deepEqual(track.occurrences(cut,source).map(c=>[c.index,c.visibleStart,c.visibleEnd,c.startVisible,c.endVisible]),
  [[0,100,115,false,true],[1,115,160,true,false]]);
assert.deepEqual(track.adjust(source,1,'move',90,cut),{start:60,end:120});
assert.deepEqual(track.adjust(source,0,'end',90,cut),{start:30,end:60});
assert.deepEqual(track.adjust(source,1,'start',-90,cut),{start:60,end:120});
const free=[{start:0,end:1,text:'A'},{start:2,end:3,text:'B'},{start:4,end:5,text:'C'}];
assert.deepEqual(track.adjust(free,1,'move',90,{start:0,end:180,source:0}),{start:90,end:120});
assert.deepEqual(track.adjust(free,1,'move',-90,{start:0,end:180,source:0}),{start:30,end:60});

const positioned=[{start:0,end:30},{start:30,end:60},{start:60,end:90}];
assert.deepEqual(track.place(positioned,positioned[1],'move',120),{start:150,end:180});
assert.deepEqual(track.place(positioned,positioned[1],'start',-30),{start:30,end:60});
assert.deepEqual(track.place(positioned,positioned[1],'end',90),{start:30,end:60});

const groups=[{id:'a',start:30,end:60},{id:'a',start:60,end:90},{id:'b',start:120,end:150}];
assert.equal(track.groupDelta(groups,'a',100),30);
assert.equal(track.groupDelta(groups,'a',-100),-30);

const joins=[{id:'a',index:0,start:0,end:30},{id:'a',index:1,start:30,end:60},{id:'b',index:0,start:90,end:120}];
assert.equal(track.joinTarget(joins,null),null);
assert.equal(track.joinTarget(joins,{id:'a',index:0}),null);
assert.deepEqual(track.joinTarget(joins,{id:'a',index:1}),{row:joins[1],previous:joins[0]});
assert.deepEqual(track.joinTarget(joins,{id:'b',index:0}),{row:joins[2],previous:joins[1]});
assert.equal(track.joinTarget([{...joins[0],end:40},joins[1]],{id:'a',index:1}),null);
assert.equal(track.joinTarget(joins,{id:'missing',index:0}),null);
