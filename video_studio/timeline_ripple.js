// Vista previa local de los desplazamientos que también valida el servidor.
window.videoStudioRipple = (() => {
 const compare = (a,b) => a.start-b.start || a.end-b.end || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
 function groups(layout, omit, includeBlocks=true) {
   const parent = new Map(layout.clips.map(c => [c.id,c.id]));
   function find(id) {
     while (parent.get(id) !== id) { parent.set(id,parent.get(parent.get(id))); id=parent.get(id); }
     return id;
   }
   function union(a,b) { parent.set(find(b),find(a)); }
   const scenes = new Map();
   for (const c of layout.clips) {
     if (!c.vertical) continue;
     if (scenes.has(c.scene)) union(scenes.get(c.scene),c.id);
     else scenes.set(c.scene,c.id);
   }
   for (const c of layout.clips) {
     if (c.kind==='subtitle' && c.subtitleLinked) union(c.voice,c.id);
   }
   for (const [a,b] of layout.links) {
     if (includeBlocks && a !== omit && b !== omit && scenes.has(a) && scenes.has(b)) union(scenes.get(a),scenes.get(b));
   }
   return new Map(layout.clips.map(c => [c.id,find(c.id)]));
 }
 function solve(layout, edited, group, seeds, direction) {
   const d = new Map([...group.values()].map(g=>[g,0]));
   const fixed = new Set(seeds.keys());
   for (const [g,n] of seeds) d.set(g,n);
   const byId = new Map(edited.map(c=>[c.id,c]));
   const pairs = [];
   for (const kind of ['visual','audio','video_audio','subtitle','music']) {
     const track = layout.clips.filter(c=>(['image','video'].includes(c.kind) ? 'visual' : c.kind)===kind).sort(compare);
     for (let i=1;i<track.length;i++) pairs.push([track[i-1],track[i]]);
   }
   for (let pass=0;pass<=d.size;pass++) {
     let changed=false;
     for (const [left,right] of pairs) {
       const a=group.get(left.id), b=group.get(right.id);
       const gap=byId.get(left.id).end-byId.get(right.id).start;
       if (direction>=0) {
         const value=d.get(a)+gap;
         if (value>d.get(b)) {
           if (fixed.has(b) || a===b) throw Error();
           d.set(b,value); changed=true;
         }
       } else {
         const value=d.get(b)-gap;
         if (value<d.get(a)) {
           if (fixed.has(a) || a===b) throw Error();
           d.set(a,value); changed=true;
         }
       }
     }
     if (!changed) {
       return edited.map(c=>{
         const delta=d.get(group.get(c.id));
         if (c.start+delta<0 || c.end<=c.start) throw Error();
         return {...c,start:c.start+delta,end:c.end+delta};
       });
     }
   }
   throw Error();
 }
 function placeVisual(layout, group, selected, delta) {
   const visual=c=>['image','video'].includes(c.kind);
   const moving=layout.clips.filter(c=>visual(c) && selected.has(group.get(c.id))).sort((a,b)=>a.start-b.start);
   const target=moving[0].start+delta;
   const hit=layout.clips.find(c=>visual(c) && !selected.has(group.get(c.id)) && c.start<target && target<c.end);
   if (hit) delta+=(target-hit.start<=hit.end-target ? hit.start : hit.end)-target;
   const proposed=layout.clips.map(c=>selected.has(group.get(c.id)) ? {...c,start:c.start+delta,end:c.end+delta} : c);
   if (proposed.some(c=>c.start<0)) throw Error();
   const pairs=[];
   for (const kind of ['visual','audio','video_audio','subtitle','music']) {
     const track=proposed.filter(c=>(visual(c) ? 'visual' : c.kind)===kind).sort((a,b)=>
       a.start-b.start || Number(!selected.has(group.get(a.id)))-Number(!selected.has(group.get(b.id))) ||
       a.end-b.end || (a.id<b.id ? -1 : a.id>b.id ? 1 : 0));
     for (let i=1;i<track.length;i++) pairs.push([track[i-1],track[i]]);
   }
   const shifts=new Map([...group.values()].map(g=>[g,0]));
   for (let pass=0;pass<=shifts.size;pass++) {
     let changed=false;
     for (const [left,right] of pairs) {
       const a=group.get(left.id), b=group.get(right.id), required=shifts.get(a)+left.end-right.start;
       if (required>shifts.get(b)) {
         if (selected.has(b) || a===b) throw Error();
         shifts.set(b,required); changed=true;
       }
     }
     if (!changed) return proposed.map(c=>({...c,start:c.start+shifts.get(group.get(c.id)),end:c.end+shifts.get(group.get(c.id))}));
   }
   throw Error();
 }
 function plan(layout, mode, ids, targetId, requested) {
   const selected=layout.clips.find(c=>c.id===targetId);
   const target=selected?.kind==='subtitle' ? layout.clips.find(c=>c.id===selected.voice) : selected;
   function calculate(amount) {
     if (mode==='move') {
       const group=groups(layout,null);
       const selection=new Set(ids.map(id=>group.get(id)));
       if (layout.clips.some(c=>['image','video'].includes(c.kind) && selection.has(group.get(c.id))))
         return placeVisual(layout,group,selection,amount);
       const seeds=new Map(ids.map(id=>[group.get(id),amount]));
       return solve(layout,layout.clips,group,seeds,amount);
     }
     if (!target) throw Error();
     const group=groups(layout,target.scene);
     const active=group.get(target.id);
     const side=mode==='left' ? 'start' : 'end';
     const span=layout.clips.filter(c=>c.scene===target.scene && ['image','audio','video','video_audio'].includes(c.kind));
     const outer=mode==='left' ? Math.min(...span.map(c=>c.start)) : Math.max(...span.map(c=>c.end));
     const neighbors=[];
     if (target[side]===outer) {
       for (const [a,b] of layout.links) {
         if (mode==='left' && b===target.scene) neighbors.push(a);
         if (mode==='right' && a===target.scene) neighbors.push(b);
       }
     }
     const seeds=new Map([[active,0]]);
     for (const c of layout.clips) {
       if (neighbors.includes(c.scene) && ['image','audio','video','video_audio'].includes(c.kind)) seeds.set(group.get(c.id),amount);
     }
     const trimmed=new Set(layout.clips.filter(c=>c.kind!=='subtitle' && group.get(c.id)===active &&
       c[side]===target[side]).map(c=>c.id));
     for (const c of layout.clips) {
       if (c.kind==='subtitle' && trimmed.has(c.voice)) {
         trimmed.add(c.id);
         seeds.set(group.get(c.id),0);
       }
     }
     const edited=layout.clips.map(c=>{
       if (!trimmed.has(c.id)) return c;
       const offset=side==='start' && ['audio','video','video_audio','subtitle','music'].includes(c.kind)
         ? Math.max(0,(c.offset||0)+amount) : (c.offset||0);
       return {...c,[side]:c[side]+amount,offset};
     });
     return solve(layout,edited,group,seeds,amount);
   }
   try { return {delta:requested,clips:calculate(requested)}; }
   catch (_) {
     const sign=requested<0 ? -1 : 1;
     let low=0, high=Math.abs(requested), best=calculate(0);
     while (low<high) {
       const mid=Math.floor((low+high+1)/2);
       try { const result=calculate(sign*mid); low=mid; best=result; }
       catch (_) { high=mid-1; }
     }
     return {delta:sign*low,clips:best};
   }
 }
 function linkedIds(layout, ids, includeBlocks=true) {
   const group=groups(layout,null,includeBlocks);
   const selected=new Set(ids.map(id=>group.get(id)));
   return new Set(layout.clips.filter(c=>selected.has(group.get(c.id))).map(c=>c.id));
 }
 function magneticPlan(layout, mode, ids, targetId, requested, scale) {
   const raw=plan(layout,mode,ids,targetId,requested);
   if (raw.delta!==requested) return {...raw,snap:null};
   const tolerance=Math.max(1,Math.min(6,Math.floor(8*30/scale)));
   const rawById=new Map(raw.clips.map(c=>[c.id,c]));
   const moving=mode==='move' ? linkedIds(layout,ids) : new Set([targetId]);
   const movingEdges=mode==='move' ? ['start','end'] : [mode==='left' ? 'start' : 'end'];
   const candidates=[];
   for (const id of moving) {
     const clip=rawById.get(id);
     if (!clip || clip.visible===false) continue;
     for (const edge of movingEdges) {
       for (const other of layout.clips) {
         if (other.visible===false || moving.has(other.id)) continue;
         const position=rawById.get(other.id);
         if (position.start!==other.start || position.end!==other.end) continue;
         for (const boundary of ['start','end']) {
           const frame=other[boundary];
           const difference=frame-clip[edge];
           if (Math.abs(difference)<=tolerance) candidates.push({id,edge,other,boundary,frame,difference});
         }
       }
     }
   }
   candidates.sort((a,b)=>Math.abs(a.difference)-Math.abs(b.difference) || a.frame-b.frame);
   for (const candidate of candidates) {
     const delta=raw.delta+candidate.difference;
     const snapped=plan(layout,mode,ids,targetId,delta);
     const positions=new Map(snapped.clips.map(c=>[c.id,c]));
     const destination=positions.get(candidate.other.id);
     if (snapped.delta===delta && positions.get(candidate.id)[candidate.edge]===candidate.frame &&
         destination.start===candidate.other.start && destination.end===candidate.other.end) {
       return {...snapped,snap:candidate.frame};
     }
   }
   return {...raw,snap:null};
 }
 return {plan,magneticPlan,linkedIds};
})();
