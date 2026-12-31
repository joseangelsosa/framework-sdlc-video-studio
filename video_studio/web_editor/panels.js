/* Formularios conectados a la sesión local de Video Studio. */
(() => {
  const $=id=>document.getElementById(id), api=()=>window.studioEditor;
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const clone=x=>JSON.parse(JSON.stringify(x));
  const F=(key,label,type='text',options=null,extra={})=>({key,label,type,options,...extra});
  const S=(key,label,options)=>F(key,label,'select',options);
  const B=(key,label)=>F(key,label,'checkbox');
  const N=(key,label,min,max,step=1)=>F(key,label,'number',null,{min,max,step});
  const T=(key,label)=>F(key,label,'textarea');
  const file=(key,label,accept,multiple=false)=>F(key,label,'file',null,{accept,multiple});
  const note=text=>({note:text});
  const actions=(...items)=>({actions:items});
  const heading=text=>({heading:text});
  const voices={es:['ef_dora','em_alex'],'en-US':['af_heart','am_michael'],'en-GB':['bf_emma','bm_george']};
  const langs=['auto','es','en-US','en-GB'], resolutions=['720p','1024','480p','360p'];
  const panelData=window.realTransport.get('/api/panel-data');
  const profileDefaults=panelData.defaults;
  let profiles=clone(panelData.profiles), promptTexts=clone(panelData.prompts);
  window.editorHelp=panelData.help;
  const promptNames={general:'General',visual_guidance:'Guía visual',images:'Guion desde imágenes',
    session_legacy:'Sesión con vídeo',session_metadata:'Sesión con metadatos',
    session_mixed:'Sesión con visuales',original:'Priorizar original',generated:'Generar visuales'};
  const defaultPrompts=clone(panelData.defaultPrompts);
  const profileOptions=mode=>profiles.filter(p=>p.mode===mode).map(p=>[p.id,p.title]);
  const voiceFields=prefix=>{
    const k=x=>prefix+x;
    const language=draft?.language||'auto';
    const first=S(k('language'),'Idioma de narración',langs);
    if(language!=='auto') return [first,S(k('voice'),'Voz predeterminada',voices[language]||voices.es),N(k('speed'),'Velocidad',.5,2,.1)];
    return [first,S(k('english'),'Variante de inglés',['en-US','en-GB']),
      S(k('esVoice'),'Voz en español',voices.es),N(k('esSpeed'),'Velocidad en español',.5,2,.1),
      S(k('usVoice'),'Voz en inglés de EE. UU.',voices['en-US']),N(k('usSpeed'),'Velocidad en inglés de EE. UU.',.5,2,.1),
      S(k('gbVoice'),'Voz en inglés del Reino Unido',voices['en-GB']),N(k('gbSpeed'),'Velocidad en inglés del Reino Unido',.5,2,.1)];
  };
  const videoFields=p=>[S(p+'resolution','Resolución final',resolutions),N(p+'scale','Escala de la línea temporal',1,160),
    F(p+'startColor','Color de inicio','color'),F(p+'endColor','Color de final','color')];
  const audioFields=p=>[N(p+'voiceVolume','Volumen de voz (%)',0,100),N(p+'musicVolume','Volumen de música (%)',0,100),
    N(p+'videoVolume','Volumen de audio de vídeo (%)',0,100),B(p+'musicEnabled','Activar pista de música'),B(p+'videoEnabled','Activar audio de vídeo')];
  const subFields=p=>[B(p+'subEnabled','Activar pista de subtítulos'),N(p+'subSize','Tamaño de letra (%)',2,8,.1),
    S(p+'subColor','Color de texto',['Blanco','Negro']),S(p+'subBgColor','Color de fondo',['Negro','Blanco']),N(p+'subOpacity','Opacidad del fondo (%)',0,100)];
  const defaults={theme:'Oscuro',uiLanguage:'ES',ffmpeg:'ffmpeg',ffprobe:'ffprobe',python:'auto',
    projectsPath:'~/Documents/Video Studio',exportsPath:'workspace/exports',resolution:'720p',scale:70,
    startColor:'#000000',endColor:'#000000',voiceVolume:100,musicVolume:20,videoVolume:100,
    musicEnabled:true,videoEnabled:true,subEnabled:true,subSize:4.5,subColor:'Blanco',subBgColor:'Negro',subOpacity:68,
    language:'auto',english:'en-US',esVoice:'ef_dora',esSpeed:.9,usVoice:'af_heart',usSpeed:1,
    gbVoice:'bf_emma',gbSpeed:1,voice:'ef_dora',speed:.9,imageProfile:'imagenes',sessionProfile:'demo-corta',
    policy:'original',title:'Horizontes / Episodio 01',mode:'Imagen',captureMode:'Imagen',
    captureArea:'Ventana completa',subTitle:'Texto de apertura',enabled:true,volume:100,
    script:'La luz del amanecer ilumina las montañas.',fileName:'',profile:'imagenes',
    promptKey:'general',profileMode:'session',profileTitle:'',instructions:'',phrase:'',
    terms:[{term:'Video Studio',reading:'Vídeo Estudio'}],
    cues:[{start:0,end:2,text:'La luz del amanecer'},{start:2,end:5,text:'ilumina las montañas.'}],
    dissolve:true,transcript:'',reference:'',logo:'',skip:false,overwrite:false,
    topic:'getting-started',capturePreview:false,regionX:15,regionY:15,regionW:65,regionH:65};
  const groups={
    general:[S('theme','Tema',['Oscuro','Claro']),S('uiLanguage','Idioma de la interfaz',['ES','EN'])],
    tools:[F('ffmpeg','FFmpeg'),F('ffprobe','FFprobe'),F('python','Python de Kokoro'),
      F('projectsPath','Carpeta de proyectos'),F('exportsPath','Carpeta de exportación')],
    video:videoFields(''),audio:audioFields(''),subtitles:subFields(''),
    preparation:[S('imageProfile','Perfil de imágenes',()=>profileOptions('images')),
      S('sessionProfile','Perfil de sesión',()=>profileOptions('session')),
      S('policy','Prioridad de las imágenes',[['original','Priorizar original'],['generated','Generar visuales']])],
    prompts:[actions(['prompts','Editar instrucciones'],['profiles','Perfiles de prompts'],['help','Abrir ayuda']),
      note('Los editores guardan sus cambios por separado. Archivos personales · ~/.config/video-studio')]
  };
  const settingsSections=[['general','General'],['tools','Herramientas y carpetas'],['projects','Proyectos nuevos'],
    ['preparation','Preparación'],['prompts','Prompts']];
  const projectSections=[['video','Vídeo'],['audio','Audio'],['subtitles','Subtítulos'],['voice','Narración']];
  const sliderOnly=new Set(['subSize','subOpacity','voiceVolume','musicVolume','videoVolume','volume']);
  const visualNumbers=new Set(['scale','voiceVolume','musicVolume','videoVolume','subSize','subOpacity',
    'speed','esSpeed','usSpeed','gbSpeed']);
  const sectionKeys={
    video:['resolution','scale','startColor','endColor'],
    audio:['voiceVolume','musicVolume','videoVolume','musicEnabled','videoEnabled'],
    subtitles:['subEnabled','subSize','subColor','subBgColor','subOpacity'],
    voice:['language','english','esVoice','esSpeed','usVoice','usSpeed','gbVoice','gbSpeed','voice','speed']
  };
  const numericLimits={scale:[1,160,1,'video'],voiceVolume:[0,100,1,'audio'],musicVolume:[0,100,1,'audio'],
    videoVolume:[0,100,1,'audio'],subSize:[2,8,.1,'subtitles'],subOpacity:[0,100,1,'subtitles'],
    speed:[.5,2,.1,'voice'],esSpeed:[.5,2,.1,'voice'],usSpeed:[.5,2,.1,'voice'],gbSpeed:[.5,2,.1,'voice']};
  let sampleAudio=null;
  function stopSample() {if(sampleAudio){sampleAudio.pause();sampleAudio=null;}}
  function playSample(kind,values) {
    stopSample();
    const audio=new Audio(kind==='music'?'music-test.wav':'voice-test.wav');
    sampleAudio=audio;audio.sampleKind=kind;updateSampleAudio(values);
    audio.onended=()=>{if(sampleAudio===audio)sampleAudio=null;};
    audio.play().catch(()=>{$('panelMessage').textContent='No se pudo reproducir la muestra local';});
  }
  function updateSampleAudio(values) {
    if(!sampleAudio) return;
    const kind=sampleAudio.sampleKind;
    sampleAudio.volume=Math.max(0,Math.min(1,Number(values[kind==='music'?'musicVolume':'voiceVolume'])/100||0));
    if(kind==='voice') {
      const speed=values.language==='auto'?values.esSpeed:values.speed;
      sampleAudio.playbackRate=Math.max(.5,Math.min(2,Number(speed)||1));
    }
  }
  const definitions={
    title:['Título del vídeo',[F('title','Título del vídeo')]],
    save:['Guardar proyecto',[
      note('Se descargará el ZIP completo del proyecto.')]],
    open:['Abrir proyecto',[file('fileName','Seleccionar proyecto ZIP','.zip'),
      F('legacy','Ruta del project.json o su carpeta'),actions(['legacyOpen','Abrir proyecto anterior']),
      note('Selecciona el ZIP de Video Studio para abrirlo.')]],
    newProject:['Edición manual',[F('title','Título del vídeo'),note('Crea un montaje vacío.')]],
    voice:['Voz del proyecto',[]],
    volumes:['Volúmenes del proyecto',audioFields('').slice(0,3)],
    voiceVolume:['Volumen de voz',[N('voiceVolume','Volumen de voz (%)',0,100)]],
    videoVolume:['Volumen de audio de vídeo',[N('videoVolume','Volumen de audio de vídeo (%)',0,100)]],
    musicVolume:['Volumen de música',[N('musicVolume','Volumen de música (%)',0,100)]],
    fades:['Fundidos del vídeo',videoFields('').slice(2)],
    pronunciation:['Diccionario de pronunciación',[{special:'terms'},F('phrase','Frase de prueba'),
      actions(['listen','Escuchar frase con sustituciones'])]],
    subtitles:['Subtítulos de voz',[...subFields('').slice(1),S('subTitle','Narración',()=>api().subtitleOptions()),
      {special:'cues'},actions(['cueAdd','Añadir frase'],['cueEstimate','Estimar desde el guion'])]],
    music:['Música de fondo',[note('Abre una pista recomendada en Pixabay y descárgala a tu equipo.'),
      {special:'musicLinks'},file('fileName','Arrastra o selecciona un audio','.mp3,.wav,.m4a,.flac,.ogg'),
      note('La música anterior se conserva si el archivo no es válido.')]],
    imageImport:['Añadir imagen en el cursor',[file('fileName','Importar imagen','.png,.jpg,.jpeg,.webp'),
      note('La inserción de ejemplo respeta el espacio disponible en la pista.')]],
    videoImport:['Añadir vídeo al montaje',[file('fileName','Importar vídeo','video/*,.mkv'),
      note('El audio original aparece en su pista si está disponible.')]],
    videoClip:['Audio del clip de vídeo',[B('enabled','Activado'),N('volume','Volumen (%)',0,100)]],
    dissolve:['Disolución entre clips',[B('dissolve','Activar disolución de frontera'),
      note('La disolución visual dura hasta medio segundo y conserva la duración del montaje.')]],
    export:['Exportar vídeo',[S('resolution','Resolución final',resolutions),actions(['validate','Validar entradas']),
      note('Se exportará el montaje con FFmpeg.')]],
    capture:['Capturar pantalla',[S('captureMode','Tipo de captura',['Imagen','Vídeo sin audio']),
      S('captureArea','Superficie',['Ventana completa','Región parcial']),
      actions(['capturePreview','Previsualizar región']),{special:'captureRegion'},
      note('En la aplicación real el navegador solicita permiso para compartir una superficie.')]],
    clip:['Detalles del bloque',[T('script','Guion'),S('language','Idioma',langs),
      S('voice','Voz',['ef_dora','em_alex','af_heart','am_michael','bf_emma','bm_george']),N('speed','Velocidad',.5,2,.1),
      file('imageFile','Importar imagen','.png,.jpg,.jpeg,.webp'),file('audioFile','Importar audio','.wav,.mp3,.m4a,.flac,.ogg'),
      actions(['inheritVoice','Usar voz del proyecto'],['generateVoice','Generar o regenerar narración'],['deleteClip','Eliminar bloque']),
      note('Los cambios se aplican al bloque seleccionado.')]],
    language:['Idioma de la interfaz',[S('uiLanguage','Idioma',['ES','EN'])]],
    about:['Información de Video Studio',[note('Video Studio · Prototipo de edición local. Proyecto desarrollado por José Ángel Sosa. Licencia MIT.')]],
    help:['Ayuda de Video Studio',[S('topic','Tema',()=>window.editorHelp.map(t=>[t.id,t.title])),
      {special:'helpBody'},actions(['coverage','Guía de controles'])]],
    coverage:['Guía de controles',[{special:'coverage'}]]
  };
  definitions.prompts=['Prompts',[S('promptKey','Instrucción',Object.entries(promptNames)),
    T('promptText','Instrucción editable'),actions(['promptRestore','Restaurar instrucción incluida']),
    note('La aplicación añade las reglas del contrato al copiar el prompt.')]];
  let current=null, stack=[], settingsPage='general', projectPage='video', wizardPage='1', profilesPage='session';
  let draft={}, original={}, mode='';
  const dialog=$('panelDialog');
  function initial(name) {
    const d={...clone(defaults),...api().config(name)};
    if(name==='save') d.destination=d.projectsPath+'/'+api().title().replaceAll('/','-')+'.zip';
    if(name==='clip'||name==='videoClip') {
      const c=name==='videoClip'?api().videoAudio():api().selected();if(c) {d.script=c.script||c.name;d.enabled=c.enabled!==false;d.volume=c.volume??100;
        d.language=c.language||'auto';d.voice=c.voice||'ef_dora';d.speed=c.speed||.9;}
    }
    if(name==='profileEdit') {const p=profiles.find(p=>p.id===mode);if(p) {d.profileTitle=p.title;d.profileMode=p.mode;d.instructions=p.instructions;}}
    if(name==='prompts'||name==='settings') d.promptText=promptTexts[d.promptKey];
    if(name==='subtitles') {
      const selected=api().selected(), options=api().subtitleOptions();
      d.subTitle=selected?.type==='subtitle'?selected.id:(options[0]?.[0]||'');
      d.lastSubTitle=d.subTitle;d.cueDrafts={};
      d.cues=localCues(api().subtitleCues(d.subTitle),api().subtitleInfo(d.subTitle));
    }
    return d;
  }
  function open(name,confirmed=false) {
    if(!dialog.open&&!confirmed&&['newProject','images','session'].includes(name)&&api().dirty()) {
      api().confirm('Hay cambios sin guardar','Guarda el proyecto actual si quieres conservarlo antes de continuar.','Continuar sin guardar')
        .then(ok=>{if(ok) open(name,true);});
      return;
    }
    stopSample();
    if(dialog.open) stack.push({current,draft,original,settingsPage,projectPage,wizardPage,profilesPage,mode});
    else stack=[];
    current=name;draft=initial(name);original=clone(draft);
    settingsPage='general';projectPage='video';wizardPage='1';profilesPage='session';
    render();if(!dialog.open) dialog.showModal();
  }
  function close(back=true) {
    stopSample();
    if(back && stack.length) {
      const previous=stack.pop();({current,draft,original,settingsPage,projectPage,wizardPage,profilesPage,mode}=previous);render();
    } else {stack=[];current=null;dialog.close();}
  }
  function nav(items,active,handler) {
    $('panelNav').innerHTML=items.map(([id,label])=>`<button class="${id===active?'active':''}" data-nav="${id}">${esc(label)}</button>`).join('');
    $('panelNav').querySelectorAll('button').forEach(b=>b.onclick=()=>handler(b.dataset.nav));
  }
  function subnav(items,active,handler) {
    const box=document.createElement('div');box.className='subnav';
    box.innerHTML=items.map(([id,label])=>`<button class="${id===active?'active':''}" data-sub="${id}">${esc(label)}</button>`).join('');
    $('panelContent').append(box);box.querySelectorAll('button').forEach(b=>b.onclick=()=>handler(b.dataset.sub));
  }
  function renderFields(fields) {
    const grid=document.createElement('div');grid.className='form-grid';$('panelContent').append(grid);
    const visual=current==='settings'&&settingsPage==='projects';
    for(const f of fields) {
      const row=document.createElement('div');row.className='form-field '+(f.type==='checkbox'?'check':'');
      if(f.note||f.heading||f.actions||f.special||['textarea','file'].includes(f.type)) row.classList.add('full');
      if(f.note) {row.innerHTML=`<p class="form-note">${esc(f.note)}</p>`;}
      else if(f.heading) row.innerHTML=`<div class="form-heading">${esc(f.heading)}</div>`;
      else if(f.actions) {
        row.innerHTML='<div class="form-actions">'+f.actions.map(([id,label])=>`<button data-form-action="${id}">${esc(label)}</button>`).join('')+'</div>';
      } else if(f.special) {row.innerHTML=special(f.special);}
      else {
        const label=document.createElement('label');label.className='form-field '+(f.type==='checkbox'?'check':'');
        const caption=document.createElement('span');caption.textContent=f.label;label.append(caption);
        let control;
        if(f.type==='select') {
          control=document.createElement('select');const opts=typeof f.options==='function'?f.options():f.options;
          for(const o of opts) {const [v,t]=Array.isArray(o)?o:[o,o];control.add(new Option(t,v));}
        } else if(f.type==='textarea') control=document.createElement('textarea');
        else {control=document.createElement('input');control.type=f.type==='number'&&sliderOnly.has(f.key)?'range':f.type;}
        control.dataset.field=f.key;
        if(visual&&f.type==='number'&&visualNumbers.has(f.key)) control.required=true;
        if(f.type==='checkbox') control.checked=!!draft[f.key];
        else if(f.type==='file') {control.accept=f.accept;control.multiple=f.multiple;}
        else {for(const k of ['min','max','step'])if(f[k]!==undefined) control[k]=f[k];control.value=draft[f.key]??'';}
        const update=()=>{
          if(f.type==='checkbox') draft[f.key]=control.checked;
          else if(f.type==='number') draft[f.key]=control.value===''?'':Number(control.value);
          else if(f.type==='file') draft[f.key]=[...control.files].map(x=>x.name).join(', ');
          else draft[f.key]=control.value;
          if(f.type==='number'&&sliderOnly.has(f.key)) {
            const output=row.querySelector('output');if(output) output.value=control.value+' %';
          }
          if(f.key==='subColor') {
            draft.subBgColor=control.value==='Negro'?'Blanco':'Negro';
            const bg=dialog.querySelector('[data-field="subBgColor"]');if(bg) bg.value=draft.subBgColor;
          }
          if(f.key==='resolution'&&visual) {
            row.querySelectorAll('[data-resolution]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.resolution===control.value)));
          }
          if(f.key==='promptText') {draft.promptDrafts??={};draft.promptDrafts[draft.promptKey]=draft.promptText;}
          if(f.key==='promptKey') {draft.promptText=draft.promptDrafts?.[draft.promptKey]??promptTexts[draft.promptKey];render();}
          if(['profile','sessionProfile'].includes(f.key)) {draft.specificPreview='';draft.promptPreview='';render();}
          if(f.key==='captureArea') render();
          if(f.key==='profileFile'&&control.files[0]) importProfile(control.files[0]);
          if(f.key==='topic') render();
          if(f.key.startsWith('region')) updateRegion();
          if(f.key==='subTitle'&&current==='subtitles') {
            draft.cueDrafts??={};saveCueDraft(draft.lastSubTitle||'Texto de apertura');
            draft.lastSubTitle=draft.subTitle;loadCueDraft(draft.subTitle);render();
          }
          if(f.key==='language'&&['voice','settings'].includes(current)) {
            if(draft.language!=='auto') {draft.voice=voices[draft.language][0];draft.speed=draft.language==='es'?.9:1;}
            render();
          }
          if(['subSize','subColor','subBgColor','subOpacity'].includes(f.key)) updateSubtitleSample();
          if(visual) refreshSettingsPreview();
        };
        control.addEventListener(f.type==='textarea'||f.type==='text'||f.type==='number'?'input':'change',update);
        label.append(control);row.append(label);
        if(f.type==='number'&&sliderOnly.has(f.key)) {
          row.classList.add('visual-number');control.classList.add('value-slider');
          const output=document.createElement('output');output.value=control.value+' %';label.append(output);
        }
        if(visual&&visualNumbers.has(f.key)&&f.type==='number'&&!sliderOnly.has(f.key)) {
          row.classList.add('visual-number');
          const slider=document.createElement('input');slider.type='range';slider.className='value-slider';
          slider.setAttribute('aria-label',f.label+' · deslizador');
          slider.min=f.min;slider.max=f.max;slider.step=f.step;slider.value=control.value;
          slider.oninput=()=>{control.value=slider.value;update();};
          control.addEventListener('input',()=>{if(control.value!=='')slider.value=control.value;});
          control.addEventListener('change',()=>{
            if(control.value!==''&&control.checkValidity()) slider.value=control.value;
          });
          row.append(slider);
        }
        if(visual&&f.type==='color') {
          const swatches=document.createElement('div');swatches.className='swatches';
          for(const color of ['#000000','#ffffff','#273548','#334e68','#50dec3','#e5b567']) {
            const b=document.createElement('button');b.type='button';b.style.background=color;
            b.title='Color '+color;b.setAttribute('aria-label','Color '+color);
            b.onclick=()=>{control.value=color;update();};swatches.append(b);
          }
          row.append(swatches);
        }
        if(visual&&f.key==='resolution') {
          const cards=document.createElement('div');cards.className='resolution-cards';
          for(const [key,title,detail] of [['720p','HD','1280 × 720'],['1024','1024','1024 × 576'],
            ['480p','SD','854 × 480'],['360p','Compacta','640 × 360']]) {
            const b=document.createElement('button');b.type='button';b.dataset.resolution=key;
            b.innerHTML='<strong>'+title+'</strong><small>'+detail+'</small>';
            b.setAttribute('aria-pressed',String(control.value===key));
            b.onclick=()=>{control.value=key;update();cards.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x.dataset.resolution===key)));};
            cards.append(b);
          }
          control.classList.add('resolution-select');row.classList.add('full');row.append(cards);
        }
        if(visual&&f.type==='checkbox') row.classList.add('switch-field');
        if(f.type==='file'&&draft[f.key]) {const n=document.createElement('small');n.textContent=draft[f.key];row.append(n);}
      }
      grid.append(row);
    }
    bindSpecial(grid);
  }
  function settingsPreviewMarkup(section,values) {
    if(section==='audio') return '<div class="settings-sample audio-sample"><strong>Mezcla de ejemplo</strong>'+
      '<div id="mixPreview"></div><div class="form-actions"><button type="button" data-sample="voice">▶ Escuchar voz</button>'+
      '<button type="button" data-sample="music">▶ Escuchar música</button><button type="button" data-sample="stop">■ Detener</button></div></div>';
    if(section==='voice') return '<div class="settings-sample audio-sample"><strong>Voz de ejemplo</strong>'+
      '<small>Muestra sintética en español</small>'+
      '<p id="voicePreviewText"></p><div class="form-actions"><button type="button" data-sample="voice">▶ Escuchar muestra</button>'+
      '<button type="button" data-sample="stop">■ Detener</button></div></div>';
    return '<div class="settings-sample"><div class="settings-frame" id="settingsFrame">'+
      '<span id="settingsCaption">La luz del amanecer</span></div>'+
      (section==='video'?'<div class="settings-timeline" id="settingsTimeline"><i></i><i></i><i></i></div>':'')+
      '<small id="settingsPreviewText"></small></div>';
  }
  function subtitleBackground(values) {
    const rgb=values.subBgColor==='Blanco'?'255,255,255':'0,0,0';
    return 'rgba('+rgb+','+Math.max(0,Math.min(1,Number(values.subOpacity)/100))+')';
  }
  function refreshSettingsPreview(values=draft,section=projectPage) {
    updateSampleAudio(values);
    const frame=$('settingsFrame'),caption=$('settingsCaption');
    if(frame&&caption) {
      frame.style.borderColor=section==='video'?values.endColor:'transparent';
      frame.style.backgroundColor=values.startColor||'#000000';
      frame.style.setProperty('--sample-start',values.startColor||'#000000');
      frame.style.setProperty('--sample-end',values.endColor||'#000000');
      if($('settingsTimeline')) $('settingsTimeline').style.setProperty('--tick',Math.max(3,Number(values.scale)/2)+'px');
      caption.hidden=section==='video'||!values.subEnabled;
      caption.style.color=values.subColor==='Negro'?'black':'white';
      caption.style.backgroundColor=subtitleBackground(values);
      caption.style.textShadow='none';
      caption.style.fontSize=Math.max(9,Number(values.subSize)*3)+'px';
      $('settingsPreviewText').textContent=section==='video'?values.resolution+' · Escala '+values.scale:
        'Subtítulos · '+values.subSize+' % · Fondo '+values.subOpacity+' %';
    }
    if($('mixPreview')) $('mixPreview').innerHTML=[['Voz',values.voiceVolume],['Música',values.musicEnabled?values.musicVolume:0],
      ['Vídeo',values.videoEnabled?values.videoVolume:0]].map(([label,v])=>
        '<div class="mix-row"><span>'+label+'</span><meter min="0" max="100" value="'+Number(v)+'"></meter><small>'+Number(v)+' %</small></div>').join('');
    if($('voicePreviewText')) $('voicePreviewText').textContent=values.language==='auto'?
      'Detección automática · '+values.english:'Voz '+values.voice+' · '+values.speed+'×';
  }
  function bindSettingsSample(values) {
    $('panelContent').querySelectorAll('[data-sample]').forEach(b=>b.onclick=()=>{
      if(b.dataset.sample==='stop') stopSample();
      else playSample(b.dataset.sample,values);
    });
  }
  function special(key) {
    if(key==='helpBody') {
      const t=window.editorHelp.find(x=>x.id===draft.topic);
      return t?'<div class="form-heading">'+esc(t.title)+'</div><p class="help-body">'+esc(t.body)+'</p>'+
        '<div class="form-actions">'+t.related.map(id=>'<button data-form-action="helpTopic" data-id="'+esc(id)+'">'+
          esc(window.editorHelp.find(x=>x.id===id)?.title||id)+'</button>').join('')+'</div>':'';
    }
    if(key==='captureRegion') {
      if(!draft.capturePreview && draft.captureArea!=='Región parcial') return '';
      return '<div class="capture-sample"><div id="captureRect"></div></div>'+
        '<p class="form-note">Ajusta los límites de la región de ejemplo en porcentaje.</p>'+
        [['regionX','Posición horizontal'],['regionY','Posición vertical'],['regionW','Ancho'],['regionH','Alto']]
          .map(([k,t])=>'<label class="form-field">'+t+'<input type="range" min="0" max="100" data-region="'+k+'" value="'+draft[k]+'"></label>').join('');
    }
    if(key==='terms') return '<div class="form-heading">Término original y texto para pronunciar</div>'+
      draft.terms.map((t,i)=>`<div class="cue-row"><input data-term="term" data-index="${i}" value="${esc(t.term)}" aria-label="Término original">
        <input data-term="reading" data-index="${i}" value="${esc(t.reading)}" aria-label="Texto para pronunciar">
        <button data-form-action="listen">Escuchar</button><button data-remove-term="${i}">Eliminar</button></div>`).join('')+
      '<button class="secondary-action" data-form-action="termAdd">Añadir término</button>';
    if(key==='cues') return '<div class="form-heading">Frases sobre el audio</div>'+
      `<div class="subtitle-sample"><span id="subtitleSampleText">${esc(draft.sampleText||draft.cues[0]?.text||'Ejemplo de subtítulo')}</span></div>`+
      '<p class="form-note">Arrastra los dos extremos sobre la onda para ajustar cada frase. También puedes usar las flechas del teclado.</p>'+
      draft.cues.map((c,i)=>{
        const duration=cueDuration(), start=Math.round(c.start*30), end=Math.round(c.end*30), max=Math.round(duration*30);
        const info=api().subtitleInfo(draft.subTitle), peaks=info?.peaks||[];
        let path='';
        for(let x=0;x<160;x++) {
          const p=peaks[Math.floor(((info?.offset||0)+x/160*duration)*25)]||0, h=Math.max(1,p*30);
          path+=`M${x*2} ${20-h/2}v${h}`;
        }
        return `<div class="cue-card" data-cue-card="${i}"><div class="cue-heading"><strong>Frase ${i+1}</strong>
          <span data-cue-time>${cueTime(start)} → ${cueTime(end)}</span></div>
          <div class="cue-range" style="--from:${start/max*100}%;--to:${end/max*100}%">
            <svg viewBox="0 0 320 40" preserveAspectRatio="none" aria-hidden="true"><path d="${path}" fill="none" stroke="currentColor" stroke-width="1"/></svg>
            <div class="cue-selection"></div>
            <input type="range" min="0" max="${max}" step="1" value="${start}" data-cue="start" data-index="${i}" aria-label="Inicio de frase ${i+1}" aria-valuetext="${cueTime(start)}">
            <input type="range" min="0" max="${max}" step="1" value="${end}" data-cue="end" data-index="${i}" aria-label="Fin de frase ${i+1}" aria-valuetext="${cueTime(end)}">
          </div>
          <input data-cue="text" data-index="${i}" value="${esc(c.text)}" aria-label="Texto de frase ${i+1}">
          <div class="form-actions"><button data-form-action="cueShow" data-index="${i}">Mostrar</button>
          <button data-remove-cue="${i}">Eliminar</button></div></div>`;
      }).join('');
    if(key==='musicLinks') {
      const tracks=[['Corporate Background Music · 642495','corporate-background-music-642495'],
        ['Instrumental Background Music · 597024','instrumental-background-background-music-597024'],
        ['Corporate Background Music · 642002','corporate-background-music-642002'],
        ['Funk Background Music · 634959','funk-background-music-634959'],
        ['Elevator Music · 599228','elevator-music-elevator-elevator-music-599228'],
        ['Acoustic Group Background Music · 320427','acoustic-group-background-music-320427'],
        ['Corporate Background Music · 650340','corporate-background-music-650340']];
      return '<div class="form-heading">Catálogo de Pixabay</div>'+tracks.map(([t,url])=>
        `<a class="catalog-link" href="https://pixabay.com/music/${url}/" target="_blank" rel="noopener noreferrer">${esc(t)} ↗</a>`).join('')+
        '<a class="catalog-link" href="https://pixabay.com/music/search/copyleft%20music%20background%20corporate/" target="_blank" rel="noopener noreferrer">Abrir búsqueda en Pixabay ↗</a>';
    }
    if(key==='profiles') return profiles.filter(p=>p.mode===profilesPage).map(p=>
      `<div class="profile-row"><strong>${esc(p.title)}</strong>
      <button data-form-action="profileChoose" data-id="${p.id}">Elegir</button>
      <button data-form-action="profileCopy" data-id="${p.id}">Copiar</button>
      <button data-form-action="profileEdit" data-id="${p.id}">Editar</button>
      <button data-form-action="profileExport" data-id="${p.id}">Exportar</button>
      ${profileDefaults.some(x=>x.id===p.id)?`<button data-form-action="profileRestore" data-id="${p.id}">Restaurar</button>`:''}</div>`).join('');
    if(key==='coverage') return '<div class="form-heading">Pantalla principal</div><p>Nuevo reúne las opciones de creación y Abrir abre el diálogo de proyectos. Los iconos de la cabecera permiten guardar, editar el título y configurar voz, pronunciación, fundidos, subtítulos, música y volúmenes. La cabecera ofrece tema, configuración, idioma, ayuda e información.</p>'+
      '<div class="form-heading">Montaje</div><p>La barra reúne captura, añadir bloque, reintentar, disolución, dividir, vincular, marcas y zoom. Cada pista tiene sus propios controles. Selecciona un clip para editar sus propiedades o abrir sus detalles.</p>'+
      '<div class="form-heading">Configuración</div><p>Configuración de aplicación incluye General, Herramientas y carpetas, Proyectos nuevos, Preparación y Prompts. Los cambios se aplican al guardar la configuración.</p>';
    return '';
  }
  function cueDuration() {return Math.max(1/30,api().subtitleInfo(draft.subTitle)?.duration||0);}
  function localCues(cues,info) {
    if(!info) return [];
    const offset=info.offset||0, end=offset+info.duration;
    return cues.filter(c=>c.end>offset&&c.start<end).map(c=>({
      start:Math.max(0,c.start-offset),end:Math.min(info.duration,c.end-offset),text:c.text
    }));
  }
  function saveCueDraft(title) {
    const offset=api().subtitleInfo(title)?.offset||0;
    draft.cueDrafts??={};draft.cueDrafts[title]=draft.cues.map(c=>({...c,start:c.start+offset,end:c.end+offset}));
  }
  function loadCueDraft(title) {
    const info=api().subtitleInfo(title);
    draft.cues=localCues(draft.cueDrafts?.[title]||api().subtitleCues(title),info);
  }
  function cueTime(frame) {
    return Math.floor(frame/30)+'.'+String(Math.floor(frame%30*100/30)).padStart(2,'0')+' s';
  }
  function updateCueRange(el) {
    const i=+el.dataset.index, c=draft.cues[i], edge=el.dataset.cue, max=Math.round(cueDuration()*30);
    const prev=i?Math.round(draft.cues[i-1].end*30):0;
    const next=i+1<draft.cues.length?Math.round(draft.cues[i+1].start*30):max;
    const value=edge==='start'?Math.max(prev,Math.min(Number(el.value),Math.round(c.end*30)-1)):
      Math.min(next,Math.max(Number(el.value),Math.round(c.start*30)+1));
    el.value=value;c[edge]=value/30;
    const card=el.closest('.cue-card'), start=Math.round(c.start*30), end=Math.round(c.end*30);
    card.querySelector('.cue-range').style.setProperty('--from',start/max*100+'%');
    card.querySelector('.cue-range').style.setProperty('--to',end/max*100+'%');
    card.querySelector('[data-cue-time]').textContent=cueTime(start)+' → '+cueTime(end);
    el.setAttribute('aria-valuetext',cueTime(value));
  }
  function bindSpecial(root) {
    root.querySelectorAll('[data-region]').forEach(el=>el.oninput=()=>{draft[el.dataset.region]=Number(el.value);updateRegion();});
    updateRegion();updateSubtitleSample();
    root.querySelectorAll('[data-term]').forEach(el=>el.oninput=()=>{draft.terms[+el.dataset.index][el.dataset.term]=el.value;});
    root.querySelectorAll('[data-cue]').forEach(el=>el.oninput=()=>{
      if(el.type==='range') updateCueRange(el);
      else draft.cues[+el.dataset.index].text=el.value;
    });
    root.querySelectorAll('[data-remove-term]').forEach(el=>el.onclick=()=>{draft.terms.splice(+el.dataset.removeTerm,1);render();});
    root.querySelectorAll('[data-remove-cue]').forEach(el=>el.onclick=()=>{draft.cues.splice(+el.dataset.removeCue,1);render();});
    root.querySelectorAll('[data-form-action]').forEach(el=>el.onclick=()=>formAction(el.dataset.formAction,el.dataset.id,el.dataset.index));
  }
  function updateSubtitleSample() {
    const el=$('subtitleSampleText');if(!el) return;
    el.style.color=draft.subColor==='Negro'?'black':'white';
    el.style.backgroundColor=subtitleBackground(draft);el.style.textShadow='none';
    el.style.fontSize=Math.max(10,Number(draft.subSize)*4)+'px';
  }
  function updateRegion() {
    const r=$('captureRect');if(!r) return;
    const x=Math.min(draft.regionX,99),y=Math.min(draft.regionY,99);
    Object.assign(r.style,{left:x+'%',top:y+'%',width:Math.min(draft.regionW,100-x)+'%',height:Math.min(draft.regionH,100-y)+'%'});
  }
  function render() {
    stopSample();
    const titles={settings:'Preferencias de aplicación',images:'Crear desde imágenes y guion',session:'Preparar vídeo con tu IA',
      profiles:'Perfiles de prompts',profileEdit:'Editar perfil',settingsPreview:'Vista previa de proyectos nuevos'};
    $('panelTitle').textContent=titles[current]||definitions[current]?.[0]||current;
    $('panelNav').innerHTML='';$('panelContent').innerHTML='';$('panelMessage').textContent='Editor local';
    $('savePanel').hidden=['help','about','coverage','profiles','settingsPreview'].includes(current);
    $('savePanel').textContent=current==='export'?'Exportar vídeo':current==='capture'?'Insertar captura':
      current==='open'?'Abrir':current==='save'?'Guardar proyecto':current==='prompts'?'Guardar instrucciones':'Guardar';
    $('cancelPanel').textContent=stack.length?'Volver':'Cancelar';
    if(current==='settings') {
      nav(settingsSections,settingsPage,id=>{settingsPage=id;render();});
      if(settingsPage==='projects') {
        subnav(projectSections,projectPage,id=>{projectPage=id;render();});
        const tools=document.createElement('div');tools.className='settings-tools';
        tools.innerHTML='<button data-settings-action="preview">Vista previa</button>'+
          '<button data-settings-action="reset">Restaurar sección</button>';
        $('panelContent').append(tools);
        tools.querySelector('[data-settings-action=preview]').onclick=()=>open('settingsPreview');
        tools.querySelector('[data-settings-action=reset]').onclick=()=>{
          for(const key of sectionKeys[projectPage]) draft[key]=clone(defaults[key]??null);
          render();$('panelMessage').textContent='Sección restaurada en el borrador';
        };
        const preview=document.createElement('div');preview.innerHTML=settingsPreviewMarkup(projectPage,draft);
        $('panelContent').append(preview);bindSettingsSample(draft);
        renderFields(projectPage==='voice'?voiceFields(''):groups[projectPage]);
        refreshSettingsPreview();
      } else renderFields(groups[settingsPage]);
    } else if(current==='settingsPreview') {
      const values=stack.at(-1)?.draft||draft;
      subnav(projectSections,projectPage,id=>{projectPage=id;render();});
      const preview=document.createElement('div');preview.innerHTML=settingsPreviewMarkup(projectPage,values);
      $('panelContent').append(preview);
      const summary=document.createElement('div');summary.className='preview-summary';
      summary.innerHTML=sectionKeys[projectPage].filter(k=>values[k]!==undefined).map(k=>
        '<div><span>'+esc(({resolution:'Resolución',scale:'Escala',startColor:'Color de inicio',endColor:'Color de final',
          voiceVolume:'Voz',musicVolume:'Música',videoVolume:'Audio de vídeo',musicEnabled:'Música activa',videoEnabled:'Audio de vídeo activo',
          subEnabled:'Subtítulos activos',subSize:'Tamaño',subColor:'Color de texto',subBgColor:'Color de fondo',subOpacity:'Opacidad',language:'Idioma',
          english:'Variante de inglés',voice:'Voz',speed:'Velocidad',esVoice:'Voz en español',esSpeed:'Velocidad en español',
          usVoice:'Voz en inglés de EE. UU.',usSpeed:'Velocidad en EE. UU.',gbVoice:'Voz en inglés del Reino Unido',gbSpeed:'Velocidad del Reino Unido'})[k]||k)+
          '</span><strong>'+esc(typeof values[k]==='boolean'?(values[k]?'Activo':'Inactivo'):values[k])+'</strong></div>').join('');
      $('panelContent').append(summary);bindSettingsSample(values);refreshSettingsPreview(values,projectPage);
    } else if(current==='images') {
      renderFields([S('profile','Perfil de imágenes y guion',()=>profileOptions('images')),
        actions(['profileEdit','Editar perfil'],['profileNew','Nuevo perfil'],['profileRestore','Restaurar perfil original']),
        file('profileFile','Importar perfil de imágenes','.json'),heading('Instrucciones generales de Video Studio'),
        T('generalPreview','Instrucciones generales'),T('specificPreview','Instrucciones específicas del perfil'),
        T('promptPreview','Prompt completo'),actions(['copyPrompt','Copiar prompt'],['copyJson','Copiar JSON']),
        file('fileName','Seleccionar paquete ZIP','.zip')]);
    } else if(current==='session') {
      nav([['1','1 · Original'],['2','2 · Perfil'],['3','3 · Preparación'],['4','4 · Respuesta']],wizardPage,id=>{wizardPage=id;render();});
      if(wizardPage==='1') renderFields([B('skip','El vídeo ya está comprimido · omitir compresión'),
        file('originalFile','Subir vídeo original','video/*,.mkv')]);
      if(wizardPage==='2') renderFields([S('sessionProfile','Tipo de prompt',()=>profileOptions('session')),
        actions(['profileEdit','Editar perfil'],['profileCopy','Copiar perfil'],['profileNew','Nuevo perfil'],['confirmProfile','Confirmar perfil'])]);
      if(wizardPage==='3') renderFields([S('policy','Prioridad de las imágenes',[['original','Priorizar original'],['generated','Generar visuales']]),
        file('transcript','Añadir transcripción opcional','.vtt,.doc,.docx'),file('reference','Añadir imagen de referencia','.png,.jpg,.jpeg,.webp',true),
        file('logo','Añadir logo opcional','.png,.jpg,.jpeg,.webp'),T('promptPreview','Prompt completo'),
        actions(['copyPrompt','Copiar prompt'],['downloadBundle','Descargar paquete para la IA'],['downloadProxy','Descargar vídeo de análisis'],
          ['downloadFull','Descargar ZIP con vídeo'],['downloadText','Descargar ZIP sin vídeo'],['manual','Continuar con archivos separados']),
        actions(['clearTranscript','Quitar transcripción'],['clearReference','Quitar referencias'],['clearLogo','Quitar logo'])]);
      if(wizardPage==='4') renderFields([file('fileName','Seleccionar ZIP de sesión','.zip')]);
    } else if(current==='profiles') {
      subnav([['images','Imágenes y guion'],['session','Grabaciones']],profilesPage,id=>{profilesPage=id;render();});
      renderFields([{special:'profiles'},actions(['profileNew','Nuevo perfil']),file('profileFile','Importar perfil JSON','.json')]);
    } else if(current==='profileEdit') {
      renderFields([F('profileTitle','Nombre del perfil'),S('profileMode','Modo',['session','images']),T('instructions','Instrucciones para la IA')]);
    } else {
      if(current==='settings') return;
      renderFields(current==='voice'?voiceFields(''):definitions[current]?.[1]||[]);
    }
    if(['images','session'].includes(current)) {
      const profile=profiles.find(p=>p.id===(current==='session'?draft.sessionProfile:draft.profile));
      if(!draft.generalPreview) draft.generalPreview=promptTexts.general+'\n'+promptTexts.visual_guidance;
      if(!draft.specificPreview) draft.specificPreview=profile?.instructions||'';
      if(!draft.promptPreview) draft.promptPreview=draft.generalPreview+'\n'+draft.specificPreview;
      $('panelContent').querySelectorAll('[data-field=generalPreview],[data-field=specificPreview],[data-field=promptPreview]').forEach(el=>{
        el.value=draft[el.dataset.field];el.readOnly=true;
      });
    }
  }
  function download(name,data) {
    const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
    a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  }
  async function importProfile(file) {
    try {
      const p=JSON.parse(await file.text());
      if(typeof p.title!=='string'||!p.title.trim()||typeof p.instructions!=='string'||!['images','session'].includes(p.mode))
        throw new Error('El perfil necesita nombre, modo e instrucciones');
      p.id='perfil-'+Date.now();profiles.push(p);window.realTransport.request('/api/panels',{type:'profiles',profiles});
      render();$('panelMessage').textContent='Perfil importado';
    } catch(e) {$('panelMessage').textContent='No se pudo importar el perfil · '+e.message;}
  }
  function selectedProfile() {
    if(current==='session') return draft.sessionProfile;
    if(current==='settings') return profilesPage==='images'?draft.imageProfile:draft.sessionProfile;
    return draft.profile;
  }
  function formAction(id,item,index) {
    if(id==='termAdd') {draft.terms.push({term:'',reading:''});render();}
    else if(id==='cueAdd') {
      const end=draft.cues.at(-1)?.end||0, max=cueDuration();
      if(end+1/30>max) {
        const last=draft.cues.at(-1);
        if(!last||Math.round((last.end-last.start)*30)<2) {$('panelMessage').textContent='No queda espacio en esta narración.';return;}
        const middle=Math.round((last.start+last.end)*15)/30;
        const oldEnd=last.end;last.end=middle;draft.cues.push({start:middle,end:oldEnd,text:''});
      } else draft.cues.push({start:end,end:Math.min(max,end+1),text:''});
      render();
    }
    else if(id==='cueEstimate') {draft.cues=[{start:0,end:cueDuration(),text:draft.subTitle}];render();}
    else if(id==='cueShow') {draft.sampleText=draft.cues[+index].text;render();$('panelMessage').textContent='Frase mostrada en la muestra';}
    else if(id==='profileEdit'||id==='profileNew'||id==='profileCopy') {
      const profileMode=current==='images'?'images':current==='session'?'session':profilesPage;
      mode=id==='profileNew'?'':item||selectedProfile();open('profileEdit');
      if(id==='profileNew') draft.profileMode=profileMode;
      if(id==='profileCopy') {draft.profileTitle+=' · Copia';mode='';}
      render();
    } else if(id==='profileRestore') {
      const key=item||selectedProfile(),p=profileDefaults.find(x=>x.id===key);
      if(p) profiles=profiles.map(x=>x.id===key?clone(p):x);
      draft.specificPreview='';draft.promptPreview='';render();$('panelMessage').textContent='Perfil restaurado';
    } else if(id==='profileChoose') {
      const parent=stack.at(-1),p=profiles.find(x=>x.id===item);
      if(parent&&p) {
        const key=parent.current==='settings'?(p.mode==='images'?'imageProfile':'sessionProfile'):
          parent.current==='session'?'sessionProfile':'profile';
        parent.draft[key]=item;parent.draft.specificPreview='';parent.draft.promptPreview='';
      }
      close();
    }
    else if(id==='profileExport') {const p=profiles.find(x=>x.id===item);if(p)download(p.id+'.json',p);}
    else if(id==='promptRestore') {
      draft.promptText=defaultPrompts[draft.promptKey];draft.promptDrafts??={};
      draft.promptDrafts[draft.promptKey]=draft.promptText;render();
    }
    else if(id==='helpTopic') {draft.topic=item;render();}
    else if(['coverage','help','profiles','videoClip','prompts'].includes(id)) open(id);
    else if(id==='copyPrompt'||id==='copyJson') {
      (async()=>{
        const body={kind:id==='copyJson'?'json':current==='session'?'session':'images',
          profile:current==='session'?draft.sessionProfile:draft.profile,policy:draft.policy};
        if(body.kind==='session') body.id=await window.realTransport.prepare();
        const result=window.realTransport.request('/api/prompt',body);
        await navigator.clipboard.writeText(result.text);$('panelMessage').textContent='Copiado';
      })().catch(e=>{$('panelMessage').textContent=e.message;});
    } else if(id==='validate') $('panelMessage').textContent='Entradas de ejemplo válidas';
    else if(id==='inheritVoice') {draft.language='auto';draft.voice='ef_dora';draft.speed=.9;render();$('panelMessage').textContent='Voz del proyecto';}
    else if(id==='deleteClip') {
      api().confirm('Eliminar bloque','Se eliminará el bloque seleccionado.','Eliminar').then(ok=>{
        if(ok) {api().command('deleteConfirmed');close(false);}
      });
    }
    else if(id==='legacyOpen') {
      const proceed=()=>{api().apply('open',draft);close();};
      if(api().dirty()) api().confirm('Hay cambios sin guardar','Guarda el proyecto actual si quieres conservarlo antes de abrir otro.','Continuar sin guardar').then(ok=>{if(ok) proceed();});
      else proceed();
    }
    else if(id.startsWith('clear')) {draft[id.slice(5).toLowerCase()]='';render();}
    else if(id==='manual'||id==='confirmProfile') {wizardPage=id==='manual'?'4':'3';render();}
    else if(id.startsWith('download')) {
      const variant=({downloadBundle:'bundle',downloadProxy:'proxy',downloadFull:'full',downloadText:'text'})[id];
      $('panelMessage').textContent='Preparando descarga…';
      window.realTransport.packageDownload(variant,draft).then(()=>{$('panelMessage').textContent='Descarga preparada';})
        .catch(e=>{$('panelMessage').textContent=e.message;});
    }
    else if(id==='capturePreview') {draft.capturePreview=true;render();$('panelMessage').textContent='Región de ejemplo preparada';}
    else if(id==='listen') $('panelMessage').textContent='Escucha simulada';
    else if(id==='generateVoice') {api().generateSelected(draft);$('panelMessage').textContent='Generación solicitada';}
  }
  function save(confirmed=false) {
    if(current==='open'&&confirmed!==true&&api().dirty()) {
      api().confirm('Hay cambios sin guardar','Guarda el proyecto actual si quieres conservarlo antes de abrir otro.','Continuar sin guardar')
        .then(ok=>{if(ok) save(true);});
      return;
    }
    if(current==='settings') {
      for(const [key,[min,max,step,section]] of Object.entries(numericLimits)) {
        if(section==='voice' && (draft.language==='auto'?key==='speed':key!=='speed')) continue;
        const value=draft[key];
        if(value===''||value===null||value===undefined||!Number.isFinite(Number(value))||
          Number(value)<min||Number(value)>max||Math.abs((Number(value)-min)/step-Math.round((Number(value)-min)/step))>1e-6) {
          settingsPage='projects';projectPage=section;
          render();$('panelMessage').textContent='Completa un valor válido entre '+min+' y '+max+'.';
          const field=dialog.querySelector('[data-field="'+key+'"]');field?.focus();field?.reportValidity();return;
        }
      }
    }
    if([...dialog.querySelectorAll('input,select,textarea')].some(el=>!el.checkValidity())) {
      dialog.querySelector(':invalid')?.reportValidity();return;
    }
    if(current==='profileEdit') {
      if(!draft.profileTitle.trim()) {$('panelMessage').textContent='Escribe un nombre';return;}
      const id=mode||'perfil-'+Date.now(),p={id,title:draft.profileTitle,mode:draft.profileMode,instructions:draft.instructions};
      const updated=profiles.filter(x=>x.id!==id).concat(p);
      try {window.realTransport.request('/api/panels',{type:'profiles',profiles:updated});profiles=updated;close();}
      catch(e) {$('panelMessage').textContent=e.message;} return;
    }
    if(current==='prompts') {
      const values={...draft.promptDrafts,[draft.promptKey]:draft.promptText};
      try {window.realTransport.request('/api/panels',{type:'prompts',values});Object.assign(promptTexts,values);close();}
      catch(e) {$('panelMessage').textContent=e.message;} return;
    }
    if(current==='settings') {
      const inactive=draft.language==='auto'?['speed']:['esSpeed','usSpeed','gbSpeed'];
      for(const key of inactive) {
        const [min,max,step]=numericLimits[key],v=draft[key];
        if(v===''||!Number.isFinite(Number(v))||Number(v)<min||Number(v)>max||
          Math.abs((Number(v)-min)/step-Math.round((Number(v)-min)/step))>1e-6) {
          draft[key]=original[key]!==''&&Number(original[key])>=min&&Number(original[key])<=max?original[key]:defaults[key];
        }
      }
      if(draft.theme!==(document.documentElement.dataset.theme==='light'?'Claro':'Oscuro')) $('theme').click();
    }
    if(current==='subtitles') saveCueDraft(draft.subTitle);
    api().apply(current,draft);close();
  }
  document.addEventListener('click',e=>{
    const p=e.target.closest('[data-panel]'),c=e.target.closest('[data-command]');
    if(p) {e.preventDefault();document.querySelectorAll('details.menu[open]').forEach(d=>d.open=false);open(p.dataset.panel);}
    else if(c) {e.preventDefault();document.querySelectorAll('details.menu[open]').forEach(d=>d.open=false);api().command(c.dataset.command,c.dataset);}
    else if(!e.target.closest('details.menu')) document.querySelectorAll('details.menu[open]').forEach(d=>d.open=false);
  });
  $('closePanel').onclick=()=>close(false);$('cancelPanel').onclick=()=>close();
  $('savePanel').onclick=save;dialog.addEventListener('cancel',e=>{e.preventDefault();close();});
  window.StudioPanels={open};
})();
