/* Presentación validada y gestos conectados a la sesión local. */
(() => {
  const $ = id => document.getElementById(id);
  const FPS = 30, BASE = 18 * FPS;
  let LABEL=210;
  const icon = name => '<svg aria-hidden="true"><use href="#i-' + name + '"/></svg>';
  const copy = x => JSON.parse(JSON.stringify(x));
  const esc = x => String(x ?? '').replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const assets = [];
  let serial = 10, clips = [];
  let selected = new Set(['i1']), head = 0, pps = 42, playing = false, lastTick = 0;
  let undo = [], redo = [], tab = 'properties', filter = 'all', chosen = null, toastTimer, lastClipClick=null;
  let markStart = 0, markEnd = BASE, rangeAutomatic=true, frameLook = -1;
  let visible = {image:true,video_audio:true,voice:true,subtitle:true,music:true};
  let enabled = {video_audio:true,subtitle:true,music:true}, boundaryLinks={}, dissolves={}, projectTitle='Horizontes / Episodio 01', config={};

  let realCursor=0, realSubtitles={}, realDirty=false, sessionToken=null, sessionRevision=null;
  function hydrate(s) {
    if(sessionToken!==s.token) {
      if(playing) stop();
      clearAudio();
      document.querySelectorAll('.stage video,.stage .previous-visual').forEach(el=>{el.pause?.();el.remove();});
      sessionToken=s.token;
    }
    sessionRevision=s.revision;
    realDirty=!!s.dirty; clips=copy(s.clips); assets.splice(0,assets.length,...copy(s.assets));
    selected=new Set(s.selected||[]); head=s.head||0; projectTitle=s.title;
    markStart=s.bounds[0]; markEnd=s.bounds[1]; rangeAutomatic=s.automatic;
    visible={image:true,voice:true,music:true,video_audio:true,subtitle:true,...s.visible};
    enabled={video_audio:true,subtitle:true,music:true,...s.enabled};
    config=copy(s.config||{}); realSubtitles=copy(s.subtitles||{}); boundaryLinks={}; dissolves=copy(s.dissolves||{});
    for(const [a,b] of s.links||[]) {
      const left=clips.find(c=>c.group===a&&c.type==='image'), right=clips.find(c=>c.group===b&&c.type==='image');
      if(left&&right) boundaryLinks[left.id+':'+right.id]=true;
    }
    realCursor=s.cursor||0;
    undo=(s.history||[]).slice(0,realCursor).map(label=>({label}));
    redo=(s.history||[]).slice(realCursor).reverse().map(label=>({label}));
    renderAssets(); render(); updateClock();
  }
  function real(name,data={}) {
    try {
      const result=window.realTransport.request('/api/action',{name,data:{...data,frame:head,selection:[...selected]}});
      hydrate(result); return true;
    } catch(e) {message(e.message); return false;}
  }
  function realGesture(before,id,edge,ids,independent=false) {
    const old=before.clips.find(c=>c.id===id), now=clips.find(c=>c.id===id);
    if(!old||!now) return;
    if(edge==='move') real('move',{ids,delta:now.start-old.start,independent});
    else real('resize',{id,start:now.start,end:now.end,source:now.source,independent});
    // Una operación rechazada también debe recuperar el estado autorizado.
    refreshReal();
  }
  function refreshReal() {
    try {
      const xhr=new XMLHttpRequest();xhr.open('GET','/api/state',false);xhr.send();
      if(xhr.status===200) hydrate(JSON.parse(xhr.responseText));
    } catch(e) {message(e.message);}
  }

  const total = () => Math.max(0, ...clips.map(c => c.end));
  function syncDuration() {
    const content=clips.filter(c=>!c.followsEnd);
    if(content.length) {
      const end=Math.max(0,...content.map(c=>c.end));
      for(const bed of clips.filter(c=>c.followsEnd)) bed.end=Math.max(bed.start+1,end);
    }
    const end=total();
    if(rangeAutomatic) {markStart=0;markEnd=end;}
    else if(end>0) {markStart=Math.min(markStart,end-1);markEnd=Math.max(markStart+1,Math.min(markEnd,end));}
    else {markStart=0;markEnd=0;}
    head=Math.min(head,end);
  }
  const time = f => {
    f = Math.max(0, Math.round(f));
    return [Math.floor(f / (FPS*60)), Math.floor(f/FPS)%60, f%FPS].map(n=>String(n).padStart(2,'0')).join(':');
  };
  const seconds = f => (f/FPS).toFixed(2);
  const snapshot = () => ({clips:copy(clips), selected:[...selected], head, markStart, markEnd, rangeAutomatic, visible:copy(visible), enabled:copy(enabled), boundaryLinks:copy(boundaryLinks),dissolves:copy(dissolves),projectTitle,config:copy(config)});
  const restore = s => {clips=copy(s.clips); selected=new Set(s.selected); head=s.head; markStart=s.markStart; markEnd=s.markEnd; rangeAutomatic=s.rangeAutomatic??true; visible=copy(s.visible||{image:true,video_audio:true,voice:true,subtitle:true,music:true}); enabled=copy(s.enabled);boundaryLinks=copy(s.boundaryLinks);dissolves=copy(s.dissolves||{});projectTitle=s.projectTitle;config=copy(s.config);render();};
  function record(before, label, keepPlaying=false) {
    if(playing&&!keepPlaying) stop();
    syncDuration();
    undo.push({state:before,label});
    redo=[]; tab='properties'; render(); message(label);
  }
  function message(text) {
    $('toast').textContent=text; $('toast').classList.add('show');
    clearTimeout(toastTimer); toastTimer=setTimeout(()=>$('toast').classList.remove('show'),2200);
    $('status').textContent=text;
  }
  function select(id, additive=false) {
    if(additive) { if(selected.has(id)) selected.delete(id); else selected.add(id); }
    else selected=new Set([id]);
    tab='properties'; renderTimeline(); renderInspector();
  }
  function activeClips() {return clips.filter(c=>selected.has(c.id));}
  function linkedSet(ids) {
    const result=new Set(ids);
    let changed=true;
    while(changed) {
      changed=false;
      for(const [a,b,on] of pairLinks()) if(on&&(result.has(a.id)||result.has(b.id))) {
        for(const c of [a,b]) if(!result.has(c.id)) {result.add(c.id);changed=true;}
      }
      for(const [key,on] of Object.entries(boundaryLinks)) if(on) {
        const [a,b]=key.split(':');
        if(result.has(a)||result.has(b)) for(const id of [a,b]) if(!result.has(id)) {result.add(id);changed=true;}
      }
    }
    return [...result];
  }
  function pairLinks() {
    const links=[];
    for(const c of clips.filter(x=>x.group&&['voice','video_audio','subtitle'].includes(x.type))) {
      const source=clips.find(x=>x.group===c.group&&x.type===(c.type==='subtitle'?'voice':'image'));
      if(source) links.push([source,c,c.type==='subtitle'?c.subLinked!==false:c.linked!==false]);
    }
    return links;
  }
  function renderAssets() {
    const q=$('search').value.toLocaleLowerCase('es');
    const rows=assets.filter(a=>(filter==='all'||a.type===filter) && a.name.toLocaleLowerCase('es').includes(q));
    $('assetCount').textContent=rows.length;
    $('assets').innerHTML=rows.map(a=>`<button class="asset ${chosen===a.id?'chosen':''}" data-asset="${esc(a.id)}" title="Seleccionar ${esc(a.name)}">
      <span class="asset-art">${a.type==='image'?`<img class="look-${a.look}" src="${esc(a.src||'landscape.svg')}" alt="">`:icon(a.id==='voice'?'audio':'music')}</span>
      <span class="asset-caption">${esc(a.name)}</span></button>`).join('') || '<span class="hint">Sin resultados</span>';
    if(chosen && rows.some(a=>a.id===chosen)) {
      $('assets').insertAdjacentHTML('beforeend','<button class="primary asset-add" id="addAsset">Añadir al montaje</button>');
      $('addAsset').onclick=addAsset;
    }
    document.querySelectorAll('[data-asset]').forEach(b=>b.onclick=()=>{
      chosen=b.dataset.asset; renderAssets();
      const a=assets.find(x=>x.id===chosen);
      select(a.id);
      message('Recurso seleccionado · '+a.name);
    });
  }
  function addAsset() {
    const asset=assets.find(a=>a.id===chosen);
    if(asset) {select(asset.id);message('Recurso seleccionado en el montaje');}
    return;

    const a=assets.find(x=>x.id===chosen); if(!a) return;
    const before=snapshot(), type=a.type==='image'?'image':a.id==='voice'?'voice':'music';
    if(type==='music') for(const bed of clips.filter(c=>c.followsEnd)) bed.followsEnd=false;
    const start=Math.max(0,...clips.filter(c=>c.type===type).map(c=>c.end));
    const c={id:'new'+serial++,type,name:a.name,start,end:start+3*FPS,source:0,look:a.look};
    clips.push(c); selected=new Set([c.id]); head=start; record(before,'Recurso añadido');
  }
  function waveform(c) {
    const peaks=c.peaks||[];
    if(!peaks.length) return '';
    const start=c.source/FPS*25, end=start+(c.end-c.start)/FPS*25;
    let path='';
    for(let i=Math.floor(start);i<Math.ceil(end);i++) {
      const p=peaks[i]; if(p===undefined) continue;
      const x=(i-start)/(end-start)*1000, h=Math.max(1,p*29);
      path+=`M${x.toFixed(1)} ${(16-h/2).toFixed(1)}v${h.toFixed(1)}`;
    }
    return `<svg class="wave" viewBox="0 0 1000 32" preserveAspectRatio="none" aria-hidden="true"><path d="${path}" fill="none" stroke="#ffffffb0" stroke-width="1.4" vector-effect="non-scaling-stroke"/></svg>`;
  }
  function renderTimeline() {
    const active=document.activeElement, focusKey=active?.matches('[data-visibility]')?['visibility',active.dataset.visibility]:
      active?.matches('[data-command^="toggle"]')?['command',active.dataset.command]:null;
    LABEL=window.innerWidth<=700?112:210;
    const width=Math.max(total()/FPS+2,32)*pps;
    const canvas=$('canvas'); canvas.style.setProperty('--label',LABEL+'px'); canvas.style.setProperty('--pps',pps+'px'); canvas.style.width=(width+LABEL)+'px';
    const ticks=Array.from({length:Math.floor(width/pps)+1},(_,i)=>
      `<span class="tick" style="left:${i*pps}px">${String(i).padStart(2,'0')}s</span>`).join('');
    let html=`<div class="ruler-row"><div class="track-label">TIEMPO</div><div class="ruler" style="width:${width}px">${ticks}</div></div>`;
    const tracks=[
      ['image','Visual','image',[['imageImport','Añadir imagen','plus'],['videoImport','Añadir vídeo','film']]],
      ['video_audio','Audio vídeo','audio',[['visibility:video_audio','Mostrar u ocultar pista de audio de vídeo','eye'],['toggleVideo','Activar o desactivar audio de vídeo','volume'],['videoVolume','Volumen de audio de vídeo','volume']]],
      ['voice','Narración','audio',[['visibility:voice','Mostrar u ocultar pista de narración','eye'],['voiceVolume','Volumen de voz','volume']]],
      ['subtitle','Subtítulos','sliders',[['toggleSubtitle','Activar o desactivar subtítulos','eye'],['subtitles','Editar subtítulos y estilo','sliders']]],
      ['music','Música','music',[['visibility:music','Mostrar u ocultar pista de música','eye'],['toggleMusic','Activar o desactivar música','volume'],['musicVolume','Volumen de música','volume'],['music','Añadir música','plus']]]
    ];
    for(const [type,label,ico,actions] of tracks) {
      const state={toggleVideo:enabled.video_audio,toggleSubtitle:enabled.subtitle,toggleMusic:enabled.music};
      const buttons=actions.map(([key,title,im])=>{
        if(key.startsWith('visibility:')) {
          const track=key.split(':')[1];
          const name=({voice:'Narración',music:'Música',video_audio:'Audio vídeo'})[track];
          const tip=(visible[track]?'Ocultar pista · ':'Mostrar pista · ')+name;
          return `<button data-visibility="${track}" aria-pressed="${visible[track]}" title="${tip}" aria-label="${tip}">${icon(im)}</button>`;
        }
        return `<button ${key.startsWith('toggle')?'data-command':'data-panel'}="${key}" ${key in state?'aria-pressed="'+state[key]+'"':''} title="${title}" aria-label="${title}">${icon(im)}</button>`;
      }).join('');
      html+=`<div class="track-row"><div class="track-label">${icon(ico)} <span class="track-title">${label}</span><div class="track-actions">${buttons}</div></div><div class="track-lane" data-lane="${type}" style="width:${width}px">`;
      for(const c of clips.filter(x=>x.type===type&&visible[type])) {
        const left=c.start/FPS*pps, w=Math.max(4,(c.end-c.start)/FPS*pps);
        const art=type==='image'?`<img class="clip-art look-${c.look||0}" src="${esc(c.src||'landscape.svg')}" alt="">`:type==='subtitle'?'':waveform(c);
        html+=`<button class="clip ${type} ${selected.has(c.id)?'selected':''} ${enabled[type]===false||c.enabled===false?'off':''}" data-id="${esc(c.id)}" style="left:${left}px;width:${w}px" title="${esc(c.name)} · ${time(c.start)}">
          ${art}${c.group && (type!=='subtitle'||c.subLinked)?`<span class="clip-link" title="Clip vinculado">${icon('link')}</span>`:''}<span class="trim start" data-edge="start"></span><span class="trim end" data-edge="end"></span>
          <span class="clip-name">${esc(c.name)}</span></button>`;
      }
      html+='</div></div>';
    }
    const visuals=clips.filter(c=>c.type==='image').sort((a,b)=>a.start-b.start);
    for(const [a,b,on] of pairLinks()) {
      if(!visible[a.type]||!visible[b.type]) continue;
      const title=b.type==='subtitle'?'Voz y subtítulos':b.type==='video_audio'?'Vídeo y su audio':'Visual y voz';
      const top=b.type==='subtitle'?177:b.type==='video_audio'?73:125;
      html+=`<button class="pair-btn" data-command="pairLink" data-target="${esc(b.id)}" title="${on?'Romper enlace':'Enlazar'} · ${title}" aria-label="${on?'Romper enlace':'Enlazar'} · ${title}" aria-pressed="${on}" style="left:${LABEL+(Math.max(a.start,b.start)/FPS)*pps+16}px;top:${top}px">${icon('link')}</button>`;
    }
    for(let i=1;i<visuals.length;i++) {
      const a=visuals[i-1],b=visuals[i],on=boundaryLinks[a.id+':'+b.id]===true;
      const tip=on?'Romper enlace entre bloques':'Unir con el bloque anterior';
      html+=`<button class="boundary-btn" data-command="boundary" data-left="${esc(a.id)}" data-right="${esc(b.id)}" title="${tip}" aria-label="${tip}" aria-pressed="${on}" style="left:${LABEL+b.start/FPS*pps-9}px">◇</button>`;
      if(a.end===b.start) html+=`<button class="dissolve-btn" data-command="dissolve" data-left="${esc(a.id)}" data-right="${esc(b.id)}" aria-pressed="${dissolves[a.id+':'+b.id]!==false}" title="Activar o desactivar disolución de frontera" aria-label="Disolución de frontera" style="left:${LABEL+b.start/FPS*pps-8}px">◆</button>`;
    }
    html+=`<div class="range-mark" data-mark="I" style="left:${LABEL+markStart/FPS*pps}px"></div><div class="range-mark" data-mark="F" style="left:${LABEL+Math.min(markEnd,total())/FPS*pps}px"></div><div class="playhead" id="playhead" style="left:${LABEL+head/FPS*pps}px"></div>`;
    canvas.innerHTML=html;
    canvas.querySelectorAll('[data-visibility]').forEach(b=>b.onclick=()=>{
      real('visibility',{track:b.dataset.visibility});
    });
    canvas.querySelector('.ruler').onpointerdown=e=>seekAt(e);
    canvas.querySelectorAll('.track-lane').forEach(l=>l.onpointerdown=e=>{if(e.target===l) seekAt(e);});
    canvas.querySelectorAll('.clip').forEach(el=>{
      el.onpointerdown=e=>beginDrag(e,el.dataset.id,e.target.dataset.edge || 'move');
      el.onclick=e=>{
        if(e.detail!==0) return;
        const id=el.dataset.id;select(id,e.shiftKey);
        $('canvas').querySelector('[data-id="'+CSS.escape(id)+'"]')?.focus({preventScroll:true});
      };
      el.oncontextmenu=e=>{e.preventDefault(); select(el.dataset.id); showContext(e.clientX,e.clientY);};
    });
    if(focusKey) canvas.querySelector('[data-'+focusKey[0]+'="'+CSS.escape(focusKey[1])+'"]')?.focus({preventScroll:true});
    updateClock();
  }
  window.addEventListener('resize',()=>{if(LABEL!==(window.innerWidth<=700?112:210)) renderTimeline();});
  function seekAt(e) {
    const rect=e.currentTarget.getBoundingClientRect();
    const resume=playing;
    stop();head=clamp(Math.round((e.clientX-rect.left)/pps*FPS),0,total());
    updateClock();real('seek',{frame:head});if(resume&&head<total()) play();
  }
  function limits(ids, edge) {
    let low=-Infinity, high=Infinity;
    for(const c of clips.filter(x=>ids.includes(x.id))) {
      const others=clips.filter(x=>x.type===c.type && !ids.includes(x.id));
      const prev=Math.max(0,...others.filter(x=>x.end<=c.start).map(x=>x.end));
      const next=Math.min(100000,...others.filter(x=>x.start>=c.end).map(x=>x.start));
      if(edge==='move') {low=Math.max(low,prev-c.start);high=Math.min(high,next-c.end);}
      if(edge==='start') {low=Math.max(low,prev-c.start,-c.source);high=Math.min(high,c.end-c.start-1);}
      if(edge==='end') {low=Math.max(low,c.start-c.end+1);high=Math.min(high,next-c.end);}
    }
    return [low,high];
  }
  function applyDelta(ids, edge, delta) {
    const [low,high]=limits(ids,edge); delta=clamp(Math.round(delta),low,high);
    for(const c of clips.filter(x=>ids.includes(x.id))) {
      if(c.followsEnd&&delta!==0) c.followsEnd=false;
      if(edge==='move') {c.start+=delta;c.end+=delta;}
      else if(edge==='start') {c.start+=delta;c.source+=delta;}
      else c.end+=delta;
    }
    return delta;
  }
  // Trabaja en sentido inverso para insertar hacia la derecha.
  function insertAtBoundary(ids,anchorId,raw,independent=false) {
    if(raw<=0) return insertBefore(ids,anchorId,raw,independent);
    const original=copy(clips), pivot=total();
    const reverse=()=>{for(const c of clips) {const start=c.start;c.start=pivot-c.end;c.end=pivot-start;}};
    reverse();
    const d=insertBefore(ids,anchorId,-raw,independent);
    if(d===null) {clips=original;return null;}
    reverse();return -d;
  }
  function insertBefore(ids,anchorId,raw,independent=false) {
    const anchor=clips.find(c=>c.id===anchorId);
    if(!anchor) return null;
    const candidate=anchor.start+Math.round(raw);
    const crossed=clips.filter(c=>c.type===anchor.type&&!ids.includes(c.id)&&c.start<anchor.start&&candidate<=c.start+(c.end-c.start)/2)
      .sort((a,b)=>a.start-b.start)[0];
    if(!crossed) return null;
    const original=copy(clips), delta=crossed.start-anchor.start;
    const moving=clips.filter(c=>ids.includes(c.id));
    if(moving.some(c=>c.start+delta<0)) return null;
    for(const c of moving) {c.start+=delta;c.end+=delta;}
    const placed=[...moving], seen=new Set(ids);
    const remaining=original.filter(c=>!seen.has(c.id)).sort((a,b)=>a.start-b.start);
    for(const initial of remaining) {
      if(seen.has(initial.id)) continue;
      const group=independent?[initial.id]:linkedSet(new Set([initial.id]));
      if(group.some(id=>seen.has(id))) {clips=original;return null;}
      const members=clips.filter(c=>group.includes(c.id));
      for(let n=0;n<clips.length+1;n++) {
        let shift=0;
        for(const a of members) for(const b of placed) {
          if(a.type===b.type&&a.start<b.end&&b.start<a.end) shift=Math.max(shift,b.end-a.start);
        }
        if(!shift) break;
        for(const c of members) {c.start+=shift;c.end+=shift;}
      }
      placed.push(...members);for(const id of group) seen.add(id);
    }
    const overlap=clips.some((a,i)=>a.start<0||clips.slice(i+1).some(b=>a.type===b.type&&a.start<b.end&&b.start<a.end));
    if(overlap) {clips=original;return null;}
    return delta;
  }
  function beginDrag(e,id,edge) {
    if(e.button!==0) return;
    e.preventDefault();
    if(e.shiftKey) {
      lastClipClick=null;select(id,true);$('canvas').querySelector('[data-id="'+CSS.escape(id)+'"]')?.focus({preventScroll:true});return;
    }
    if(!selected.has(id)) select(id,false);
    const before=snapshot(), origin=e.clientX, ids=e.altKey?[...selected]:linkedSet(selected);
    let changed=false, moved=false;
    function move(ev) {
      const raw=(ev.clientX-origin)/pps*FPS;
      if(Math.abs(ev.clientX-origin)<3 && !moved) return;
      if(playing) stop();
      moved=true; clips=copy(before.clips);boundaryLinks=copy(before.boundaryLinks);
      head=before.head;markStart=before.markStart;markEnd=before.markEnd;rangeAutomatic=before.rangeAutomatic;
      const snap=snapDelta(ids,edge,raw);
      const inserted=edge==='move'?insertAtBoundary(ids,id,raw,e.altKey):null;
      const d=inserted===null?applyDelta(ids,edge,snap.delta):inserted; changed=d!==0;
      if(e.altKey&&changed) {
        const shift=c=>c.start-(before.clips.find(x=>x.id===c.id)?.start??c.start);
        for(const [a,b,on] of pairLinks()) if(on&&shift(a)!==shift(b)) {
          if(b.type==='subtitle') b.subLinked=false; else b.visualLinked=false;
        }
        for(const key of Object.keys(boundaryLinks)) {
          const [a,b]=key.split(':').map(id=>clips.find(c=>c.id===id));
          if(a&&b&&shift(a)!==shift(b)) boundaryLinks[key]=false;
        }
      }
      syncDuration();
      renderTimeline(); renderInspector();
      if(snap.at!==null && d===snap.delta) {
        const guide=document.createElement('div');guide.className='snap-guide';
        guide.style.left=(LABEL+snap.at/FPS*pps)+'px';$('canvas').appendChild(guide);
      }
    }
    function up() {
      window.removeEventListener('pointermove',move);window.removeEventListener('pointerup',up);
      window.removeEventListener('pointercancel',cancel);
      if(changed) realGesture(before,id,edge,ids,e.altKey);
      else {
        if(!moved&&edge==='move'&&selected.size>1) select(id,false);
        else renderTimeline();
        if(!moved&&edge==='move') {
          const now=Date.now();
          if(lastClipClick?.id===id&&now-lastClipClick.time<350) {
            lastClipClick=null;const c=clips.find(x=>x.id===id);
            window.StudioPanels?.open(({video_audio:'videoClip',subtitle:'subtitles',music:'music'})[c.type]||'clip');
          } else lastClipClick={id,time:now};
        }
      }
    }
    function cancel() {changed=false;up();restore(before);}
    window.addEventListener('pointermove',move);window.addEventListener('pointerup',up);
    window.addEventListener('pointercancel',cancel);
  }
  function snapDelta(ids,edge,raw) {
    const [low,high]=limits(ids,edge), rounded=Math.round(raw);
    const boundaries=[0,head,...clips.filter(c=>!ids.includes(c.id)).flatMap(c=>[c.start,c.end])];
    let best=null, distance=6/pps*FPS;
    for(const c of clips.filter(x=>ids.includes(x.id))) {
      const edges=edge==='move'?[c.start,c.end]:[c[edge]];
      for(const origin of edges) for(const at of boundaries) {
        const delta=at-origin, diff=Math.abs(delta-raw);
        if(delta>=low && delta<=high && diff<distance) {best={delta,at};distance=diff;}
      }
    }
    return best||{delta:rounded,at:null};
  }
  function setFrame(look) {
    frameLook=look; $('frame').className='look-'+look;
    $('frame').style.visibility=look<0?'hidden':'visible';
  }
  function bindMedia(el, clip) {
    el._studioClip=clip;
    const identity=[clip.src,clip.source,clip.end-clip.start].join('|');
    if(el._identity===identity) return;
    clearTimeout(el._seekTimer);el._seekTimer=null;el._identity=identity;
    el._original=clip.src;el._base=0;el._fallback=false;el._prepared=false;el._reported=false;el._blocked=false;
    el.onerror=()=>recoverMedia(el);
    if(el.tagName!=='IMG') {
      el.onseeked=()=>{
        clearTimeout(el._seekTimer);el._seekTimer=null;
        if(Number.isFinite(el._wantedTime)) seekMedia(el,el._wantedTime);
      };
      el.onloadeddata=()=>{if(Number.isFinite(el._wantedTime)) seekMedia(el,el._wantedTime);};
    }
    el.src=clip.src;
  }
  function seekMedia(el, seconds) {
    el._wantedTime=seconds;
    const time=Math.max(0,seconds-(el._base||0));
    if(!el.seeking&&Number.isFinite(time)&&Math.abs(el.currentTime-time)>(playing ? .12 : .015)) {
      try {el.currentTime=time;} catch {}
    }
    if(el.seeking&&!el._seekTimer) {
      const identity=el._identity;
      el._seekTimer=setTimeout(()=>{
        el._seekTimer=null;
        if(el._identity===identity&&el.seeking) {
          if(el._fallback) message('No se pudo buscar el fotograma de '+el._studioClip.name);
          else recoverMedia(el);
        }
      },2500);
    }
  }
  async function recoverMedia(el) {
    const clip=el._studioClip, identity=el._identity, token=sessionToken, revision=sessionRevision;
    if(!clip) return;
    if(el._fallback) {
      if(el._prepared&&!el._reported) {
        el._reported=true;el._blocked=true;message('Recurso compatible no disponible: '+clip.name);
      }
      return;
    }
    el._fallback=true;
    el._blocked=true;
    if(!['voice','music','video_audio'].includes(clip.type)&&clip.media!=='video') {
      message('Imagen no disponible: '+clip.name);return;
    }
    try {
      message('Preparando recurso compatible…');
      const response=await fetch('/api/preview',{method:'POST',
        headers:{'Content-Type':'application/json','X-Video-Studio':'1'},
        body:JSON.stringify({token,revision,id:clip.id})});
      const result=await response.json();
      if(!response.ok) throw Error(result.detail||'Recurso no disponible');
      if(token!==sessionToken||el._identity!==identity) return;
      if(revision!==sessionRevision) {el._fallback=false;el._blocked=false;return;}
      el._base=result.base;el._prepared=true;el.src=result.url;el._blocked=false;
    } catch(e) {
      if(token===sessionToken&&el._identity===identity) {
        if(revision!==sessionRevision) {el._fallback=false;el._blocked=false;}
        else message('No se pudo preparar '+clip.name+' · '+e.message);
      }
    }
  }
  function playMedia(el) {
    if(!el.paused||el._pending||el._blocked) return;
    el._pending=true;
    const identity=el._identity;
    el.play().catch(error=>{
      if(el._identity!==identity||!playing) return;
      if(error.name==='NotAllowedError') {
        el._blocked=true;message('El navegador bloqueó la reproducción. Pausa y vuelve a reproducir.');
      } else recoverMedia(el);
    }).finally(()=>{el._pending=false;});
  }
  function updateClock() {
    $('current').textContent=time(head); $('duration').textContent=time(total());
    if($('playhead')) $('playhead').style.left=(LABEL+head/FPS*pps)+'px';
    if(playing) {
      const scroll=$('timelineScroll'), x=LABEL+head/FPS*pps;
      if(x>scroll.scrollLeft+scroll.clientWidth-24) scroll.scrollLeft=Math.max(0,x-scroll.clientWidth+48);
      else if(x<scroll.scrollLeft+LABEL+8) scroll.scrollLeft=Math.max(0,x-LABEL-16);
    }
    const image=clips.find(c=>c.type==='image'&&head>=c.start&&head<c.end);
    const stage=$('frame'), src=image?.src||'';
    const container=stage.parentElement;
    let video=container.querySelector('video.current-visual');
    const visuals=clips.filter(c=>c.type==='image').sort((a,b)=>a.start-b.start);
    const index=visuals.findIndex(c=>c.id===image?.id), previous=visuals[index-1];
    const fade=previous&&previous.end===image.start&&dissolves[previous.id+':'+image.id]!==false
      ?Math.min(15,Math.floor((image.end-image.start)/2),Math.floor((previous.end-previous.start)/2)):0;
    const amount=fade?clamp((head-image.start)/fade,0,1):1;
    let prior=container.querySelector('.previous-visual');
    if(amount<1&&previous.src) {
      const tag=previous.media==='video'?'VIDEO':'IMG';
      if(prior&&prior.tagName!==tag) {prior.pause?.();prior.remove();prior=null;}
      if(!prior) {prior=document.createElement(tag);prior.className='previous-visual';container.prepend(prior);}
      prior.style.cssText='position:absolute;inset:0;width:100%;height:100%;object-fit:contain;z-index:1;background:black';
      if(tag==='VIDEO') {prior.muted=true;prior.playsInline=true;}
      bindMedia(prior,previous);
      if(tag==='VIDEO') {
        const t=(previous.source+previous.end-previous.start-fade+head-image.start)/FPS;
        seekMedia(prior,t);
        if(playing) playMedia(prior); else prior.pause();
      }
    } else if(prior) {prior.pause?.();prior.remove();}
    stage.style.cssText='position:absolute;inset:0;width:100%;height:100%;object-fit:contain;z-index:2;background:black';
    if(image?.media==='video' && src) {
      if(!video) {video=document.createElement('video');video.className='current-visual';video.muted=true;video.playsInline=true;
        video.style.cssText='position:absolute;inset:0;width:100%;height:100%;object-fit:contain;z-index:2;background:black';container.prepend(video);}
      bindMedia(video,image);
      const t=(image.source+head-image.start)/FPS;
      seekMedia(video,t);
      if(playing) playMedia(video);
      if(!playing) video.pause();
      video.style.opacity=String(amount);
      stage.style.visibility='hidden';
    } else {
      if(video) {video.pause();video.remove();}
      if(src) bindMedia(stage,image);
      stage.style.visibility=src?'visible':'hidden';stage.style.opacity=String(amount);stage.className='';
    }
    if(playing) syncMedia();
    const sub=enabled.subtitle&&clips.find(c=>c.type==='subtitle'&&head>=c.start&&head<c.end);
    const subtitleConfig=config.subtitles||{}, cueList=sub?realSubtitles[sub.id]?.cues:null;
    const cue=cueList?.find(c=>head-sub.start+(sub.source||0)>=Math.round(c.start*FPS)&&head-sub.start+(sub.source||0)<Math.round(c.end*FPS));
    $('stageSubtitle').textContent=cue?.text||'';
    const style=config.subtitles||{};
    const color=style.subColor==='Negro'?'black':'white', bg=style.subBgColor||(color==='black'?'Blanco':'Negro');
    $('stageSubtitle').style.color=color;
    $('stageSubtitle').style.backgroundColor='rgba('+(bg==='Blanco'?'255,255,255':'0,0,0')+','+Number(style.subOpacity??68)/100+')';
    $('stageSubtitle').style.fontSize='clamp(10px,'+(Number(style.subSize??4.5)*.4)+'vw,24px)';
    $('stageSubtitle').style.textShadow='none';
  }
  function renderHistory() {
    const list=$('historyList'), focused=list.contains(document.activeElement)?document.activeElement.dataset.history:null;
    const entries=[{label:'Estado inicial'},...undo,...redo.slice().reverse()];
    list.innerHTML=entries.map((row,i)=>`<button class="history-row ${i===undo.length?'current':i>undo.length?'future':''}" data-history="${i}" ${i===undo.length?'aria-current="step"':''}><span class="history-index">${String(i).padStart(2,'0')}</span>${esc(row.label)}${i===undo.length?' · Actual':''}</button>`).join('');
    list.querySelectorAll('[data-history]').forEach(b=>b.onclick=()=>{
      real('history',{index:Number(b.dataset.history)});
    });
    if(focused!==null&&focused!==undefined) list.querySelector('[data-history="'+focused+'"]')?.focus({preventScroll:true});
    const current=list.querySelector('[aria-current]');
    if(current) {if(current.offsetTop<list.scrollTop) list.scrollTop=current.offsetTop;
      else if(current.offsetTop+current.offsetHeight>list.scrollTop+list.clientHeight) list.scrollTop=current.offsetTop+current.offsetHeight-list.clientHeight;}
  }
  function renderInspector() {
    renderHistory();
    document.querySelectorAll('[data-inspect]').forEach(b=>b.classList.toggle('active',b.dataset.inspect===tab));
    const body=$('inspectorBody');
    const c=activeClips()[0];
    if(!c) {body.innerHTML='<p class="hint">Selecciona un clip para ver sus propiedades.</p>';return;}
    const kind={image:c.media==='video'?'Vídeo':'Imagen',voice:'Voz',music:'Música',video_audio:'Audio vídeo',subtitle:'Subtítulos'}[c.type], ico={image:'image',voice:'audio',music:'music',video_audio:'audio',subtitle:'sliders'}[c.type];
    body.innerHTML=`<div class="selection-title"><span class="selection-icon">${icon(ico)}</span><div><strong>${esc(c.name)}</strong><small>${selected.size>1?selected.size+' clips seleccionados':kind+' · Clip seleccionado'}</small></div></div>
      <div class="section-label">Tiempo</div>
      <div class="fields">
        <label class="field">Inicio (s)<input id="propStart" type="number" min="0" step="0.033333" value="${seconds(c.start)}"></label>
        <label class="field">Duración (s)<input id="propLength" type="number" min="0.033333" step="0.033333" value="${seconds(c.end-c.start)}"></label>
      </div>
      <div class="section-label">Vinculación</div>
      <div class="link-state">${icon('link')} ${c.group?'Enlazado con su bloque':'Clip independiente'}</div>
      <div class="form-actions"><button data-panel="clip">Editar detalles</button><button data-command="link">Cambiar vínculo</button></div>
      ${c.type==='video_audio'||c.media==='video'?'<div class="form-actions"><button data-panel="videoClip">Audio del clip de vídeo</button></div>':''}
      <p class="hint">Arrastra el clip para moverlo. Mantén Alt para mover solo la selección.</p>`;
    $('propStart').onchange=e=>changeProperty(c.id,'move',Math.round(Number(e.target.value)*FPS)-c.start);
    $('propLength').onchange=e=>changeProperty(c.id,'end',Math.round(Number(e.target.value)*FPS)-(c.end-c.start));
  }
  function changeProperty(id,edge,delta) {
    const current=clips.find(c=>c.id===id);
    if(!current||!Number.isFinite(delta)) return;
    if(edge==='move') return real('move',{ids:[id],delta});
    return real('resize',{id,start:current.start,end:current.end+delta,source:current.source});
  }
  function unusedChangeProperty(id,edge,delta) {
    if(!Number.isFinite(delta)) {renderInspector();return;}
    const before=snapshot(), ids=linkedSet(new Set([id]));
    const d=applyDelta(ids,edge,delta);
    if(d) record(before,'Propiedades actualizadas'); else {renderInspector();message('Límite de edición alcanzado');}
  }
  function render() {
    selected=new Set([...selected].filter(id=>{const c=clips.find(x=>x.id===id);return c&&visible[c.type]!==false;}));
    renderTimeline();renderInspector();
    document.querySelector('.project-name strong').textContent=projectTitle;
    document.querySelectorAll('[data-project-action]').forEach(button=>button.disabled=!sessionToken);
    $('undo').disabled=!undo.length; $('redo').disabled=!redo.length;
    $('split').disabled=!selected.size; $('link').disabled=!selected.size;
  }
  function split() { return real('split',{ids:[...selected]});
    const ids=linkedSet(selected), targets=clips.filter(c=>ids.includes(c.id)&&head>c.start&&head<c.end);
    if(!targets.length) {message('Sitúa el cursor dentro del clip seleccionado');return;}
    const before=snapshot(), newGroup='g'+serial++;
    const fresh=[];
    for(const c of targets) {
      const right={...c,id:'split'+serial++,start:head,source:c.source+head-c.start,group:c.group?newGroup:null};
      c.end=head;if(c.followsEnd) c.followsEnd=false;fresh.push(right);
    }
    clips.push(...fresh);selected=new Set(fresh.map(c=>c.id));record(before,'Clip dividido');
  }
  function toggleLink() {
    const c=activeClips()[0], pair=pairLinks().find(([a,b])=>a.id===c?.id||b.id===c?.id);
    if(pair) return togglePair(pair[1].id);
    message('Selecciona una pareja vinculada en la línea temporal');
  }
  function togglePair(id) {
    const pair=pairLinks().find(([,b])=>b.id===id);
    if(!pair) return;
    if(pair[1].type==='subtitle') return real('subtitle_link',{id});
    return real('vertical_link',{scene:pair[1].group});
  }
  function command(name,meta={}) {
    if(name==='new') return window.StudioPanels?.open('newProject');
    if(name==='link') return toggleLink();
    if(name==='split') return split();
    if(name==='delete'||name==='deleteConfirmed') return remove(name==='deleteConfirmed');
    if(name==='pairLink') return togglePair(meta.target);
    if(name==='addBlock') return real('block');
    if(name==='retry') return generateReal({});
    if(name==='autoRange') return real('range',{side:'auto'});
    if(name==='dissolve') {
      if(meta.left) return real('dissolve',meta);
      const visuals=clips.filter(c=>c.type==='image').sort((a,b)=>a.start-b.start);
      const pair=visuals.slice(1).map((b,i)=>[visuals[i],b]).find(([a,b])=>a.end===b.start&&(selected.has(b.id)||head===b.start));
      if(!pair) return message('Selecciona el visual derecho de una frontera contigua');
      return real('dissolve',{left:pair[0].id,right:pair[1].id});
    }
    if(name==='toggleSubtitle') return real('enable_track',{track:'subtitle'});
    if(name==='toggleMusic') return real('enable_track',{track:'music'});
    if(name==='toggleVideo') return real('enable_track',{track:'video_audio'});
    if(name==='boundary') return real('link',meta);

  }
  function applyPanel(name,values) {
    return applyRealPanel(name,values).catch(e=>message(e.message));
  }
  window.studioEditor={
    selected:()=>copy(activeClips()[0]||null),
    subtitleOptions:()=>Object.keys(realSubtitles).map(id=>[id,clips.find(c=>c.id===id)?.name||id]),
    subtitleInfo:id=>realSubtitles[id]||null,
    subtitleCues:id=>copy(realSubtitles[id]?.cues||[]),
    config:name=>copy(['voiceVolume','videoVolume','musicVolume','volumes'].includes(name)?
      {...config.volumes,...config[name]}:config[name]||{}),
    dirty:()=>realDirty, confirm:confirmAction,
    videoAudio:()=>{const c=activeClips()[0];return copy(c?.type==='video_audio'?c:clips.find(x=>x.type==='video_audio'&&x.group===c?.group)||null);},
    generateSelected:values=>{
      const c=activeClips()[0];if(!c) return;
      if(real('settings',{panel:'clip',values:{...values,clipId:c.id}})) generateReal({scene:c.group});
    },
    apply:applyPanel, command, notify:message, seek:()=>head/FPS, title:()=>projectTitle
  };
  function remove(confirmed=false) {
    if(!selected.size) return;
    if(confirmed) return real('delete',{ids:[...selected]});
    confirmAction('Eliminar selección','Se eliminarán los clips seleccionados.','Eliminar')
      .then(ok=>{if(ok) real('delete',{ids:[...selected]});});
    return;

    if(!selected.size) return;
    if(confirmed) {
      const before=snapshot();clips=clips.filter(c=>!selected.has(c.id));selected.clear();record(before,'Selección eliminada');return;
    }
    confirmAction('Eliminar selección','Se eliminarán los bloques seleccionados del montaje.','Eliminar').then(ok=>{
      if(ok) remove(true);
    });
  }
  function confirmAction(title,text,label='Continuar') {
    const d=$('confirmDialog');$('confirmTitle').textContent=title;$('confirmText').textContent=text;
    $('confirmAccept').textContent=label;
    return new Promise(resolve=>{
      const finish=ok=>{d.close();resolve(ok);};
      $('confirmCancel').onclick=()=>finish(false);$('confirmAccept').onclick=()=>finish(true);
      d.oncancel=e=>{e.preventDefault();finish(false);};d.showModal();
    });
  }
  function mark(side) { return real('range',{side});
    if((side==='start' && head>=markEnd)||(side==='end' && head<=markStart)) {
      message('El intervalo debe tener duración positiva');return;
    }
    const before=snapshot();rangeAutomatic=false;if(side==='start') markStart=head;else markEnd=head;
    record(before,side==='start'?'Inicio marcado':'Fin marcado');
  }
  function undoAction() { return real('history',{index:Math.max(0,realCursor-1)});
    if(!undo.length) return;
    if(playing) stop();
    const row=undo.pop();redo.push({state:snapshot(),label:row.label});restore(row.state);message('Acción deshecha');
  }
  function redoAction() { return real('history',{index:Math.min(realCursor+1,undo.length+redo.length)});
    if(!redo.length) return;
    if(playing) stop();
    const row=redo.pop();undo.push({state:snapshot(),label:row.label});restore(row.state);message('Acción rehecha');
  }
  let audioContext=null, masterGain=null, audioBuffers=null, sources=[], playbackToken=0, playbackOrigin=0, playbackHead=0;
  function clearAudio() {
    for(const {source,gain} of sources) {try {source.stop();} catch {} source.disconnect();gain.disconnect();}
    sources=[];
  }
  function updateMaster() {
    if(masterGain) masterGain.gain.value=Number($('previewVolume').value)/100;
  }
  const realMedia=new Map();
  function clearAudio() {
    for(const media of realMedia.values()) {media.pause();media.removeAttribute('src');media.remove();}
    realMedia.clear();
  }
  function audioTrackActive(type) {return enabled[type]!==false;}
  function trackGain(c) {
    const key={voice:'voiceVolume',music:'musicVolume',video_audio:'videoVolume'}[c.type];
    return c.enabled===false?0:clamp(Number(config.volumes?.[key]??100)/100,0,1)*clamp(Number(c.volume??100)/100,0,1);
  }
  function syncMedia() {
    const active=new Set();
    for(const c of clips.filter(c=>['voice','music','video_audio'].includes(c.type)&&c.src&&
        c.start<=head&&head<c.end&&audioTrackActive(c.type))) {
      active.add(c.id);
      let el=realMedia.get(c.id);
      if(!el) {el=new Audio();el.loop=c.type==='music';realMedia.set(c.id,el);}
      bindMedia(el,c);
      let t=(c.source+head-c.start)/FPS;
      if(c.type==='music'&&Number.isFinite(el.duration)&&el.duration>0) t%=el.duration;
      seekMedia(el,t);
      el.volume=clamp(trackGain(c)*Number($('previewVolume').value)/100,0,1);
      if(playing) playMedia(el);
      if(!playing&&!el.paused) el.pause();
    }
    for(const [id,el] of realMedia) if(!active.has(id)) {el.pause();realMedia.delete(id);}
  }
  function updateTrackGains() {syncMedia();}
  function updateMaster() {syncMedia();}
  function refreshPlaybackAudio() {syncMedia();}
  function stop() {
    playbackToken++;playing=false;lastTick=0;clearAudio();
    document.querySelectorAll('.stage video').forEach(el=>{el.pause();el._blocked=false;});
    $('play').innerHTML=icon('play');$('play').setAttribute('aria-label','Reproducir');
  }
  async function play() {
    if(playing) {stop();return;}
    if(total()<=0) return;
    if(head>=total()) head=0;
    playing=true;const token=++playbackToken;
    $('play').innerHTML=icon('pause');$('play').setAttribute('aria-label','Pausar');
    playbackHead=head;playbackOrigin=performance.now();requestAnimationFrame(now=>tick(now,token));
    await refreshPlaybackAudio();
  }
  function tick(now,token) {
    if(!playing||token!==playbackToken) return;
    head=Math.min(total(),playbackHead+Math.floor((now-playbackOrigin)*FPS/1000));updateClock();
    if(head>=total()) stop(); else requestAnimationFrame(next=>tick(next,token));
  }
  function zoom(value) {
    const scroll=$('timelineScroll'), anchor=(scroll.scrollLeft+scroll.clientWidth/2-LABEL)/pps;
    pps=clamp(Number(value),24,120);$('zoom').value=pps;renderTimeline();
    scroll.scrollLeft=Math.max(0,LABEL+anchor*pps-scroll.clientWidth/2);
  }
  function showContext(x,y) {
    const menu=$('context');menu.hidden=false;
    menu.style.left=Math.min(x,innerWidth-170)+'px';menu.style.top=Math.min(y,innerHeight-130)+'px';
    const c=activeClips()[0],panel=({video_audio:'videoClip',subtitle:'subtitles',music:'music'})[c?.type]||'clip';
    const title=({video_audio:'Audio del clip de vídeo',subtitle:'Editar subtítulos',music:'Editar música'})[c?.type]||'Editar detalles';
    menu.innerHTML='<button data-action="details">'+title+'</button><button data-action="split">Dividir en cursor</button><button data-action="link">Cambiar vínculo</button><button data-action="delete">Eliminar selección</button>';
    menu.querySelectorAll('button').forEach(b=>b.onclick=()=>{
      menu.hidden=true;({details:()=>window.StudioPanels?.open(panel),split,link:toggleLink,delete:remove})[b.dataset.action]();
    });
  }
  function gutter(id,axis,property,initial,min,max,direction=1) {
    const el=$(id);
    const set=v=>document.documentElement.style.setProperty(property,clamp(v,min,max)+'px');
    el.onpointerdown=e=>{
      e.preventDefault();const start=axis==='x'?e.clientX:e.clientY;
      const value=parseFloat(getComputedStyle(document.documentElement).getPropertyValue(property))||initial;
      el.classList.add('dragging');
      const move=ev=>set(value+((axis==='x'?ev.clientX:ev.clientY)-start)*direction);
      const up=()=>{el.classList.remove('dragging');window.removeEventListener('pointermove',move);window.removeEventListener('pointerup',up);};
      window.addEventListener('pointermove',move);window.addEventListener('pointerup',up);
    };
    el.onkeydown=e=>{
      if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)) return;
      e.preventDefault();const value=parseFloat(getComputedStyle(document.documentElement).getPropertyValue(property))||initial;
      set(value+(['ArrowRight','ArrowDown'].includes(e.key)?12:-12)*direction);
    };
  }
  // La altura superior se expresa en píxeles al comenzar el primer ajuste.
  $('heightGutter').onpointerdown=e=>{
    e.preventDefault();const start=e.clientY, height=$('workspace').getBoundingClientRect().height;
    const move=ev=>document.documentElement.style.setProperty('--upper',clamp(height+ev.clientY-start,245,Math.max(245,innerHeight-290))+'px');
    const up=()=>{window.removeEventListener('pointermove',move);window.removeEventListener('pointerup',up);};
    window.addEventListener('pointermove',move);window.addEventListener('pointerup',up);
  };
  $('heightGutter').onkeydown=e=>{
    if(!['ArrowUp','ArrowDown'].includes(e.key)) return;e.preventDefault();
    document.documentElement.style.setProperty('--upper',clamp($('workspace').offsetHeight+(e.key==='ArrowDown'?12:-12),245,Math.max(245,innerHeight-290))+'px');
  };
  gutter('leftGutter','x','--left',238,160,360);
  gutter('rightGutter','x','--right',264,190,390,-1);
  $('toggleLibrary').onclick=()=>{
    const collapsed=$('workspace').classList.toggle('collapsed');
    $('toggleLibrary').textContent=collapsed?'›':'‹';
    $('toggleLibrary').setAttribute('aria-label',collapsed?'Expandir recursos':'Plegar recursos');
  };
  $('theme').onclick=()=>{
    const light=document.documentElement.dataset.theme!=='light';
    document.documentElement.dataset.theme=light?'light':'dark';$('theme').innerHTML=icon(light?'moon':'sun');
    try {localStorage.setItem('vs-prototype-theme',light?'light':'dark');} catch {}
  };
  try {
    const theme=localStorage.getItem('vs-prototype-theme');
    if(theme==='light') {$('theme').click();}
  } catch {}
  $('search').oninput=renderAssets;
  document.querySelectorAll('[data-filter]').forEach(b=>b.onclick=()=>{
    filter=b.dataset.filter;document.querySelectorAll('[data-filter]').forEach(x=>x.classList.toggle('active',x===b));renderAssets();
  });
  document.querySelectorAll('[data-inspect]').forEach(b=>b.onclick=()=>{tab=b.dataset.inspect;renderInspector();});
  $('play').onclick=play;$('toStart').onclick=()=>{stop();head=0;updateClock();};
  $('toEnd').onclick=()=>{stop();head=total();updateClock();};
  $('undo').onclick=undoAction;$('redo').onclick=redoAction;$('split').onclick=split;$('link').onclick=toggleLink;
  $('markIn').onclick=()=>mark('start');$('markOut').onclick=()=>mark('end');$('autoRange').onclick=()=>command('autoRange');
  let previousVolume=100;
  $('mutePreview').onclick=()=>{
    const v=$('previewVolume');if(Number(v.value)) {previousVolume=Number(v.value);v.value=0;} else v.value=previousVolume||100;
    $('mutePreview').setAttribute('aria-pressed',String(Number(v.value)===0));
    $('mutePreview').title=Number(v.value)?'Silenciar vista previa':'Restaurar volumen';updateMaster();
  };
  $('previewVolume').oninput=()=>{updateMaster();$('mutePreview').setAttribute('aria-pressed',String(Number($('previewVolume').value)===0));};
  $('zoom').oninput=e=>zoom(e.target.value);$('zoomIn').onclick=()=>zoom(pps+12);$('zoomOut').onclick=()=>zoom(pps-12);
  $('export').onclick=()=>window.StudioPanels?.open('export');
  document.addEventListener('pointerdown',e=>{if(!$('context').contains(e.target)) $('context').hidden=true;});
  document.addEventListener('keydown',e=>{
    if(e.target.matches('input,textarea,select')) return;
    if(e.target.closest('dialog')) return;
    if(e.code==='Space' && e.target.closest('button')) return;
    if(e.key==='Escape') {$('context').hidden=true;return;}
    if(e.code==='Space') {e.preventDefault();play();}
    else if(e.key.toLowerCase()==='s'&&!e.ctrlKey&&!e.metaKey) split();
    else if(e.key.toLowerCase()==='i'&&!e.ctrlKey&&!e.metaKey) mark('start');
    else if(e.key.toLowerCase()==='o'&&!e.ctrlKey&&!e.metaKey) mark('end');
    else if(['Delete','Backspace'].includes(e.key)) {e.preventDefault();remove();}
    else if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='z') {e.preventDefault();e.shiftKey?redoAction():undoAction();}
    else if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='y') {e.preventDefault();redoAction();}
    else if(['ArrowLeft','ArrowRight'].includes(e.key)&&selected.size) {
      e.preventDefault();const before=snapshot(), d=applyDelta(linkedSet(selected),'move',e.key==='ArrowRight'?1:-1);
      if(d) {real('move',{ids:[...selected],delta:d});refreshReal();}
    }
  });
  async function generateReal(data) {
    message('Generando narraciones…');
    try {
      const response=await fetch('/api/action',{method:'POST',headers:{'Content-Type':'application/json','X-Video-Studio':'1'},
        body:JSON.stringify({name:'generate',data:{...data,frame:head,selection:[...selected]}})});
      const result=await response.json();if(!response.ok) throw Error(result.detail||'Error de narración');
      hydrate(result);message('Narraciones generadas');
    } catch(e) {message(e.message);}
  }
  async function applyRealPanel(name,values) {
    const c=activeClips()[0];
    if(name==='newProject') {real('new',{title:values.title});return;}
    if(name==='save') {await window.realTransport.download();message('Proyecto descargado');refreshReal();return;}
    if(name==='open'&&values.legacy) {real('legacy',{path:values.legacy});return;}
    const uploadKinds={open:['open','fileName'],images:['images','fileName'],
      imageImport:['image','fileName'],videoImport:['video','fileName'],music:['music','fileName']};
    if(uploadKinds[name]) {
      const [kind,key]=uploadKinds[name];
      hydrate(await window.realTransport.upload(kind,key,'',head));message('Archivo importado');return;
    }
    if(name==='capture') {hydrate(await window.realTransport.capture(values,head));message('Captura añadida');return;}
    if(name==='export') {
      message('Exportando vídeo…');
      const response=await fetch('/api/export',{method:'POST',headers:{'Content-Type':'application/json','X-Video-Studio':'1'},
        body:JSON.stringify({resolution:values.resolution})});
      const result=await response.json();if(!response.ok) throw Error(result.detail||'Error de exportación');
      message('Vídeo guardado en '+result.path);return;
    }
    if(name==='videoClip'&&c) values.clipId=c.type==='video_audio'?c.id:clips.find(x=>x.type==='video_audio'&&x.group===c.group)?.id;
    if(name==='session') {hydrate(await window.realTransport.importSession());message('Sesión importada');return;}
    if(name==='clip'&&c) {
      for(const [key,kind] of [['imageFile','image'],['audioFile','audio']]) {
        try {hydrate(await window.realTransport.upload(kind,key,c.group,head));}
        catch(e) {if(e.message!=='Selecciona un archivo') throw e;}
      }
      values.clipId=c.id;
    }
    if(name==='settings'||name==='language') {real('settings',{panel:name,values});return;}
    real('settings',{panel:name,values});
  }
  refreshReal();
})();
