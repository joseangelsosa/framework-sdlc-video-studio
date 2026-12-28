(() => {
  if (window.videoStudioLive) return;
  let host = null, plan = null, frame = 0, playing = false, anchor = 0, raf = 0;
  let generation = 0, transportEpoch = 0, lastReport = -1, waiting = false;
  const media = new Map();
  const emit = (name, data) => emitEvent(name, data);
  const position = () => ({token: plan.token, revision: plan.revision, frame});
  function report() {
    if (plan) emit('vs_live_frame', position());
  }
  function cursor() {
    document.querySelectorAll('.vs-canvas').forEach(canvas => {
      const marker = canvas.querySelector('.vs-playhead');
      if (marker) marker.style.left = (126 + frame * +canvas.dataset.scale / 30) + 'px';
    });
    host?.querySelectorAll('[data-live-action]').forEach(button => {
      const action = button.dataset.liveAction;
      button.disabled = !plan?.end || (action === 'start' && frame <= 0) ||
        (action === 'play' && playing) || (action === 'pause' && !playing) ||
        (action === 'end' && frame >= plan.end);
    });
  }
  function pause(send = true) {
    transportEpoch++;
    playing = false;
    waiting = false;
    cancelAnimationFrame(raf);
    for (const entry of media.values()) entry.el.pause?.();
    cursor();
    if (send) report();
  }
  function clear() {
    pause(false);
    generation++;
    for (const entry of media.values()) {
      entry.el.pause?.();
      entry.el.removeAttribute('src');
      entry.el.load?.();
      entry.el.remove();
    }
    media.clear();
  }
  function mount() {
    const next = document.querySelector('[data-live-plan]');
    if (next === host) return;
    if (!next) { clear(); host = null; plan = null; return; }
    const data = JSON.parse(next.dataset.livePlan);
    const same = plan && plan.token === data.token;
    const oldFrame = frame;
    clear();
    host = next;
    plan = data;
    frame = Math.max(0, same ? oldFrame : data.frame);
    lastReport = -1;
    cursor();
    draw();
    if (same) report();
  }
  function entryFor(item) {
    if (media.has(item.id)) return media.get(item.id);
    if (!item.url) return null;
    const cachedImage = item.kind === 'image' && !!item.preview_url;
    const el = document.createElement(item.kind === 'image' && !cachedImage ? 'img' :
      cachedImage ? 'video' :
      item.kind === 'video' ? 'video' : 'audio');
    const entry = {el, ready: false, failed: false, preparing: false};
    media.set(item.id, entry);
    const current = generation;
    if (el.tagName !== 'IMG') {
      el.preload = 'auto';
      if (item.kind === 'video' || cachedImage) { el.muted = true; el.playsInline = true; }
    }
    const ready = () => {
      if (current === generation) {
        entry.ready = true;
        if (!playing) draw();
      }
    };
    el.addEventListener(item.kind === 'image' && !cachedImage ? 'load' : 'loadeddata', ready);
    el.addEventListener('seeked', () => { if (current === generation && !playing) draw(); });
    el.addEventListener('error', () => {
      if (current !== generation) return;
      if (cachedImage) {
        const fallback = document.createElement('img');
        fallback.className = 'vs-live-visual';
        entry.ready = false;
        entry.el.remove();
        entry.el = fallback;
        fallback.addEventListener('load', ready);
        fallback.addEventListener('error', () => {
          if (current === generation) { entry.failed = true; if (!playing) draw(); }
        });
        host.querySelector('[data-live-stage]').appendChild(fallback);
        fallback.src = item.url;
        return;
      }
      if (item.kind !== 'image' && !entry.preparing && !entry.retried) {
        entry.preparing = true;
        emit('vs_live_prepare', {token: plan.token, revision: plan.revision, id: item.id});
      } else entry.failed = true;
      entry.ready = false;
      if (!playing) draw();
    });
    if (item.kind === 'image' || item.kind === 'video') {
      el.className = 'vs-live-visual';
      host.querySelector('[data-live-stage]').appendChild(el);
    }
    el.src = cachedImage ? item.preview_url : item.url;
    return entry;
  }
  function imagePrepared(token, key, url) {
    if (!plan || plan.token !== token) return;
    for (const item of plan.visual) {
      if (item.kind !== 'image' || item.preview_key !== key) continue;
      item.preview_url = url;
      const entry = media.get(item.id);
      if (entry) entry.replaceWhenInactive = true;
      // Conserva la imagen visible hasta salir del tramo.
      if (!(item.start <= frame && frame < item.end)) {
        if (entry) {
          entry.el.pause?.();
          entry.el.removeAttribute('src');
          entry.el.remove();
          media.delete(item.id);
        }
      }
    }
  }
  function prepared(token, revision, id, url) {
    if (!plan || plan.token !== token || plan.revision !== revision) return;
    const entry = media.get(id);
    if (!entry || !entry.preparing) return;
    entry.preparing = false;
    entry.retried = true;
    if (!url) {
      entry.failed = true;
      if (!playing) draw();
      return;
    }
    entry.el.src = url;
    entry.el.load?.();
  }
  function draw() {
    if (!host || !plan) return {ready:false, failed:false};
    const stage = host.querySelector('[data-live-stage]');
    const message = host.querySelector('[data-live-message]');
    const subtitle = host.querySelector('[data-live-subtitle]');
    const f = Math.min(frame, Math.max(0, plan.end - 1));
    if (playing) {
      // Preparar el siguiente tramo sin condicionar el reloj al resultado.
      for (const item of [...plan.visual, ...plan.audio]) {
        if (item.start > f && item.start <= f + plan.fps) entryFor(item);
      }
    }
    const i = plan.visual.findIndex(c => c.start <= f && f < c.end);
    const visual = i < 0 ? [] : [plan.visual[i]];
    const alpha = i > 0 && visual[0].fade && f - visual[0].start < visual[0].fade
      ? (f - visual[0].start) / visual[0].fade : 1;
    if (alpha < 1) visual.unshift(plan.visual[i - 1]);
    const audio = playing ? plan.audio.filter(c => c.start <= f && f < c.end) : [];
    const active = new Set([...visual, ...audio].map(c => c.id));
    let ready = true, failed = false;
    for (const [id, entry] of media) {
      if (entry.replaceWhenInactive && !active.has(id)) {
        entry.el.pause?.();
        entry.el.removeAttribute('src');
        entry.el.remove();
        media.delete(id);
        continue;
      }
      if (entry.el.classList.contains('vs-live-visual')) entry.el.style.display = 'none';
      if (!active.has(id)) entry.el.pause?.();
    }
    for (const item of [...visual, ...audio]) {
      const entry = entryFor(item);
      if (!entry || entry.failed) { failed = true; ready = false; continue; }
      const el = entry.el;
      if (!entry.ready || entry.preparing) { ready = false; continue; }
      if (item.kind === 'image' || item.kind === 'video') {
        el.style.display = 'block';
        el.style.zIndex = visual.indexOf(item) + 1;
        el.style.opacity = item === visual[visual.length - 1] ? alpha : 1;
      }
      if (item.kind === 'image') continue;
      let seconds = (item.offset + f - item.start) / plan.fps;
      if (alpha < 1 && item === visual[0])
        seconds = (item.offset + item.end - item.start - visual[1].fade + f - visual[1].start) / plan.fps;
      if (item.kind === 'music' && Number.isFinite(el.duration) && el.duration > 0) seconds %= el.duration;
      const beyond = Number.isFinite(el.duration) && seconds >= el.duration;
      if (beyond && item.kind !== 'video') { el.pause(); continue; }
      if (beyond) seconds = Math.max(0, el.duration - 1 / plan.fps);
      if (item.kind !== 'video') el.volume = Math.max(0, Math.min(1, item.volume));
      const tolerance = playing ? 0.12 : 0.015;
      if (Math.abs(el.currentTime - seconds) > tolerance && !el.seeking) {
        try { el.currentTime = seconds; } catch (_) { ready = false; }
      }
      if (el.seeking || el.readyState < 2) { ready = false; continue; }
      if (playing && !waiting && !beyond) {
        if (el.paused && !entry.starting) {
          entry.starting = true;
          const gen = generation;
          const epoch = transportEpoch;
          el.play().then(() => {
            if (gen !== generation || epoch !== transportEpoch || !playing) el.pause();
          }).catch(error => {
            if (gen === generation && epoch === transportEpoch && error.name !== 'AbortError') {
              entry.failed = true;
              message.textContent = 'El navegador no pudo reproducir el recurso. Busca otra posición.';
            }
          }).finally(() => { entry.starting = false; });
        }
      } else el.pause();
    }
    const cue = plan.cues.find(c => c.start <= f && f < c.end);
    subtitle.textContent = cue?.text || '';
    subtitle.style.display = cue ? 'block' : 'none';
    subtitle.style.fontSize = plan.subtitle.size + 'cqh';
    subtitle.style.color = plan.subtitle.color;
    subtitle.style.backgroundColor = 'rgba(' + (plan.subtitle.color === 'white' ? '0,0,0,' : '255,255,255,') + plan.subtitle.opacity + ')';
    message.textContent = failed ? 'Recurso no disponible en esta posición' : '';
    return {ready, failed};
  }
  function tick(now) {
    if (!playing) return;
    if (!waiting) {
      const next = Math.min(plan.end, Math.floor((now - anchor) * plan.fps / 1000));
      frame = Math.max(0, next);
    }
    const result = draw();
    if (result.failed || frame >= plan.end) { pause(); return; }
    if (!result.ready) {
      waiting = true;
      for (const entry of media.values()) entry.el.pause?.();
    } else if (waiting) {
      waiting = false;
      anchor = now - frame * 1000 / plan.fps;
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
    if (inspecting || target >= plan.end) pause(false);
    frame = Math.max(0, target);
    anchor = performance.now() - frame * 1000 / plan.fps;
    waiting = false;
    for (const entry of media.values()) entry.el.pause?.();
    cursor();
    draw();
    return position();
  }
  function toggle() {
    if (!plan || !plan.end) return;
    if (playing) { pause(); draw(); return; }
    if (frame >= plan.end) seek(0, true);
    playing = true;
    waiting = true;
    anchor = performance.now() - frame * 1000 / plan.fps;
    lastReport = -1;
    cursor();
    raf = requestAnimationFrame(tick);
  }
  function transport(action) {
    if (!plan) return;
    if (action === 'start' || action === 'end') {
      seek(action === 'start' ? 0 : plan.end, true);
      report();
    } else if (action === 'play' && !playing) toggle();
    else if (action === 'pause' && playing) { pause(); draw(); }
  }
  document.addEventListener('keydown', e => {
    if (e.code !== 'Space' || e.repeat || e.ctrlKey || e.metaKey || e.altKey ||
        e.target.closest('input,textarea,select,button,a,[contenteditable],.q-field,[role=button],[role=checkbox],[role=slider]')) return;
    if (plan && plan.end) { e.preventDefault(); toggle(); }
  });
  document.addEventListener('click', e => {
    const button = e.target.closest('[data-live-action]');
    if (button && !button.disabled) transport(button.dataset.liveAction);
  });
  window.videoStudioLive = {seek, toggle, prepared, imagePrepared};
  new MutationObserver(mount).observe(document.documentElement, {childList:true, subtree:true});
  mount();
})();
