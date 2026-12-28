/* Salida directa HTMLMediaElement para Safari, sin pasar por AudioContext.destination. */
(() => {
  const silent = 'data:audio/wav;base64,UklGRsQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YaAAAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICA';
  window.videoStudioNativeAudioFactory = request => {
    const ua = window.navigator?.userAgent || '';
    if (!/AppleWebKit/.test(ua) || !/Safari/.test(ua) ||
        /Chrome|Chromium|CriOS|Edg|OPR|Firefox|FxiOS/.test(ua)) return null;
    let slots = [], entries = new Map(), unlocked = false, unlocking = null, volume = 1, epoch = 0;
    let unlockRequired = false;
    function resume() {
      if (unlocked && !unlockRequired) return Promise.resolve(true);
      if (unlocking) return unlocking;
      if (unlockRequired) { reset(); unlocked = false; unlockRequired = false; }
      for (const slot of slots) slot.el.remove();
      slots = [];
      // play() debe invocarse directamente desde el gesto del botón en Safari.
      const attempts = [];
      for (let i = 0; i < 6; i++) {
        const el = document.createElement('audio');
        el.preload = 'auto'; el.src = silent;
        el.hidden = true;
        document.body.appendChild(el);
        const slot = {el, id:null};
        slots.push(slot);
        try {
          const attempt = new Promise(resolve => {
            const timer = setTimeout(() => { el.pause(); resolve(null); }, 5000);
            let play;
            try { play = el.play(); }
            catch (_) { clearTimeout(timer); resolve(null); return; }
            Promise.resolve(play).then(() => {
              clearTimeout(timer); el.pause(); resolve(slot);
            }, () => { clearTimeout(timer); el.pause(); resolve(null); });
          });
          attempts.push(attempt);
        } catch (_) { attempts.push(Promise.resolve(null)); }
      }
      unlocking = Promise.all(attempts).then(results => {
        for (const slot of slots) if (!results.includes(slot)) slot.el.remove();
        slots = results.filter(Boolean);
        unlocked = slots.length > 0;
        unlocking = null;
        return unlocked;
      });
      return unlocking;
    }
    function clock() { return unlocked ? performance.now() / 1000 : null; }
    function setVolume(value) {
      if (!Number.isFinite(value)) return;
      volume = Math.max(0, Math.min(1, value));
      for (const entry of entries.values()) entry.slot.el.volume = volume * entry.volume;
    }
    function stop() {
      epoch++;
      for (const entry of entries.values()) {
        entry.starting = false;
        entry.needsSeek = true;
        entry.started = false;
        entry.slot.el.pause();
      }
    }
    function release(id) {
      const entry = entries.get(id);
      if (!entry) return;
      const el = entry.slot.el;
      entry.needsSeek = true;
      entry.started = false;
      el.onerror = null; el.pause(); el.removeAttribute('src'); el.load();
      entry.slot.id = null;
      entries.delete(id);
    }
    function reset() {
      stop();
      for (const id of [...entries.keys()]) release(id);
    }
    function attach(entry, url) {
      const el = entry.slot.el;
      entry.needsSeek = true;
      entry.started = false;
      el.onerror = () => {
        if (entry.retried || entry.kind === 'video_audio') { entry.failed = true; return; }
        entry.retried = true; entry.preparing = true; entry.requested = Date.now();
        el.onerror = null;
        request({token:entry.token, revision:entry.revision, id:entry.slot.id});
      };
      el.volume = volume * entry.volume;
      el.src = url;
      el.load();
    }
    function prepared(id, url) {
      const entry = entries.get(id);
      if (!entry?.preparing) return false;
      entry.preparing = false;
      if (!url) entry.failed = true;
      else attach(entry, url);
      return true;
    }
    function sync(plan, frame, waiting, lookAhead) {
      if (!unlocked) return {ready:false, failed:false};
      let ready = true, failed = false, failedKind = null;
      const nearby = plan.audio.filter(c => c.end > frame && c.start <= frame + lookAhead * plan.fps);
      const ids = new Set(nearby.map(c => c.id));
      for (const id of [...entries.keys()]) if (!ids.has(id)) release(id);
      // Las pistas activas tienen prioridad sobre la precarga.
      for (const item of [...nearby].sort((a,b) => Number(a.start > frame) - Number(b.start > frame))) {
        const active = item.start <= frame;
        let entry = entries.get(item.id);
        if (!entry) {
          const slot = slots.find(s => s.id === null);
          if (!slot) { if (active) { failed = true; failedKind = 'native-capacity'; } continue; }
          slot.id = item.id;
          entry = {slot, volume:item.volume, kind:item.kind, token:plan.token, revision:plan.revision,
            base:0, needsSeek:true, started:false, failed:!item.url, preparing:false, requested:Date.now()};
          entries.set(item.id, entry);
          if (item.url && item.kind === 'video_audio') {
            entry.preparing = true;
            entry.base = item.offset / plan.fps;
            entry.requested = Date.now();
            request({token:plan.token, revision:plan.revision, id:item.id});
          } else if (item.url) attach(entry, item.url);
        }
        const el = entry.slot.el;
        if (entry.preparing && Date.now() - entry.requested > 60000) entry.failed = true;
        if (!active) { if (!el.paused) el.pause(); continue; }
        if (!entry.preparing && el.readyState < 2 && Date.now() - entry.requested > 20000)
          entry.failed = true;
        if (entry.failed) {
          ready = false; failed = true; failedKind = entry.policy ? 'native-policy' : item.kind; continue;
        }
        // Safari puede bajar temporalmente readyState durante la reproducción.
        // No detener toda la mezcla por ese cambio ni corregir el reloj con búsquedas.
        if (entry.preparing || (el.readyState < 2 && !entry.started)) { ready = false; continue; }
        let target = Math.max(0, (item.offset + frame - item.start) / plan.fps - entry.base);
        if (item.kind === 'music' && Number.isFinite(el.duration) && el.duration > 0) target %= el.duration;
        if (Number.isFinite(el.duration) && target >= el.duration) { el.pause(); continue; }
        el.loop = item.kind === 'music';
        el.volume = Math.max(0, Math.min(1, volume * item.volume));
        if (waiting && (!el.paused || entry.starting)) {
          el.pause();
          entry.starting = false;
          entry.needsSeek = true;
        }
        if (entry.needsSeek && !el.seeking) {
          try {
            if (Math.abs(el.currentTime - target) > .035) el.currentTime = target;
            entry.needsSeek = false;
          } catch (_) { ready = false; continue; }
        }
        if (entry.needsSeek || el.seeking || (el.readyState < 2 && !entry.started)) {
          ready = false; continue;
        }
        if (waiting) continue;
        if (el.paused && !entry.starting) {
          entry.starting = true;
          entry.started = true;
          const current = epoch;
          try {
            Promise.resolve(el.play()).catch(error => {
              if (epoch === current && entries.get(item.id) === entry) {
                entry.failed = true; entry.policy = error?.name === 'NotAllowedError';
                if (entry.policy) unlockRequired = true;
              }
            }).finally(() => { if (epoch === current) entry.starting = false; });
          } catch (_) { entry.failed = true; entry.policy = true; entry.starting = false; }
        }
      }
      return {ready, failed, failedKind};
    }
    return {native:true, resume, clock, setVolume, level:()=>null, stop, reset, prepared, sync};
  };
})();
