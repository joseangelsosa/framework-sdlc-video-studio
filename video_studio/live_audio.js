/* Mezcla del visor con un único reloj de audio y fuentes programadas. */
(() => {
  window.videoStudioAudioFactory = request => {
    const Context = window.AudioContext || window.webkitAudioContext;
    if (!Context) return null;
    let context = null, master = null, analyser = null, samples = null, volume = 1;
    let entries = new Map(), buffers = new Map(), sources = new Map(), suspendedSince = 0;
    const maxBytes = 128 * 1024 * 1024;
    function open() {
      if (!context) {
        context = new Context();
        master = context.createGain();
        master.gain.value = volume;
        if (context.createAnalyser) {
          analyser = context.createAnalyser();
          analyser.fftSize = 1024;
          samples = new Float32Array(analyser.fftSize);
          master.connect(analyser);
          analyser.connect(context.destination);
        } else master.connect(context.destination);
      }
      return context;
    }
    function setVolume(value) {
      if (!Number.isFinite(value)) return;
      volume = Math.max(0, Math.min(1, value));
      if (master) master.gain.value = volume;
    }
    function level() {
      if (!analyser) return null;
      analyser.getFloatTimeDomainData(samples);
      let peak = 0;
      for (const sample of samples) peak = Math.max(peak, Math.abs(sample));
      return Math.min(1, peak);
    }
    function resume() {
      try { return Promise.resolve(open().resume()).catch(() => false); }
      catch (_) { return Promise.resolve(false); }
    }
    function clock() {
      return context?.state === 'running' ? context.currentTime : null;
    }
    function bounded(promise, milliseconds) {
      return new Promise((resolve, reject) => {
        const timer = setTimeout(() => reject(new Error('Tiempo de espera de audio agotado')), milliseconds);
        Promise.resolve(promise).then(value => { clearTimeout(timer); resolve(value); },
          error => { clearTimeout(timer); reject(error); });
      });
    }
    function stop() {
      for (const {source, gain} of sources.values()) {
        try { source.stop(); } catch (_) {}
        source.disconnect();
        gain.disconnect();
      }
      sources.clear();
    }
    function reset(clear = false) {
      stop();
      entries.clear();
      if (clear) buffers.clear();
    }
    function trim() {
      let bytes = 0;
      for (const value of buffers.values()) bytes += value.bytes || 0;
      for (const [url, value] of buffers) {
        if (bytes <= maxBytes && buffers.size <= 16) break;
        if (!value.bytes || buffers.size <= 1) continue;
        buffers.delete(url);
        bytes -= value.bytes;
      }
    }
    function bufferFor(url) {
      let cached = buffers.get(url);
      if (cached) {
        buffers.delete(url);
        buffers.set(url, cached);
        return cached.promise;
      }
      cached = {};
      cached.promise = bounded(fetch(url).then(response => {
        if (!response.ok) throw new Error('Audio no disponible');
        return response.arrayBuffer();
      }).then(data => new Promise((resolve, reject) => {
        open().decodeAudioData(data, resolve, reject);
      })), 20000).then(buffer => {
        cached.bytes = buffer.length * buffer.numberOfChannels * 4;
        trim();
        return buffer;
      }).catch(error => {
        if (buffers.get(url) === cached) buffers.delete(url);
        throw error;
      });
      buffers.set(url, cached);
      return cached.promise;
    }
    function load(item, plan) {
      let entry = entries.get(item.id);
      if (entry && entry.url === item.url) return entry;
      entry = {url: item.url, failed: !item.url,
        base: item.kind === 'video_audio' ? item.offset / plan.fps : 0};
      entries.set(item.id, entry);
      if (!item.url) return entry;
      if (item.kind === 'video_audio') {
        // Evitar descargar y decodificar el vídeo completo para obtener su pista de audio.
        entry.preparing = true;
        entry.requestedAt = Date.now();
        request({token: plan.token, revision: plan.revision, id: item.id});
        return entry;
      }
      bufferFor(item.url).then(buffer => {
        if (entries.get(item.id) === entry) entry.buffer = buffer;
      }).catch(() => {
        if (entries.get(item.id) !== entry) return;
        if (entry.retried) entry.failed = true;
        else {
          entry.preparing = true;
          entry.requestedAt = Date.now();
          request({token: plan.token, revision: plan.revision, id: item.id});
        }
      });
      return entry;
    }
    function prepared(id, url) {
      const entry = entries.get(id);
      if (!entry?.preparing) return false;
      entry.preparing = false;
      entry.retried = true;
      if (!url) { entry.failed = true; return true; }
      bufferFor(url).then(buffer => {
        if (entries.get(id) === entry) entry.buffer = buffer;
      }).catch(() => { if (entries.get(id) === entry) entry.failed = true; });
      return true;
    }
    function sync(plan, frame, waiting, lookAhead) {
      let ready = true, failed = false, failedKind = null;
      let ctx;
      try { ctx = open(); } catch (_) { return {ready: false, failed: true}; }
      if (ctx.state !== 'running') {
        ready = false;
        if (!suspendedSince) suspendedSince = Date.now();
        if (Date.now() - suspendedSince > 5000) { failed = true; failedKind = 'context'; }
      } else suspendedSince = 0;
      const nearby = new Set();
      for (const item of plan.audio) {
        if (item.end <= frame || item.start > frame + lookAhead * plan.fps) continue;
        nearby.add(item.id);
        const entry = load(item, plan);
        const active = item.start <= frame;
        if (entry.preparing && Date.now() - entry.requestedAt > 60000) {
          entry.preparing = false;
          entry.failed = true;
        }
        if (active && entry.failed) { failed = true; failedKind = item.kind; ready = false; }
        if (active && !entry.buffer) ready = false;
        if (waiting || ctx.state !== 'running' || !entry.buffer || sources.has(item.id)) continue;
        const buffer = entry.buffer;
        const startFrame = Math.max(frame, item.start);
        let offset = Math.max(0, (item.offset + startFrame - item.start) / plan.fps - entry.base);
        const duration = (item.end - startFrame) / plan.fps;
        if (duration <= 0 || !buffer.duration) continue;
        if (item.kind === 'music') offset %= buffer.duration;
        else if (offset >= buffer.duration) continue;
        let source, gain;
        try {
          source = ctx.createBufferSource(); gain = ctx.createGain();
          source.buffer = buffer;
          source.loop = item.kind === 'music';
          gain.gain.value = Math.max(0, Math.min(1, item.volume));
          source.connect(gain);
          gain.connect(master);
          const when = ctx.currentTime + (startFrame - frame) / plan.fps;
          const length = source.loop ? duration : Math.min(duration, buffer.duration - offset);
          source.start(when, offset, length);
          sources.set(item.id, {source, gain});
        } catch (_) {
          source?.disconnect(); gain?.disconnect();
          entry.failed = true;
          if (active) { failed = true; failedKind = item.kind; ready = false; }
        }
      }
      for (const [id] of entries) if (!nearby.has(id)) entries.delete(id);
      for (const [id, pair] of sources) {
        if (nearby.has(id)) continue;
        try { pair.source.stop(); } catch (_) {}
        pair.source.disconnect();
        pair.gain.disconnect();
        sources.delete(id);
      }
      return {ready, failed, failedKind};
    }
    return {resume, clock, setVolume, level, stop, reset, prepared, sync};
  };
})();
