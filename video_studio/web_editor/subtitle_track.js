/* Conversión entre fotogramas de origen y posiciones de frases en el montaje. */
(function(root,factory) {
  const api=factory();
  if(typeof module==='object'&&module.exports) module.exports=api;
  else root.SubtitleTrack=api;
})(typeof globalThis!=='undefined'?globalThis:this,()=>{
  const fps=30;
  const frame=s=>Math.round(s*fps);
  const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
  function joinTarget(rows,selection) {
    if(!selection) return null;
    const i=rows.findIndex(r=>r.id===selection.id&&r.index===selection.index);
    const row=rows[i],previous=rows[i-1];
    return row&&previous&&previous.end<=row.start?{row,previous}:null;
  }
  function occurrences(clip,cues) {
    const source=clip.source||0, limit=source+clip.end-clip.start;
    return cues.flatMap((cue,index)=>{
      const start=frame(cue.start),end=frame(cue.end);
      const a=Math.max(start,source),b=Math.min(end,limit);
      return a<b?[{index,start,end,visibleStart:clip.start+a-source,visibleEnd:clip.start+b-source+(cue.end&&end===limit?(cue.tail||0):0),
        startVisible:start>=source,endVisible:end<=limit,text:cue.text}]:[];
    });
  }
  function adjust(cues,index,edge,delta,clip,maxTail=Infinity) {
    const cue=cues[index],start=frame(cue.start),end=frame(cue.end);
    const prev=index?frame(cues[index-1].end):0;
    const next=index+1<cues.length?frame(cues[index+1].start):Infinity;
    const source=clip.source||0,limit=source+clip.end-clip.start;
    delta=Math.round(delta);
    const tail=cue.tail||0;
    if(tail&&edge==='end') {
      const proposed=clamp(end+tail+delta,start+1,limit+maxTail);
      return {start,end:Math.min(limit,proposed),tail:Math.max(0,proposed-limit)};
    }
    if(tail&&edge==='move') return {start,end,tail};
    if(tail&&edge==='start') return {start:clamp(start+delta,Math.max(prev,source),end-1),end,tail};
    if(edge==='start') return {start:clamp(start+delta,Math.max(prev,source),end-1),end};
    if(edge==='end') return {start,end:clamp(end+delta,start+1,Math.min(next,limit))};
    const low=Math.max(prev-start,source-end+1),high=Math.min(next-end,limit-start-1);
    const d=clamp(delta,low,high);
    return {start:start+d,end:end+d};
  }
  function place(rows,row,edge,delta) {
    const others=rows.filter(r=>r!==row).sort((a,b)=>a.start-b.start);
    const duration=row.end-row.start;
    const prev=others.filter(r=>r.end<=row.start).at(-1)?.end||0;
    const next=others.find(r=>r.start>=row.end)?.start??Infinity;
    delta=Math.round(delta);
    if(edge==='start') return {start:clamp(row.start+delta,prev,row.end-1),end:row.end};
    if(edge==='end') return {start:row.start,end:clamp(row.end+delta,row.start+1,next)};
    const desired=Math.max(0,row.start+delta);
    let cursor=0,best=0,distance=Infinity;
    function candidate(limit) {
      if(limit-cursor<duration) return;
      const start=clamp(desired,cursor,limit-duration),d=Math.abs(start-desired);
      if(d<distance) {best=start;distance=d;}
    }
    for(const other of others) {candidate(other.start);cursor=Math.max(cursor,other.end);}
    candidate(Infinity);
    return {start:best,end:best+duration};
  }
  function groupDelta(rows,id,delta) {
    const group=rows.filter(r=>r.id===id),others=rows.filter(r=>r.id!==id);
    let low=-Infinity,high=Infinity;
    for(const row of group) {
      low=Math.max(low,-row.start);
      for(const other of others) {
        if(other.end<=row.start) low=Math.max(low,other.end-row.start);
        if(other.start>=row.end) high=Math.min(high,other.start-row.end);
      }
    }
    return clamp(Math.round(delta),low,high);
  }
  return {occurrences,adjust,place,groupDelta,joinTarget};
});
