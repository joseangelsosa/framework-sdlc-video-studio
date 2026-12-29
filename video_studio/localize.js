/* Traduce las etiquetas visibles sin recargar la página ni alterar campos de usuario. */
(() => {
  const originals = new WeakMap();
  const attributes = new WeakMap();
  const attrs = ['title', 'aria-label', 'aria-valuetext', 'placeholder', 'data-tip', 'value'];
  let labels = {}, patterns = [], language = 'es';
  let quasarSpanish;
  const excluded = 'script,style,textarea,input,[contenteditable="true"],.material-icons,[data-vs-user],.vs-settings-profile .q-field__native,.vs-profile-options';
  const escapeRegex = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  function translate(value, depth = 0) {
    if (!value) return value;
    const trimmed = value.trim();
    if (!trimmed) return value;
    let result = Object.hasOwn(labels, trimmed) ? labels[trimmed] : undefined;
    if (result === undefined) {
      for (const [pattern, target] of patterns) {
        const match = trimmed.match(pattern);
        if (!match) continue;
        result = target.replace(/\{(\d+)\}/g, (_, n) => {
          const part = match[Number(n) + 1] ?? '';
          const expansion = /^(?:Expand|Collapse|Expandir|Contraer) "/.test(trimmed);
          const nested = depth < 4 && (expansion || /^(?:Bloque \d+|(?:Voz|Imagen|Vídeo|Subtítulos) · Bloque \d+|Lista|Pendiente|Desactualizada|Voz|Imagen|Vídeo|Subtítulos|Proyecto)$/.test(part))
            && !(trimmed.startsWith('Bloque ') && Number(n) === 2);
          return nested ? translate(part, depth + 1) : part;
        });
        break;
      }
    }
    if (result === undefined) return value;
    return value.slice(0, value.indexOf(trimmed)) + result + value.slice(value.indexOf(trimmed) + trimmed.length);
  }
  function textNode(node) {
    if (!node.parentElement || node.parentElement.closest(excluded)) return;
    const current = node.nodeValue;
    let record = originals.get(node);
    if (!record || current !== record.last) record = {source: current};
    const next = translate(record.source);
    record.last = next;
    originals.set(node, record);
    if (current !== next) node.nodeValue = next;
  }
  function element(el) {
    if (!(el instanceof Element) || el.closest('script,style,[data-vs-user],.material-icons,.vs-profile-options')) return;
    let record = attributes.get(el) || {};
    for (const attr of attrs) {
      if (attr === 'value' && !el.matches('input.q-select__focus-target[readonly]')) continue;
      if (attr === 'value' && el.closest('.vs-settings-profile')) continue;
      if (!el.hasAttribute(attr)) continue;
      const current = el.getAttribute(attr);
      let item = record[attr];
      if (!item || current !== item.last) item = {source: current};
      const next = translate(item.source);
      item.last = next;
      record[attr] = item;
      if (current !== next) el.setAttribute(attr, next);
    }
    attributes.set(el, record);
  }
  function visit(root) {
    if (root.nodeType === Node.TEXT_NODE) { textNode(root); return; }
    if (!(root instanceof Element) || root.closest('script,style,[data-vs-user],.material-icons')) return;
    element(root);
    for (const el of root.querySelectorAll('*')) element(el);
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) textNode(walker.currentNode);
  }
  function quasarLanguage() {
    if (!window.Quasar) return;
    if (language === 'en') {
      if (Quasar.lang.enUS) Quasar.lang.set(Quasar.lang.enUS);
      return;
    }
    if (Quasar.lang.es) { Quasar.lang.set(Quasar.lang.es); return; }
    if (!quasarSpanish) {
      const source = [...document.scripts].find(s => /\/static\/lang\/[^/]+\.umd\.prod\.js/.test(s.src));
      if (!source) return;
      quasarSpanish = new Promise(resolve => {
        const script = document.createElement('script');
        script.src = source.src.replace(/[^/]+\.umd\.prod\.js$/, 'es.umd.prod.js');
        script.onload = resolve;
        script.onerror = resolve;
        document.head.appendChild(script);
      });
    }
    quasarSpanish.then(() => { if (language === 'es' && Quasar.lang.es) Quasar.lang.set(Quasar.lang.es); });
  }
  window.videoStudioLanguage = (lang, catalog) => {
    language = lang;
    labels = catalog || {};
    patterns = Object.entries(labels).filter(([s]) => /\{\d+\}/.test(s))
      .sort(([a], [b]) => b.replace(/\{\d+\}/g, '').length - a.replace(/\{\d+\}/g, '').length)
      .map(([source, target]) => {
        let pattern = '', last = 0;
        for (const m of source.matchAll(/\{\d+\}/g)) {
          pattern += escapeRegex(source.slice(last, m.index)) + '(.+?)';
          last = m.index + m[0].length;
        }
        return [new RegExp('^' + pattern + escapeRegex(source.slice(last)) + '$'), target];
      });
    document.documentElement.lang = lang;
    if (document.readyState === 'complete') quasarLanguage();
    else window.addEventListener('load', quasarLanguage, {once:true});
    visit(document.body);
  };
  function start() {
    new MutationObserver(changes => {
      for (const change of changes) {
        if (change.type === 'characterData') textNode(change.target);
        else if (change.type === 'attributes') element(change.target);
        else for (const node of change.addedNodes) visit(node);
      }
    }).observe(document.body, {subtree:true, childList:true, characterData:true, attributes:true, attributeFilter:attrs});
  }
  if (document.body) start(); else document.addEventListener('DOMContentLoaded', start, {once:true});
})();
