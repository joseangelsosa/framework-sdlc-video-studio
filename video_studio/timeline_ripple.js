// Vista previa local de los desplazamientos que también valida el servidor.
window.videoStudioRipple = (() => {
 const compare = (a,b) => a.start-b.start || a.end-b.end || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
 function groups(layout, omit) {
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
   for (const [a,b] of layout.links) {
     if (a !== omit && b !== omit && scenes.has(a) && scenes.has(b)) union(scenes.get(a),scenes.get(b));
   }
   return new Map(layout.clips.map(c => [c.id,find(c.id)]));
 }
 function solve(layout, edited, group, seeds, direction) {
   const d = new Map([...group.values()].map(g=>[g,0]));
   const fixed = new Set(seeds.keys());
   for (const [g,n] of seeds) d.set(g,n);
   const byId = new Map(edited.map(c=>[c.id,c]));
   const pairs = [];
   for (const kind of ['image','audio','music']) {
     const track = layout.clips.filter(c=>c.kind===kind).sort(compare);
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
 function plan(layout, mode, ids, targetId, requested) {
   const target=layout.clips.find(c=>c.id===targetId);
   function calculate(amount) {
     if (mode==='move') {
       const group=groups(layout,null);
       const seeds=new Map(ids.map(id=>[group.get(id),amount]));
       return solve(layout,layout.clips,group,seeds,amount);
     }
     if (!target) throw Error();
     const group=groups(layout,target.scene);
     const active=group.get(target.id);
     const side=mode==='left' ? 'start' : 'end';
     const span=layout.clips.filter(c=>c.scene===target.scene && ['image','audio'].includes(c.kind));
     const outer=mode==='left' ? Math.min(...span.map(c=>c.start)) : Math.max(...span.map(c=>c.end));
     const neighbors=[];
     if (target[side]===outer) {
       for (const [a,b] of layout.links) {
         if (mode==='left' && b===target.scene) neighbors.push(a);
         if (mode==='right' && a===target.scene) neighbors.push(b);
       }
     }
     const seeds=new Map([[active,0]]);
     for (const c of layout.clips) if (neighbors.includes(c.scene)) seeds.set(group.get(c.id),amount);
     const edited=layout.clips.map(c=>{
       if (group.get(c.id)!==active || c[side]!==target[side]) return c;
       return {...c,[side]:c[side]+amount};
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
 return {plan};
})();
