(() => {
  if (window.videoStudioLive) return;
  let host = null, plan = null, frame = 0, playing = false, anchor = 0, raf = 0;
  let generation = 0, transportEpoch = 0, lastReport = -1, waiting = false;
  const media = new Map();
  const lookAhead = 3, idleLimit = 12;
  const emit = (name, data) => emitEvent(name, data);
  const requestAudio = data => emit('vs_live_prepare', data);
  const audioEngine = window.videoStudioNativeAudioFactory?.(requestAudio) ||
    window.videoStudioAudioFactory?.(requestAudio);
  let masterVolume = 1, previousVolume = 1, lastMeter = -Infinity;
  try {
    const stored = window.sessionStorage?.getItem('vs-preview-volume');
    if (stored !== null && stored !== undefined && Number.isFinite(Number(stored)))
      masterVolume = Math.max(0, Math.min(1, Number(stored)));
  } catch (_) {}
  if (masterVolume > 0) previousVolume = masterVolume;
  audioEngine?.setVolume?.(masterVolume);
  function setVolume(value) {
    if (!Number.isFinite(value)) return;
    masterVolume = Math.max(0, Math.min(1, value));
    if (masterVolume > 0) previousVolume = masterVolume;
    audioEngine?.setVolume?.(masterVolume);
    try { window.sessionStorage?.setItem('vs-preview-volume', String(masterVolume)); } catch (_) {}
    if (!audioEngine) {
      for (const [id, entry] of media) {
        const item = plan?.audio.find(c => c.id === id);
        if (item) entry.el.volume = Math.max(0, Math.min(1, item.volume * masterVolume));
      }
    }
    volumeControls(true);
  }
  function volumeControls(force = false) {
    if (!host) return;
    const slider = host.querySelector('[data-live-volume]');
    const mute = host.querySelector('[data-live-mute]');
    const meter = host.querySelector('[data-live-meter]');
    const readout = host.querySelector('[data-live-volume-value]');
    if (slider) {
      const percent = Math.round(masterVolume * 100);
      if (+slider.value !== percent) slider.value = String(percent);
      slider.setAttribute('aria-valuetext', percent + ' %');
      slider.title = 'Volumen de vista previa · ' + percent + ' %';
      if (readout && readout.textContent !== percent + ' %') readout.textContent = percent + ' %';
    }
    if (mute) {
      const label = masterVolume ? 'Silenciar vista previa' : 'Restaurar sonido de vista previa';
      mute.setAttribute('aria-label', label); mute.title = label;
      mute.setAttribute('aria-pressed', String(!masterVolume));
      const icon = mute.querySelector('span');
      const name = !masterVolume ? 'volume_off' : masterVolume < .5 ? 'volume_down' : 'volume_up';
      if (icon && icon.textContent !== name) icon.textContent = name;
    }
    if (!meter) return;
    const now = performance.now();
    if (!force && playing && now - lastMeter < 100) return;
    lastMeter = now;
    const level = playing ? audioEngine?.level?.() ?? null : 0;
    const percent = Math.round((level ?? 0) * 100);
    meter.setAttribute('aria-valuenow', String(percent));
    meter.title = audioEngine?.native ? 'Medidor no disponible con la salida nativa de Safari' :
      level === null ? 'Medidor no disponible en este navegador' : 'Nivel de la mezcla · ' + percent + ' %';
    meter.classList.toggle('vs-meter-unavailable', !!audioEngine?.native || level === null);
    const bar = meter.querySelector('span');
    if (bar) bar.style.width = percent + '%';
  }
  const clock = () => audioEngine ? audioEngine.clock() : performance.now() / 1000;
  const reanchor = () => { anchor = (clock() ?? 0) - frame / plan.fps; };
  function afterStart(items, f) {
    let lo = 0, hi = items.length;
    while (lo < hi) {
      const mid = (lo + hi) >>> 1;
      if (items[mid].start <= f) lo = mid + 1;
      else hi = mid;
    }
    return lo;
  }
  const position = () => ({token: plan.token, revision: plan.revision, frame});
  function report() {
    if (plan) emit('vs_live_frame', position());
  }
  function cursor() {
    document.querySelectorAll('.vs-canvas').forEach(canvas => {
      const marker = canvas.querySelector('.vs-playhead');
      if (marker) marker.style.left = (+canvas.dataset.headerWidth + frame * +canvas.dataset.scale / 30) + 'px';
    });
    host?.querySelectorAll('[data-live-action]').forEach(button => {
      const action = button.dataset.liveAction;
      button.disabled = !plan?.end || (action === 'start' && frame <= 0) ||
        (action === 'pause' && !playing) ||
        (action === 'end' && frame >= plan.end);
      if (action === 'play') {
        const label = playing ? (button.dataset.stopLabel || 'Detener el montaje') :
          (button.dataset.playLabel || 'Reproducir el montaje');
        button.setAttribute('aria-label', label); button.title = label;
        const icon = button.querySelector?.('span');
        const name = playing ? (button.dataset.stopIcon || 'stop') : 'play_arrow';
        if (icon && icon.textContent !== name) icon.textContent = name;
      }
    });
    volumeControls();
  }
  function pause(send = true) {
    transportEpoch++;
    playing = false;
    waiting = false;
    cancelAnimationFrame(raf);
    audioEngine?.stop();
    for (const entry of media.values()) entry.el.pause?.();
    cursor();
    if (send) report();
  }
  function clear() {
    pause(false);
    audioEngine?.reset(true);
    generation++;
    for (const entry of media.values()) {
      entry.el.pause?.();
      entry.el.removeAttribute('src');
      entry.el.load?.();
      entry.el.remove();
    }
    media.clear();
  }
  function discard(id, entry) {
    entry.el.pause?.();
    entry.el.removeAttribute('src');
    entry.el.load?.();
    entry.el.remove();
    media.delete(id);
  }
  function recover(item, entry) {
    if (item.kind !== 'image' && !entry.preparing && !entry.retried) {
      entry.preparing = true;
      entry.ready = false;
      emit('vs_live_prepare', {token: plan.token, revision: plan.revision, id: item.id});
    } else entry.failed = true;
  }
  function mount() {
    const next = document.querySelector('[data-live-plan]');
    if (next === host) return;
    if (!next) { clear(); host = null; plan = null; return; }
    const data = JSON.parse(next.dataset.livePlan);
    const same = plan && plan.token === data.token;
    const oldFrame = frame;
    if (!same) clear();
    else {
      if (data.revision !== plan.revision) audioEngine?.reset();
      const items = new Map([...data.visual, ...data.audio].map(item => [item.id, item]));
      for (const [id, entry] of media) {
        const item = items.get(id);
        if (!item || item.url !== entry.url || item.kind !== entry.kind ||
            (entry.preparing && data.revision !== plan.revision)) discard(id, entry);
      }
    }
    host = next;
    plan = data;
    plan.visual.sort((a, b) => a.start - b.start);
    plan.audio.sort((a, b) => a.start - b.start);
    frame = Math.min(plan.end, Math.max(0, same ? oldFrame : data.frame));
    if (same) {
      const stage = host.querySelector('[data-live-stage]');
      for (const entry of media.values()) {
        if (entry.kind === 'image' || entry.kind === 'video') stage.appendChild(entry.el);
      }
      if (playing) {
        audioEngine?.stop();
        reanchor();
        waiting = true;
      }
    }
    lastReport = -1;
    cursor();
    draw();
    if (same) report();
  }
  function entryFor(item) {
    if (media.has(item.id)) return media.get(item.id);
    if (!item.url) return null;
    const el = document.createElement(item.kind === 'image' ? 'img' :
      item.kind === 'video' ? 'video' : 'audio');
    const entry = {el, url: item.url, kind: item.kind, used: performance.now(),
      ready: false, failed: false, preparing: false, base: 0};
    media.set(item.id, entry);
    const current = generation;
    if (el.tagName !== 'IMG') {
      el.preload = 'auto';
      if (item.kind === 'video') {
        el.muted = true;
        el.defaultMuted = true;
        el.playsInline = true;
        el.setAttribute('muted', '');
        el.setAttribute('playsinline', '');
      }
    }
    const ready = () => {
      if (current === generation && media.get(item.id) === entry) {
        entry.ready = true;
        if (item.kind === 'video' && !entry.seekPrepared) {
          entry.seekPrepared = true;
          // Preparar el recorte antes de que el vídeo llegue al cursor.
          const target = Math.max(0, item.offset / plan.fps - entry.base);
          if (target > 0) {
            try { el.currentTime = target; } catch (_) {}
          }
        }
        if (item.kind === 'video' && (el.videoWidth > 1920 || el.videoHeight > 1080) &&
            !entry.preparing && !entry.retried) {
          entry.preparing = true;
          entry.optimizing = true;
          emit('vs_live_prepare', {token: plan.token, revision: plan.revision, id: item.id});
        }
        if (!playing) draw();
      }
    };
    el.addEventListener(item.kind === 'image' ? 'load' : 'loadeddata', ready);
    el.addEventListener('seeked', () => { if (current === generation && !playing) draw(); });
    el.addEventListener('error', () => {
      if (current !== generation || media.get(item.id) !== entry) return;
      if (entry.pendingUrl) {
        entry.base = entry.pendingBase || 0;
        entry.seekPrepared = false;
        el.src = entry.pendingUrl;
        entry.pendingUrl = null;
        el.load?.();
      } else if (entry.optimizing) {
        entry.originalFailed = true;
        entry.ready = false;
      } else if (!entry.preparing) recover(item, entry);
      entry.ready = false;
      if (!playing) draw();
    });
    if (item.kind === 'image' || item.kind === 'video') {
      el.className = 'vs-live-visual';
      host.querySelector('[data-live-stage]').appendChild(el);
    }
    el.src = item.url;
    return entry;
  }
  function prepared(token, revision, id, url) {
    if (!plan || plan.token !== token || plan.revision !== revision) return;
    if (audioEngine?.prepared(id, url)) return;
    const entry = media.get(id);
    if (!entry || !entry.preparing) return;
    entry.preparing = false;
    entry.retried = true;
    entry.waitSince = undefined;
    const visualItem = plan.visual.find(item => item.id === id);
    const proxyBase = entry.kind === 'video' ? (visualItem?.offset || 0) / plan.fps : 0;
    if (entry.optimizing) {
      entry.optimizing = false;
      // Mantener el original hasta que el clip deje de estar visible.
      if (entry.originalFailed) {
        if (url) {
          entry.ready = false; entry.base = proxyBase; entry.seekPrepared = false;
          entry.el.src = url; entry.el.load?.();
        }
        else entry.failed = true;
      } else if (url) {
        entry.pendingUrl = url;
        entry.pendingBase = proxyBase;
        if (!playing) draw();
      }
      return;
    }
    if (!url) {
      entry.failed = true;
      if (!playing) draw();
      return;
    }
    entry.ready = false;
    entry.base = proxyBase;
    entry.seekPrepared = false;
    if (entry.kind === 'video_audio') {
      const item = plan.audio.find(item => item.id === id);
      entry.base = (item?.offset || 0) / plan.fps;
    }
    entry.el.src = url;
    entry.el.load?.();
  }
  function waitingFor(item, entry) {
    if (!playing) return;
    const now = performance.now();
    if (entry.waitSince === undefined) entry.waitSince = now;
    const elapsed = now - entry.waitSince;
    if (item.kind === 'video' && elapsed > 4000 && entry.pendingUrl) {
      const url = entry.pendingUrl;
      entry.base = entry.pendingBase || 0;
      entry.pendingUrl = null;
      entry.seekPrepared = false;
      entry.ready = false;
      entry.el.src = url;
      entry.el.load?.();
      entry.waitSince = now;
      return;
    }
    if (entry.preparing && elapsed > 60000) {
      entry.preparing = false; entry.failed = true;
    } else if (item.kind === 'video' && elapsed > 4000 && !entry.preparing) {
      if (entry.retried) entry.failed = true;
      else recover(item, entry);
    } else if (item.kind !== 'video' && elapsed > 20000) entry.failed = true;
  }
  function draw() {
    if (!host || !plan) return {ready:false, failed:false};
    const stage = host.querySelector('[data-live-stage]');
    const message = host.querySelector('[data-live-message]');
    const subtitle = host.querySelector('[data-live-subtitle]');
    const f = Math.min(frame, Math.max(0, plan.end - 1));
    if (playing) {
      // Preparar los próximos tramos mientras continúa el actual.
      for (const list of (audioEngine ? [plan.visual] : [plan.visual, plan.audio])) {
        for (let j = afterStart(list, f); j < list.length && list[j].start <= f + lookAhead * plan.fps; j++) {
          const item = list[j];
          const entry = entryFor(item);
          if (entry) entry.used = performance.now();
        }
      }
    }
    const candidate = afterStart(plan.visual, f) - 1;
    const i = candidate >= 0 && f < plan.visual[candidate].end ? candidate : -1;
    const visual = i < 0 ? [] : [plan.visual[i]];
    const alpha = i > 0 && visual[0].fade && f - visual[0].start < visual[0].fade
      ? (f - visual[0].start) / visual[0].fade : 1;
    if (alpha < 1) visual.unshift(plan.visual[i - 1]);
    const audio = playing && !audioEngine ? plan.audio.filter(c => c.start <= f && f < c.end) : [];
    const active = new Set([...visual, ...audio].map(c => c.id));
    let ready = true, failed = false, failureMessage = '';
    const fail = kind => {
      failed = true;
      ready = false;
      if (kind === 'video_audio') failureMessage = 'No se pudo preparar el audio del vídeo en esta posición.';
    };
    for (const [id, entry] of media) {
      if (entry.pendingUrl && (!active.has(id) || !playing)) {
        entry.ready = false;
        entry.base = entry.pendingBase || 0;
        entry.seekPrepared = false;
        entry.el.src = entry.pendingUrl;
        entry.pendingUrl = null;
        entry.el.load?.();
      }
      if (entry.el.classList.contains('vs-live-visual')) entry.el.style.display = 'none';
      if (!active.has(id)) entry.el.pause?.();
    }
    for (const item of [...visual, ...audio]) {
      const entry = entryFor(item);
      if (!entry || entry.failed) { fail(item.kind); continue; }
      entry.used = performance.now();
      const el = entry.el;
      if (!entry.ready || (entry.preparing && !entry.optimizing)) {
        waitingFor(item, entry);
        ready = false; continue;
      }
      if (item.kind === 'image' || item.kind === 'video') {
        el.style.display = 'block';
        el.style.zIndex = visual.indexOf(item) + 1;
        el.style.opacity = item === visual[visual.length - 1] ? alpha : 1;
      }
      if (item.kind === 'image') continue;
      let seconds = (item.offset + f - item.start) / plan.fps;
      if (alpha < 1 && item === visual[0])
        seconds = (item.offset + item.end - item.start - visual[1].fade + f - visual[1].start) / plan.fps;
      seconds = Math.max(0, seconds - (entry.base || 0));
      if (item.kind === 'music' && Number.isFinite(el.duration) && el.duration > 0) seconds %= el.duration;
      const beyond = Number.isFinite(el.duration) && seconds >= el.duration;
      if (beyond && item.kind !== 'video') { el.pause(); continue; }
      if (beyond) seconds = Math.max(0, el.duration - 1 / plan.fps);
      if (item.kind !== 'video') el.volume = Math.max(0, Math.min(1, item.volume * masterVolume));
      const tolerance = playing ? (entry.seekOnly ? 1 / plan.fps : 0.12) : 0.015;
      if (Math.abs(el.currentTime - seconds) > tolerance && !el.seeking) {
        try { el.currentTime = seconds; } catch (_) { ready = false; }
      }
      if ((el.seeking || el.readyState < 2) && !(entry.seekOnly && playing)) {
        waitingFor(item, entry);
        ready = false; continue;
      }
      entry.waitSince = undefined;
      if (playing && !waiting && !beyond && !entry.seekOnly &&
          !(item.kind === 'video' && item === visual[visual.length - 1] && alpha === 0)) {
        if (el.paused && !entry.starting) {
          entry.starting = true;
          const gen = generation;
          const epoch = transportEpoch;
          el.play().then(() => {
            if (gen !== generation || epoch !== transportEpoch || !playing) el.pause();
          }).catch(error => {
            if (gen === generation && epoch === transportEpoch && media.get(item.id) === entry &&
                error.name !== 'AbortError') {
              if (error.name === 'NotAllowedError' && item.kind === 'video') {
                // Safari puede impedir play() en un vídeo silenciado durante una disolución.
                // Mantener el reloj y mostrar fotogramas mediante búsqueda como respaldo.
                entry.seekOnly = true;
              } else if (error.name === 'NotAllowedError') entry.failed = true;
              else recover(item, entry);
            }
          }).finally(() => { entry.starting = false; });
        }
      } else el.pause();
    }
    if (playing && audioEngine) {
      let sound = audioEngine.sync(plan, f, waiting || !ready, lookAhead);
      if (waiting && ready && sound.ready && !sound.failed)
        sound = audioEngine.sync(plan, f, false, lookAhead);
      ready = ready && sound.ready;
      failed = failed || sound.failed;
      if (sound.failedKind === 'video_audio') fail('video_audio');
      else if (sound.failedKind === 'native-policy')
        failureMessage = 'Safari bloqueó el audio. Detén y vuelve a iniciar la reproducción.';
      else if (sound.failed) failureMessage = 'No se pudo iniciar el audio de la vista previa. Reintenta o busca otra posición.';
    }
    const cue = plan.cues.find(c => c.start <= f && f < c.end);
    subtitle.textContent = cue?.text || '';
    subtitle.style.display = cue ? 'block' : 'none';
    subtitle.style.fontSize = plan.subtitle.size + 'cqh';
    subtitle.style.color = plan.subtitle.color;
    subtitle.style.backgroundColor = 'rgba(' + (plan.subtitle.color === 'white' ? '0,0,0,' : '255,255,255,') + plan.subtitle.opacity + ')';
    message.textContent = failed ? (failureMessage || 'Recurso no disponible en esta posición') :
      !ready ? 'Cargando medios de la vista previa…' : '';
    if (media.size > idleLimit + active.size) {
      const idle = [...media].filter(([id]) => !active.has(id))
        .sort((a, b) => b[1].used - a[1].used);
      for (const [id, entry] of idle.slice(idleLimit)) discard(id, entry);
    }
    return {ready, failed};
  }
  function tick() {
    if (!playing) return;
    const now = clock();
    if (now === null) waiting = true;
    if (!waiting) {
      const next = Math.min(plan.end, Math.floor((now - anchor) * plan.fps));
      frame = Math.max(0, next);
    }
    const result = draw();
    if (result.failed || frame >= plan.end) { pause(); return; }
    if (!result.ready || now === null) {
      if (!waiting) audioEngine?.stop();
      waiting = true;
      for (const entry of media.values()) entry.el.pause?.();
    } else if (waiting) {
      waiting = false;
      reanchor();
    }
    cursor();
    if (lastReport < 0 || Math.abs(frame - lastReport) >= plan.fps) {
      lastReport = frame; report();
    }
    raf = requestAnimationFrame(tick);
  }
  function seek(target, inspecting = false) {
    if (!plan) return;
    transportEpoch++;
    audioEngine?.stop();
    if (inspecting || target >= plan.end) pause(false);
    frame = Math.max(0, target);
    reanchor();
    waiting = playing;
    for (const entry of media.values()) entry.el.pause?.();
    cursor();
    draw();
    return position();
  }
  function toggle() {
    if (!plan || !plan.end) return;
    if (playing) { pause(); draw(); return; }
    if (frame >= plan.end) seek(0, true);
    audioEngine?.resume().then(result => {
      if (result === false && playing) {
        pause();
        host?.querySelector('[data-live-message]') && (host.querySelector('[data-live-message]').textContent =
          'El navegador no pudo iniciar el audio. Reintenta la reproducción.');
      }
    });
    playing = true;
    waiting = true;
    reanchor();
    lastReport = -1;
    cursor();
    raf = requestAnimationFrame(tick);
  }
  function transport(action) {
    if (!plan) return;
    if (action === 'start' || action === 'end') {
      seek(action === 'start' ? 0 : plan.end, true);
      report();
    } else if (action === 'play') toggle();
    else if (action === 'pause' && playing) { pause(); draw(); }
  }
  document.addEventListener('keydown', e => {
    if (e.code !== 'Space' || e.repeat || e.ctrlKey || e.metaKey || e.altKey ||
        e.target.closest('input,textarea,select,button,a,[contenteditable],.q-field,[role=button],[role=checkbox],[role=slider]')) return;
    if (plan && plan.end) { e.preventDefault(); toggle(); }
  });
  document.addEventListener('click', e => {
    const mute = e.target.closest('[data-live-mute]');
    if (mute && host?.contains(mute)) { setVolume(masterVolume ? 0 : previousVolume || 1); return; }
    const button = e.target.closest('[data-live-action]');
    if (button && !button.disabled) transport(button.dataset.liveAction);
  });
  document.addEventListener('input', e => {
    if (e.target.matches?.('[data-live-volume]') && host?.contains(e.target))
      setVolume(Number(e.target.value) / 100);
  });
  window.videoStudioLive = {seek, toggle, prepared};
  new MutationObserver(mount).observe(document.documentElement, {childList:true, subtree:true});
  mount();
})();
