/* Estado y gestos del prototipo. No escribe proyectos ni llama al editor real. */
(() => {
  const $ = id => document.getElementById(id);
  const FPS = 30, BASE = 18 * FPS, LABEL = 210;
  const icon = name => '<svg aria-hidden="true"><use href="#i-' + name + '"/></svg>';
  const copy = x => JSON.parse(JSON.stringify(x));
  const esc = x => String(x ?? '').replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  const assets = [
    {id:'alpine', name:'Lago alpino', type:'image', look:0},
    {id:'dawn', name:'Sierra al alba', type:'image', look:1},
    {id:'valley', name:'Valle azul', type:'image', look:2},
    {id:'voice', name:'Narración', type:'audio'},
    {id:'music', name:'Ambiente', type:'audio'}
  ];
  let serial = 10;
  const clip = (id, type, name, start, end, extra={}) =>
    ({id, type, name, start:Math.round(start*FPS), end:Math.round(end*FPS), source:0, ...extra});
  let clips = [
    clip('i1','image','Lago alpino',0,5.8,{look:0,group:'a'}),
    clip('i2','image','Sierra al alba',6.4,10.8,{look:1,group:'b'}),
    clip('i3','image','Valle azul · vídeo',10.8,18,{look:2,group:'c',media:'video'}),
    clip('va3','video_audio','Audio vídeo · 03',10.8,18,{group:'c',source:0}),
    clip('v1','voice','Narración 01',0,5.8,{group:'a',source:0}),
    clip('v2','voice','Narración 02',6.4,10.8,{group:'b',source:192}),
    clip('v3','voice','Narración 03',10.8,18,{group:'c',source:324}),
    clip('s1','subtitle','Texto de apertura',0,5.8,{group:'a',subLinked:true}),
    clip('s2','subtitle','Montañas al amanecer',6.4,10.8,{group:'b',subLinked:true}),
    clip('s3','subtitle','El valle azul',10.8,18,{group:'c',subLinked:true}),
    clip('m1','music','Ambiente',0,18,{source:0})
  ];
  let selected = new Set(['i1']), head = 105, pps = 54, playing = false, lastTick = 0;
  let undo = [], redo = [], tab = 'properties', filter = 'all', chosen = null, toastTimer, lastClipClick=null;
  let markStart = 0, markEnd = BASE, frameLook = -1;
  let enabled = {video_audio:true,subtitle:true,music:true}, boundaryLinks={}, dissolves={}, projectTitle='Horizontes / Episodio 01', config={};
  const total = () => Math.max(BASE, ...clips.map(c => c.end));
  const time = f => {
    f = Math.max(0, Math.round(f));
    return [Math.floor(f / (FPS*60)), Math.floor(f/FPS)%60, f%FPS].map(n=>String(n).padStart(2,'0')).join(':');
  };
  const seconds = f => (f/FPS).toFixed(2);
  const snapshot = () => ({clips:copy(clips), selected:[...selected], head, markStart, markEnd, enabled:copy(enabled), boundaryLinks:copy(boundaryLinks),dissolves:copy(dissolves),projectTitle,config:copy(config)});
  const restore = s => {clips=copy(s.clips); selected=new Set(s.selected); head=s.head; markStart=s.markStart; markEnd=s.markEnd; enabled=copy(s.enabled);boundaryLinks=copy(s.boundaryLinks);dissolves=copy(s.dissolves||{});projectTitle=s.projectTitle;config=copy(s.config);render();};
  function record(before, label) {
    undo.push({state:before,label}); if(undo.length>30) undo.shift();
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
      if(source) links.push([source,c,c.type==='subtitle'?c.subLinked!==false:c.visualLinked!==false]);
    }
    return links;
  }
  function renderAssets() {
    const q=$('search').value.toLocaleLowerCase('es');
    const rows=assets.filter(a=>(filter==='all'||a.type===filter) && a.name.toLocaleLowerCase('es').includes(q));
    $('assetCount').textContent=rows.length;
    $('assets').innerHTML=rows.map(a=>`<button class="asset ${chosen===a.id?'chosen':''}" data-asset="${a.id}" title="Seleccionar ${esc(a.name)}">
      <span class="asset-art">${a.type==='image'?`<img class="look-${a.look}" src="landscape.svg" alt="">`:icon(a.id==='voice'?'audio':'music')}</span>
      <span class="asset-caption">${esc(a.name)}</span></button>`).join('') || '<span class="hint">Sin resultados</span>';
    if(chosen && rows.some(a=>a.id===chosen)) {
      $('assets').insertAdjacentHTML('beforeend','<button class="primary asset-add" id="addAsset">Añadir al montaje</button>');
      $('addAsset').onclick=addAsset;
    }
    document.querySelectorAll('[data-asset]').forEach(b=>b.onclick=()=>{
      chosen=b.dataset.asset; renderAssets();
      const a=assets.find(x=>x.id===chosen);
      if(a.type==='image') setFrame(a.look);
      message('Recurso seleccionado · '+a.name);
    });
  }
  function addAsset() {
    const a=assets.find(x=>x.id===chosen); if(!a) return;
    const before=snapshot(), type=a.type==='image'?'image':a.id==='voice'?'voice':'music';
    const start=Math.max(0,...clips.filter(c=>c.type===type).map(c=>c.end));
    const c={id:'new'+serial++,type,name:a.name,start,end:start+3*FPS,source:0,look:a.look};
    clips.push(c); selected=new Set([c.id]); head=start; record(before,'Recurso añadido');
  }
  function waveform(c) {
    const peaks=(window.samplePeaks||{})[c.type==='video_audio'?'voice':c.type] || [];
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
    const width=Math.max(total()/FPS+2,20)*pps;
    const canvas=$('canvas'); canvas.style.setProperty('--pps',pps+'px'); canvas.style.width=(width+LABEL)+'px';
    const ticks=Array.from({length:Math.floor(width/pps)+1},(_,i)=>
      `<span class="tick" style="left:${i*pps}px">${String(i).padStart(2,'0')}s</span>`).join('');
    let html=`<div class="ruler-row"><div class="track-label">TIEMPO</div><div class="ruler" style="width:${width}px">${ticks}</div></div>`;
    const tracks=[
      ['image','Visual','image',[['imageImport','Añadir imagen','plus'],['videoImport','Añadir vídeo','film']]],
      ['video_audio','Audio vídeo','audio',[['toggleVideo','Activar o desactivar audio de vídeo','eye'],['videoVolume','Volumen de audio de vídeo','audio']]],
      ['voice','Voz','audio',[['voiceVolume','Volumen de voz','audio']]],
      ['subtitle','Subtítulos','sliders',[['toggleSubtitle','Activar o desactivar subtítulos','eye'],['subtitles','Editar subtítulos y estilo','sliders']]],
      ['music','Música','music',[['toggleMusic','Activar o desactivar música','eye'],['musicVolume','Volumen de música','audio'],['music','Añadir música','plus']]]
    ];
    for(const [type,label,ico,actions] of tracks) {
      const state={toggleVideo:enabled.video_audio,toggleSubtitle:enabled.subtitle,toggleMusic:enabled.music};
      const buttons=actions.map(([key,title,im])=>`<button ${key.startsWith('toggle')?'data-command':'data-panel'}="${key}" ${key in state?'aria-pressed="'+state[key]+'"':''} title="${title}" aria-label="${title}">${icon(im)}</button>`).join('');
      html+=`<div class="track-row"><div class="track-label">${icon(ico)} <span class="track-title">${label}</span><div class="track-actions">${buttons}</div></div><div class="track-lane" data-lane="${type}" style="width:${width}px">`;
      for(const c of clips.filter(x=>x.type===type)) {
        const left=c.start/FPS*pps, w=Math.max(4,(c.end-c.start)/FPS*pps);
        const art=type==='image'?`<img class="clip-art look-${c.look||0}" src="${esc(c.src||'landscape.svg')}" alt="">`:type==='subtitle'?'':waveform(c);
        html+=`<button class="clip ${type} ${selected.has(c.id)?'selected':''} ${enabled[type]===false||c.enabled===false?'off':''}" data-id="${c.id}" style="left:${left}px;width:${w}px" title="${esc(c.name)} · ${time(c.start)}">
          ${art}${c.group && (type!=='subtitle'||c.subLinked)?`<span class="clip-link" title="Clip vinculado">${icon('link')}</span>`:''}<span class="trim start" data-edge="start"></span><span class="trim end" data-edge="end"></span>
          <span class="clip-name">${esc(c.name)}</span></button>`;
      }
      html+='</div></div>';
    }
    const visuals=clips.filter(c=>c.type==='image').sort((a,b)=>a.start-b.start);
    for(const [a,b,on] of pairLinks()) {
      const title=b.type==='subtitle'?'Voz y subtítulos':b.type==='video_audio'?'Vídeo y su audio':'Visual y voz';
      const top=b.type==='subtitle'?177:b.type==='video_audio'?73:125;
      html+=`<button class="pair-btn" data-command="pairLink" data-target="${b.id}" title="${on?'Romper enlace':'Enlazar'} · ${title}" aria-label="${on?'Romper enlace':'Enlazar'} · ${title}" aria-pressed="${on}" style="left:${LABEL+(Math.max(a.start,b.start)/FPS)*pps+16}px;top:${top}px">${icon('link')}</button>`;
    }
    for(let i=1;i<visuals.length;i++) {
      const a=visuals[i-1],b=visuals[i],on=boundaryLinks[a.id+':'+b.id]===true;
      const tip=on?'Romper enlace entre bloques':'Unir con el bloque anterior';
      html+=`<button class="boundary-btn" data-command="boundary" data-left="${a.id}" data-right="${b.id}" title="${tip}" aria-label="${tip}" aria-pressed="${on}" style="left:${LABEL+b.start/FPS*pps-9}px">◇</button>`;
      if(a.end===b.start) html+=`<button class="dissolve-btn" data-command="dissolve" data-left="${a.id}" data-right="${b.id}" aria-pressed="${dissolves[a.id+':'+b.id]!==false}" title="Activar o desactivar disolución de frontera" aria-label="Disolución de frontera" style="left:${LABEL+b.start/FPS*pps-8}px">◆</button>`;
    }
    html+=`<div class="range-mark" data-mark="I" style="left:${LABEL+markStart/FPS*pps}px"></div><div class="range-mark" data-mark="F" style="left:${LABEL+Math.min(markEnd,total())/FPS*pps}px"></div><div class="playhead" id="playhead" style="left:${LABEL+head/FPS*pps}px"></div>`;
    canvas.innerHTML=html;
    canvas.querySelector('.ruler').onpointerdown=e=>seekAt(e);
    canvas.querySelectorAll('.track-lane').forEach(l=>l.onpointerdown=e=>{if(e.target===l) seekAt(e);});
    canvas.querySelectorAll('.clip').forEach(el=>{
      el.onpointerdown=e=>beginDrag(e,el.dataset.id,e.target.dataset.edge || 'move');
      el.onclick=e=>{
        if(e.detail!==0) return;
        const id=el.dataset.id;select(id,e.shiftKey);
        $('canvas').querySelector('[data-id="'+id+'"]')?.focus({preventScroll:true});
      };
      el.oncontextmenu=e=>{e.preventDefault(); select(el.dataset.id); showContext(e.clientX,e.clientY);};
    });
    updateClock();
  }
  function seekAt(e) {
    const rect=e.currentTarget.getBoundingClientRect();
    head=clamp(Math.round((e.clientX-rect.left)/pps*FPS),0,total());
    stop(); updateClock();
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
      if(edge==='move') {c.start+=delta;c.end+=delta;}
      else if(edge==='start') {c.start+=delta;c.source+=delta;}
      else c.end+=delta;
    }
    return delta;
  }
  function beginDrag(e,id,edge) {
    if(e.button!==0) return;
    e.preventDefault(); stop();
    if(!selected.has(id)) select(id,e.shiftKey);
    else if(e.shiftKey && edge==='move') {select(id,true);return;}
    const before=snapshot(), origin=e.clientX, ids=linkedSet(selected);
    let changed=false, moved=false;
    function move(ev) {
      const raw=(ev.clientX-origin)/pps*FPS;
      if(Math.abs(ev.clientX-origin)<3 && !moved) return;
      moved=true; clips=copy(before.clips);
      const snap=snapDelta(ids,edge,raw);
      const d=applyDelta(ids,edge,snap.delta); changed=d!==0;
      renderTimeline(); renderInspector();
      if(snap.at!==null && d===snap.delta) {
        const guide=document.createElement('div');guide.className='snap-guide';
        guide.style.left=(LABEL+snap.at/FPS*pps)+'px';$('canvas').appendChild(guide);
      }
    }
    function up() {
      window.removeEventListener('pointermove',move);window.removeEventListener('pointerup',up);
      window.removeEventListener('pointercancel',cancel);
      if(changed) record(before,edge==='move'?'Clips desplazados':'Borde ajustado');
      else {
        renderTimeline();
        if(!moved&&edge==='move') {
          const now=Date.now();
          if(lastClipClick?.id===id&&now-lastClipClick.time<350) {
            lastClipClick=null;const c=clips.find(x=>x.id===id);
            window.StudioPanels?.open(({video_audio:'videoClip',subtitle:'subtitles',music:'music'})[c.type]||'clip');
          } else lastClipClick={id,time:now};
        }
      }
    }
    function cancel() {clips=copy(before.clips);changed=false;up();render();}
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
  function updateClock() {
    $('current').textContent=time(head); $('duration').textContent=time(total());
    if($('playhead')) $('playhead').style.left=(LABEL+head/FPS*pps)+'px';
    const image=clips.find(c=>c.type==='image'&&head>=c.start&&head<c.end);
    const look=image?image.look||0:-1; if(look!==frameLook) setFrame(look);
    const sub=enabled.subtitle&&clips.find(c=>c.type==='subtitle'&&head>=c.start&&head<c.end);
    $('stageSubtitle').textContent=sub?sub.name:'';
  }
  function renderInspector() {
    document.querySelectorAll('[data-inspect]').forEach(b=>b.classList.toggle('active',b.dataset.inspect===tab));
    const body=$('inspectorBody');
    if(tab==='history') {
      body.innerHTML='<button class="history-row" data-history="0">Estado inicial</button>'+
        undo.map((x,i)=>`<button class="history-row" data-history="${i+1}">${icon('clock')} ${esc(x.label)}</button>`).reverse().join('')+
        redo.slice().reverse().map((x,i)=>`<button class="history-row" data-history="${undo.length+i+1}">${esc(x.label)} · Rehacer</button>`).join('');
      body.querySelectorAll('[data-history]').forEach(b=>b.onclick=()=>{
        const target=Number(b.dataset.history);
        while(undo.length>target) undoAction();
        while(undo.length<target&&redo.length) redoAction();
        renderInspector();
      });
      return;
    }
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
      <p class="hint">Arrastra el clip o sus bordes para ajustar el montaje.</p>`;
    $('propStart').onchange=e=>changeProperty(c.id,'move',Math.round(Number(e.target.value)*FPS)-c.start);
    $('propLength').onchange=e=>changeProperty(c.id,'end',Math.round(Number(e.target.value)*FPS)-(c.end-c.start));
  }
  function changeProperty(id,edge,delta) {
    if(!Number.isFinite(delta)) {renderInspector();return;}
    const before=snapshot(), ids=linkedSet(new Set([id]));
    const d=applyDelta(ids,edge,delta);
    if(d) record(before,'Propiedades actualizadas'); else {renderInspector();message('Límite de edición alcanzado');}
  }
  function render() {
    renderTimeline();renderInspector();
    document.querySelector('.project-name strong').textContent=projectTitle;
    $('undo').disabled=!undo.length; $('redo').disabled=!redo.length;
    $('split').disabled=!selected.size; $('link').disabled=!selected.size;
  }
  function split() {
    const ids=linkedSet(selected), targets=clips.filter(c=>ids.includes(c.id)&&head>c.start&&head<c.end);
    if(!targets.length) {message('Sitúa el cursor dentro del clip seleccionado');return;}
    const before=snapshot(), newGroup='g'+serial++;
    const fresh=[];
    for(const c of targets) {
      const right={...c,id:'split'+serial++,start:head,source:c.source+head-c.start,group:c.group?newGroup:null};
      c.end=head;fresh.push(right);
    }
    clips.push(...fresh);selected=new Set(fresh.map(c=>c.id));record(before,'Clip dividido');
  }
  function toggleLink() {
    const c=activeClips()[0]; if(!c) return;
    const pair=pairLinks().find(([a,b])=>a.id===c.id||b.id===c.id);
    if(pair) return togglePair(pair[1].id);
    const before=snapshot();
    if(c.type==='subtitle' && c.group) {c.subLinked=!c.subLinked;}
    else if(c.group) {for(const x of clips.filter(x=>x.group===c.group && x.type!=='subtitle')) x.group=null;}
    else {
      const mate=clips.find(x=>x.type!==c.type && x.type!=='music' && !x.group && x.start===c.start && x.end===c.end);
      if(!mate) {message('No hay un clip compatible en el mismo intervalo');return;}
      c.group=mate.group='g'+serial++;
    }
    record(before,'Vinculación actualizada');
  }
  function togglePair(id) {
    const pair=pairLinks().find(([,b])=>b.id===id);if(!pair) return;
    const before=snapshot(),[,b,on]=pair;
    if(b.type==='subtitle') b.subLinked=!on; else b.visualLinked=!on;
    record(before,on?'Enlace desactivado':'Enlace activado');
  }
  function command(name,meta={}) {
    if(name==='link') return toggleLink();
    if(name==='split') return split();
    if(name==='delete') return remove();
    if(name==='deleteConfirmed') return remove(true);
    const before=snapshot();
    if(name==='pairLink') return togglePair(meta.target);
    if(name==='dissolve') {
      const visuals=clips.filter(c=>c.type==='image').sort((a,b)=>a.start-b.start);
      const pair=visuals.slice(1).map((b,i)=>[visuals[i],b]).find(([a,b])=>a.end===b.start&&
        ((a.id===meta.left&&b.id===meta.right)||(!meta.left&&(selected.has(b.id)||head===b.start))));
      if(!pair) {message('Selecciona el visual derecho de una frontera contigua o sitúa el cursor en ella');return;}
      const key=pair[0].id+':'+pair[1].id;dissolves[key]=dissolves[key]===false;
      record(before,dissolves[key]?'Disolución activada':'Disolución desactivada');
    } else if(name==='boundary') {
      const a=clips.find(c=>c.id===meta.left),b=clips.find(c=>c.id===meta.right);if(!a||!b)return;
      const key=a.id+':'+b.id;
      if(boundaryLinks[key]) boundaryLinks[key]=false;
      else {
        const ids=linkedSet(new Set([b.id])), delta=a.end-b.start, range=limits(ids,'move');
        if(delta<range[0]||delta>range[1]) {message('No hay espacio para unir los bloques');return;}
        applyDelta(ids,'move',delta);boundaryLinks[key]=true;
      }
      record(before,boundaryLinks[key]?'Bloques unidos':'Bloques separados');
    } else if(name==='toggleVideo'||name==='toggleSubtitle'||name==='toggleMusic') {
      const key={toggleVideo:'video_audio',toggleSubtitle:'subtitle',toggleMusic:'music'}[name];
      enabled[key]=!enabled[key];record(before,(enabled[key]?'Activada':'Desactivada')+' · '+key);
    } else if(name==='addBlock') {
      const start=Math.max(0,...clips.filter(c=>c.type==='image').map(c=>c.end)), group='g'+serial++;
      const id='new'+serial++;
      clips.push({id,type:'image',name:'Bloque nuevo',start,end:start+3*FPS,source:0,look:0,group});
      clips.push({id:'new'+serial++,type:'voice',name:'Voz pendiente',start,end:start+3*FPS,source:0,group});
      selected=new Set([id]);head=start;record(before,'Bloque añadido');
    } else if(name==='retry') message('Simulación · narraciones pendientes revisadas');
    else if(name==='new') window.StudioPanels?.open('newProject');
    else if(name==='autoRange') {markStart=0;markEnd=total();record(before,'Intervalo automático');}
  }
  function applyPanel(name,values) {
    if(name==='export') {config.export=copy(values);simulateExport();return;}
    if(name==='newProject'||name==='open'||name==='images'||name==='session') {
      const before=snapshot();
      if(name==='newProject') {clips=[];selected.clear();head=0;projectTitle=values.title||'Proyecto nuevo';}
      else if(name==='open') {message('Simulación de apertura de proyecto');return;}
      else {message('Preparación de ejemplo completada');return;}
      record(before,'Proyecto de ejemplo creado');return;
    }
    if(['imageImport','videoImport','music','capture'].includes(name)) {
      const before=snapshot(), type=name==='music'?'music':'image';
      const start=type==='music'?Math.max(0,...clips.filter(c=>c.type==='music').map(c=>c.end)):head;
      const id='import'+serial++, media=name==='videoImport'||values.captureMode==='Vídeo sin audio'?'video':undefined;
      const c={id,type,name:values.fileName||values.name||({capture:'Captura de ejemplo',music:'Música de ejemplo',videoImport:'Vídeo de ejemplo',imageImport:'Imagen de ejemplo'}[name]),start,end:start+2*FPS,source:0,look:0,media};
      const collisions=clips.filter(x=>x.type===type&&x.end>start);
      if(collisions.length) {c.start=Math.max(...collisions.map(x=>x.end));c.end=c.start+2*FPS;}
      clips.push(c);selected=new Set([id]);head=c.start;record(before,'Recurso de ejemplo añadido');return;
    }
    const before=snapshot(), c=activeClips()[0];
    if(name==='clip'&&c) {c.script=values.script;c.voice=values.voice;c.language=values.language;c.speed=values.speed;}
    else if(name==='videoClip'&&c) {
      const audio=c.type==='video_audio'?c:clips.find(x=>x.type==='video_audio'&&x.group===c.group);
      if(audio) {audio.volume=values.volume;audio.enabled=values.enabled;}
    }
    else if(name==='title') projectTitle=values.title||projectTitle;
    if(['voiceVolume','videoVolume','musicVolume','volumes'].includes(name)) {
      config.volumes={...config.volumes,...Object.fromEntries(Object.entries(values).filter(([k])=>['voiceVolume','videoVolume','musicVolume'].includes(k)))};
    } else config[name]=copy(values);
    record(before,'Configuración · '+name);
  }
  window.studioPrototype={
    selected:()=>copy(activeClips()[0]||null), config:name=>copy(
      ['voiceVolume','videoVolume','musicVolume','volumes'].includes(name)?{...config.volumes,...config[name]}:config[name]||{}),
    dirty:()=>undo.length>0, confirm:confirmAction,
    videoAudio:()=>{const c=activeClips()[0];return copy(c?.type==='video_audio'?c:clips.find(x=>x.type==='video_audio'&&x.group===c?.group)||null);},
    apply:applyPanel, command, notify:message, seek:()=>head/FPS, title:()=>projectTitle
  };
  function remove(confirmed=false) {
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
  function mark(side) {
    if((side==='start' && head>=markEnd)||(side==='end' && head<=markStart)) {
      message('El intervalo debe tener duración positiva');return;
    }
    const before=snapshot();if(side==='start') markStart=head;else markEnd=head;
    record(before,side==='start'?'Inicio marcado':'Fin marcado');
  }
  function undoAction() {
    if(!undo.length) return;
    const row=undo.pop();redo.push({state:snapshot(),label:row.label});restore(row.state);message('Acción deshecha');
  }
  function redoAction() {
    if(!redo.length) return;
    const row=redo.pop();undo.push({state:snapshot(),label:row.label});restore(row.state);message('Acción rehecha');
  }
  function stop() {
    playing=false;lastTick=0;$('play').innerHTML=icon('play');$('play').setAttribute('aria-label','Reproducir');
  }
  function play() {
    if(playing) {stop();return;}
    if(head>=total()) head=0;
    playing=true;lastTick=0;$('play').innerHTML=icon('pause');$('play').setAttribute('aria-label','Pausar');
    requestAnimationFrame(tick);
  }
  let fractional=0;
  function tick(now) {
    if(!playing) return;
    if(lastTick) {
      fractional+=(now-lastTick)*FPS/1000;
      const advance=Math.floor(fractional);fractional-=advance;head=Math.min(total(),head+advance);
    }
    lastTick=now;updateClock();
    if(head>=total()) {stop();fractional=0;} else requestAnimationFrame(tick);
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
    $('mutePreview').title=Number(v.value)?'Silenciar vista previa':'Restaurar volumen';
  };
  $('previewVolume').oninput=()=>{$('mutePreview').setAttribute('aria-pressed',String(Number($('previewVolume').value)===0));};
  $('zoom').oninput=e=>zoom(e.target.value);$('zoomIn').onclick=()=>zoom(pps+12);$('zoomOut').onclick=()=>zoom(pps-12);
  let exportTimer;
  function simulateExport() {
    stop();$('exportProgress').value=0;$('exportDialog').showModal();
    exportTimer=setInterval(()=>{
      $('exportProgress').value+=5;
      if($('exportProgress').value>=100) {
        clearInterval(exportTimer);$('exportDialog').close();message('Simulación completada');
      }
    },120);
  }
  $('export').onclick=()=>window.StudioPanels?.open('export');
  function cancelExport() {clearInterval(exportTimer);$('exportDialog').close();message('Simulación cancelada');}
  $('cancelExport').onclick=cancelExport;
  $('exportDialog').addEventListener('cancel',e=>{e.preventDefault();cancelExport();});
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
      if(d) record(before,'Selección desplazada un fotograma');
    }
  });
  renderAssets();render();
})();
