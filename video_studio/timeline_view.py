"""Vista de pistas y gestos de puntero para NiceGUI."""
from html import escape
import json
from math import ceil
from pathlib import Path

from video_studio.timeline import FPS

STYLE_AND_SCRIPT = """
<style>
html, body, #q-app {height:100%; overflow:hidden}
.nicegui-content {height:100dvh; max-height:100dvh; overflow:hidden; padding:8px 16px; gap:8px; flex-wrap:nowrap}
.vs-editor {flex:1; min-height:0; width:100%; display:flex; flex-direction:column; align-items:stretch; gap:8px}
.vs-top {display:flex; justify-content:space-between; align-items:flex-start; width:100%; gap:16px; flex:none}
.vs-preview {width:min(36vw, 360px, 42vh); aspect-ratio:16/9; background:#111827; overflow:hidden;
 border-radius:8px; display:flex; align-items:center; justify-content:center; flex:none}
.vs-preview img, .vs-preview video {width:100%; height:100%; object-fit:contain}
.vs-timeline {flex:1; min-height:0; width:100%; overflow:hidden; border:1px solid #64748b55; border-radius:8px}
.vs-modal {width:min(640px, 94vw); max-height:90dvh; overflow-y:auto}
.vs-scroll {overflow-x:auto; overflow-y:hidden; height:100%; width:100%; padding:8px 0 16px}
.vs-canvas {position:relative; min-width:100%; min-height:100%; user-select:none; font:13px sans-serif; outline:none; touch-action:pan-x}
.vs-ruler,.vs-track {position:relative; margin-left:72px; min-width:calc(100% - 72px);
 background:repeating-linear-gradient(to right,#64748b55 0px,#64748b55 1px,transparent 1px,transparent var(--vs-scale))}
.vs-ruler {height:28px; color:#94a3b8}
.vs-tick {position:absolute; top:4px; padding-left:3px; pointer-events:none}
.vs-track {height:58px; border-bottom:1px solid #64748b; background-color:#64748b18}
.vs-name {position:absolute; left:0; width:70px; padding-top:18px; font-weight:600; pointer-events:none}
.vs-clip {position:absolute; top:5px; height:46px; border:1px solid #60a5fa; border-radius:5px;
 background:#1e40af; color:white; cursor:grab; display:flex; align-items:center;
 overflow:hidden; box-sizing:border-box; touch-action:none}
.vs-clip.audio {background:#166534; border-color:#4ade80}
.vs-clip.music {background:#6b21a8; border-color:#c084fc}
.vs-link {position:absolute; top:32px; width:20px; height:18px; padding:1px; border:1px solid #94a3b8;
 border-radius:4px; background:#334155; color:white; cursor:pointer; z-index:3; display:flex; align-items:center}
.vs-link.off {background:#475569; color:#cbd5e1}
.vs-link svg {width:16px; height:16px}
.vs-block-link {position:absolute; top:77px; width:20px; height:20px; padding:2px; z-index:6;
 border:1px solid #94a3b8; border-radius:50%; background:#334155; color:white; cursor:pointer}
.vs-block-link.off {background:#475569}
.vs-block-link svg {width:14px; height:14px}
.vs-boundary {position:absolute; top:28px; height:116px; width:2px; background:#fbbf24;
 pointer-events:none; z-index:3}
.vs-clip.selected {outline:2px solid #fbbf24; z-index:2}
.vs-handle {width:9px; flex:none; height:100%; cursor:ew-resize; background:#ffffff30}
.vs-label {overflow:hidden; white-space:nowrap; text-overflow:ellipsis; flex:1; padding:0 4px; pointer-events:none}
.vs-hover, .vs-playhead {position:absolute; top:0; bottom:0; width:1px; pointer-events:none; z-index:4}
.vs-hover {background:#e2e8f0; display:none}
.vs-playhead {background:#ef4444; width:2px}
.vs-playhead::before {content:''; position:absolute; top:0; left:-4px; border-left:5px solid transparent;
 border-right:5px solid transparent; border-top:8px solid #ef4444}
.vs-marquee {position:absolute; border:1px solid #60a5fa; background:#60a5fa33; pointer-events:none; z-index:5; display:none}
</style>
<script>__RIPPLE_SCRIPT__</script>
<script>
(() => {
 if (window.videoStudioTimeline) return;
 window.videoStudioTimeline = true;
 let gesture = null, scrollLeft = 0, lastClick = null, restoreFocus = false;
 const layouts = new WeakMap();
 const layout = canvas => {
   if (!layouts.has(canvas)) layouts.set(canvas, JSON.parse(canvas.dataset.layout));
   return layouts.get(canvas);
 };
 function draw(canvas, positions) {
   const scale = +canvas.dataset.scale / 30;
   const byId = new Map(positions.map(c=>[c.id,c]));
   for (const el of clips(canvas)) {
     const c=byId.get(el.dataset.id);
     el.style.left=c.start*scale+'px';
     el.style.width=(c.end-c.start)*scale+'px';
   }
   for (const el of canvas.querySelectorAll('.vs-link')) {
     const c=positions.find(c=>c.scene===el.dataset.scene && c.kind==='image');
     if (c) el.style.left=c.start*scale+3+'px';
   }
   for (const el of canvas.querySelectorAll('.vs-block-link, .vs-boundary')) {
     const starts=positions.filter(c=>c.scene===el.dataset.right && c.kind!=='music').map(c=>c.start);
     if (starts.length) el.style.left=72+Math.min(...starts)*scale-(el.matches('.vs-block-link') ? 10 : 1)+'px';
   }
 }
 const clips = canvas => [...canvas.querySelectorAll('.vs-clip')];
 const selected = canvas => clips(canvas).filter(el => el.classList.contains('selected'));
 const withLinks = (canvas, elements) => {
   const links = new Set(elements.map(el => el.dataset.link).filter(Boolean));
   return clips(canvas).filter(el => elements.includes(el) || (el.dataset.link && links.has(el.dataset.link)));
 };
 const select = (canvas, elements, primary) => {
   const ids = new Set(elements.map(el => el.dataset.id));
   for (const el of clips(canvas)) el.classList.toggle('selected', ids.has(el.dataset.id));
   emitEvent('vs_selection', {ids:[...ids], primary:primary?.dataset.id || null});
 };
 const position = (canvas, e) => {
   const r = canvas.getBoundingClientRect();
   return {x:e.clientX-r.left, y:e.clientY-r.top};
 };
 const frameAt = (canvas, x) => Math.max(0, Math.min(Math.floor((canvas.clientWidth-72)*30 / +canvas.dataset.scale),
   Math.round((x-72) * 30 / +canvas.dataset.scale)));
 const marker = (canvas, frame) => {
   canvas.querySelector('.vs-playhead').style.left = (72 + frame * +canvas.dataset.scale / 30)+'px';
   emitEvent('vs_mark', {frame});
 };
 document.addEventListener('scroll', e => {
   if (e.target.matches?.('.vs-scroll') && e.target.isConnected) scrollLeft = e.target.scrollLeft;
 }, true);
 new MutationObserver(records => {
   for (const record of records) for (const node of record.addedNodes) {
     if (!(node instanceof Element)) continue;
     const scroller = node.matches('.vs-scroll') ? node : node.querySelector('.vs-scroll');
     if (scroller) {
       scroller.scrollLeft = scrollLeft;
       if (restoreFocus) {
         scroller.querySelector('.vs-canvas')?.focus({preventScroll:true});
         restoreFocus = false;
       }
     }
   }
 }).observe(document.documentElement, {childList:true, subtree:true});
 window.videoStudioTimelineReset = () => { scrollLeft = 0; lastClick = null; };
 document.addEventListener('pointerover', e => {
   const canvas = e.target.closest('.vs-canvas');
   if (canvas) canvas.querySelector('.vs-hover').style.display = 'block';
 });
 document.addEventListener('pointerout', e => {
   const canvas = e.target.closest('.vs-canvas');
   if (canvas && !canvas.contains(e.relatedTarget)) canvas.querySelector('.vs-hover').style.display = 'none';
 });
 document.addEventListener('pointermove', e => {
   const canvas = gesture?.canvas || e.target.closest('.vs-canvas');
   if (!canvas) return;
   const p = position(canvas, e);
   const hover = canvas.querySelector('.vs-hover');
   hover.style.left = (72 + frameAt(canvas, p.x) * +canvas.dataset.scale / 30)+'px';
   hover.style.display = p.x >= 72 && p.x <= canvas.clientWidth ? 'block' : 'none';
   if (!gesture || gesture.pointer !== e.pointerId) return;
   const g = gesture;
   if (Math.abs(p.x-g.x) > 3 || Math.abs(p.y-g.y) > 3) g.moved = true;
   if (!g.moved) return;
   if (g.mode === 'box') {
     const box = canvas.querySelector('.vs-marquee');
     const left = Math.min(g.x,p.x), top = Math.min(g.y,p.y);
     const right = Math.max(g.x,p.x), bottom = Math.max(g.y,p.y);
     Object.assign(box.style, {display:'block', left:left+'px', top:top+'px',
       width:(right-left)+'px', height:(bottom-top)+'px'});
     const hits = clips(canvas).filter(el => {
       const r = el.getBoundingClientRect(), c = canvas.getBoundingClientRect();
       return r.right-c.left >= left && r.left-c.left <= right &&
              r.bottom-c.top >= top && r.top-c.top <= bottom;
     });
     const ids = new Set([...g.base, ...hits].map(el => el.dataset.id));
     for (const el of clips(canvas)) el.classList.toggle('selected', ids.has(el.dataset.id));
     return;
   }
   if (g.mode === 'empty') return;
   const requested = Math.round((p.x-g.x)*30 / +canvas.dataset.scale);
   const plan=window.videoStudioRipple.plan(layout(canvas),g.mode,g.items.map(i=>i.el.dataset.id),
     g.items[0].el.dataset.id,requested);
   g.delta=plan.delta;
   draw(canvas,plan.clips);
 });
 document.addEventListener('pointerdown', e => {
   const canvas = e.target.closest('.vs-canvas');
   if (!canvas || e.button !== 0 || gesture) return;
   if (e.target.closest('.vs-link, .vs-block-link')) return;
   const p = position(canvas,e);
   if (p.x < 72 || p.x > canvas.clientWidth) return;
   e.preventDefault();
   restoreFocus = false;
   canvas.focus({preventScroll:true});
   const el = e.target.closest('.vs-clip');
   let mode, items = [], base = selected(canvas);
   if (el) {
     if (!el.classList.contains('selected')) select(canvas, e.shiftKey ? [...base, el] : [el], el);
     else select(canvas, base, el);
     mode = e.target.dataset.edge || 'move';
     if (mode !== 'move' && selected(canvas).length > 1) {
       select(canvas, [el], el);
     }
     items = (mode === 'move' ? withLinks(canvas, selected(canvas)) : [el]).map(item => ({
       el:item, start:+item.dataset.start, end:+item.dataset.end, offset:+item.dataset.offset,
       audio:item.classList.contains('audio') || item.classList.contains('music')
     }));
   } else {
     mode = e.shiftKey && !e.target.closest('.vs-ruler') ? 'box' : 'empty';
     if (mode === 'empty') select(canvas, [], null);
   }
   gesture = {canvas, pointer:e.pointerId, x:p.x, y:p.y, mode, items, base, el,
              shift:e.shiftKey, moved:false, delta:0};
   canvas.setPointerCapture(e.pointerId);
 });
 function finish(e, cancel) {
   if (!gesture || gesture.pointer !== e.pointerId) return;
   const g = gesture; gesture = null;
   g.canvas.querySelector('.vs-marquee').style.display = 'none';
   if (cancel) {
     draw(g.canvas,layout(g.canvas).clips);
     if (g.mode === 'box') select(g.canvas, g.base, g.base.at(-1));
     return;
   }
   if (g.mode === 'box') {
     select(g.canvas, selected(g.canvas), selected(g.canvas).at(-1));
   } else if (g.delta && g.mode === 'move') {
     emitEvent('vs_move', {ids:g.items.map(i => i.el.dataset.id), delta:g.delta});
   } else if (g.delta && (g.mode === 'left' || g.mode === 'right')) {
     const i = g.items[0];
     emitEvent('vs_edit', {id:i.el.dataset.id, start:i.start+(g.mode === 'left' ? g.delta : 0),
       end:i.end+(g.mode === 'right' ? g.delta : 0),
       offset:Math.max(0,i.offset+(g.mode === 'left' && i.audio ? g.delta : 0))});
   } else if (!g.moved && !g.shift) {
     marker(g.canvas, frameAt(g.canvas, g.x));
     if (g.el) {
       const now = Date.now(), id = g.el.dataset.id;
       if (lastClick && lastClick.id === id && now-lastClick.time < 350) {
         emitEvent('vs_open', {id}); lastClick = null;
       } else lastClick = {id, time:now};
     } else lastClick = null;
   }
 }
 document.addEventListener('pointerup', e => finish(e, false));
 document.addEventListener('pointercancel', e => finish(e, true));
 document.addEventListener('click', e => {
   const boundary=e.target.closest('.vs-block-link');
   if (boundary) {
     e.preventDefault();
     emitEvent('vs_block_link',{left:boundary.dataset.left,right:boundary.dataset.right});
     return;
   }
   const link = e.target.closest('.vs-link');
   if (link) {
     e.preventDefault();
     emitEvent('vs_link', {scene:link.dataset.scene});
   }
 });
 document.addEventListener('keydown', e => {
   const canvas = e.target.closest('.vs-canvas');
   if (!canvas || gesture || !['ArrowLeft','ArrowRight'].includes(e.key)) return;
   const items = selected(canvas);
   if (!items.length) return;
   e.preventDefault();
   restoreFocus = true;
   emitEvent('vs_move', {ids:withLinks(canvas, items).map(el => el.dataset.id), delta:e.key === 'ArrowLeft' ? -1 : 1});
 });
})();
</script>
""".replace("__RIPPLE_SCRIPT__", Path(__file__).with_name("timeline_ripple.js").read_text(encoding="utf-8"))


def timeline_html(project, selected, scale=70, generating=None, selected_ids=()):
    from video_studio.narration import narration_status
    from video_studio.ripple import block_spans, neighboring_blocks
    clips = project.clips or []
    seconds = max(10, ceil(max((c.end for c in clips), default=0) / FPS) + 2,
                  ceil(project.playhead_frame / FPS) + 2)
    width = seconds * scale
    labels = {scene.id: scene.script for scene in project.scenes}
    numbers = {scene.id: index for index, scene in enumerate(project.scenes, 1)}
    statuses = {scene.id: "Generando" if scene.id == generating else
                narration_status(scene, project.narration_defaults) for scene in project.scenes}
    audio_ids = {scene.id for scene in project.scenes if scene.audio}
    scenes = {scene.id: scene for scene in project.scenes}
    layout = {
        "clips": [{"id": c.id, "scene": c.scene_id, "kind": c.kind, "start": c.start, "end": c.end,
                   "vertical": c.kind in ("image", "audio") and scenes[c.scene_id].linked} for c in clips],
        "links": project.block_links,
    }
    layout_json = escape(json.dumps(layout, separators=(",", ":")), quote=True)
    out = [f'<div class="vs-scroll"><div class="vs-canvas" tabindex="0" data-scale="{scale}" '
           f'data-width="{width}" data-max-frame="{seconds * FPS}" data-layout="{layout_json}" '
           f'style="width:{width + 72}px;--vs-scale:{scale}px">',
           f'<div class="vs-ruler" style="width:{width}px">']
    tick = max(1, ceil(55 / scale))
    out.extend(f'<span class="vs-tick" style="left:{s * scale}px">{s}s</span>' for s in range(0, seconds, tick))
    out.append('</div>')
    for kind, name in (("image", "Imagen"), ("audio", "Voz"), ("music", "Música")):
        out.append(f'<div class="vs-name">{name}</div><div class="vs-track" style="width:{width}px">')
        for clip in clips:
            if clip.kind != kind or (kind == "audio" and clip.scene_id not in audio_ids):
                continue
            css = " selected" if clip.id in selected_ids else ""
            if kind == "music":
                label = escape(project.music.get("title", "Música de fondo"), quote=True)
            else:
                label = escape(f"Bloque {numbers[clip.scene_id]} · {statuses[clip.scene_id]} · {labels.get(clip.scene_id, '')}", quote=True)
            link = clip.scene_id if kind != "music" and scenes[clip.scene_id].linked else ""
            out.append(f'<div class="vs-clip {kind}{css}" data-id="{escape(clip.id, quote=True)}" '
                       f'data-link="{escape(link, quote=True)}" '
                       f'data-start="{clip.start}" data-end="{clip.end}" data-offset="{clip.offset}" '
                       f'title="{label}" style="left:{clip.start * scale / FPS}px;'
                       f'width:{(clip.end - clip.start) * scale / FPS}px">'
                       f'<span class="vs-handle" data-edge="left"></span><span class="vs-label">{label}</span>'
                       '<span class="vs-handle" data-edge="right"></span></div>')
            if kind == "image" and any(c.scene_id == clip.scene_id and c.kind == "audio" for c in clips):
                linked = scenes[clip.scene_id].linked
                title = "Romper enlace con la voz" if linked else "Enlazar imagen y voz"
                icon = ('<path d="M10 6l2-2a3 3 0 0 1 4 4l-2 2M8 10l-2 2a3 3 0 0 0 4 4l2-2M7 13l6-6"/>'
                        + ('' if linked else '<path d="M3 3l14 14"/>'))
                out.append(f'<button type="button" class="vs-link{"" if linked else " off"}" '
                           f'data-scene="{escape(clip.scene_id, quote=True)}" title="{title}" aria-label="{title}" '
                           f'style="left:{clip.start * scale / FPS + 3}px">'
                           f'<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" '
                           f'stroke-linecap="round">{icon}</svg></button>')
        out.append('</div>')
    spans = block_spans(project)
    for left, right in neighboring_blocks(project):
        linked = [left, right] in (project.block_links or [])
        x = 72 + spans[right][0] * scale / FPS
        if linked:
            out.append(f'<div class="vs-boundary" data-right="{escape(right, quote=True)}" style="left:{x - 1}px"></div>')
        title = "Romper enlace entre bloques" if linked else "Unir con el bloque anterior"
        icon = ('<path d="M10 6l2-2a3 3 0 0 1 4 4l-2 2M8 10l-2 2a3 3 0 0 0 4 4l2-2M7 13l6-6"/>'
                + ('' if linked else '<path d="M3 3l14 14"/>'))
        out.append(f'<button type="button" class="vs-block-link{"" if linked else " off"}" '
                   f'data-left="{escape(left, quote=True)}" data-right="{escape(right, quote=True)}" '
                   f'title="{title}" aria-label="{title}" style="left:{x - 10}px">'
                   f'<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" '
                   f'stroke-linecap="round">{icon}</svg></button>')
    out.append(f'<div class="vs-hover"></div><div class="vs-playhead" '
               f'style="left:{72 + project.playhead_frame * scale / FPS}px"></div>'
               '<div class="vs-marquee"></div></div></div>')
    return "".join(out)
