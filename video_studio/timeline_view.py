"""Vista de pistas y gestos de puntero para NiceGUI."""
from html import escape
from math import ceil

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
.vs-canvas {position:relative; user-select:none; font:13px sans-serif}
.vs-ruler,.vs-track {position:relative; margin-left:72px;
 background:repeating-linear-gradient(to right,#64748b55 0px,#64748b55 1px,transparent 1px,transparent 70px)}
.vs-ruler {height:28px; color:#94a3b8}
.vs-tick {position:absolute; top:4px; padding-left:3px}
.vs-track {height:58px; border-bottom:1px solid #64748b; background-color:#64748b18}
.vs-name {position:absolute; left:0; width:70px; padding-top:18px; font-weight:600}
.vs-clip {position:absolute; top:5px; height:46px; border:1px solid #60a5fa; border-radius:5px;
 background:#1e40af; color:white; cursor:grab; display:flex; align-items:center;
 overflow:hidden; box-sizing:border-box; touch-action:none}
.vs-clip.audio {background:#166534; border-color:#4ade80}
.vs-clip.selected {outline:2px solid #fbbf24; z-index:2}
.vs-handle {width:9px; flex:none; height:100%; cursor:ew-resize; background:#ffffff30}
.vs-label {overflow:hidden; white-space:nowrap; text-overflow:ellipsis; flex:1; padding:0 4px; pointer-events:none}
</style>
<script>
(() => {
 if (window.videoStudioTimeline) return;
 window.videoStudioTimeline = true;
 let drag = null;
 let scrollLeft = 0;
 document.addEventListener('scroll', e => {
   if (e.target.matches?.('.vs-scroll') && e.target.isConnected) scrollLeft = e.target.scrollLeft;
 }, true);
 new MutationObserver(records => {
   for (const record of records) for (const node of record.addedNodes) {
     if (!(node instanceof Element)) continue;
     const scroller = node.matches('.vs-scroll') ? node : node.querySelector('.vs-scroll');
     if (scroller) scroller.scrollLeft = scrollLeft;
   }
 }).observe(document.documentElement, {childList:true, subtree:true});
 window.videoStudioTimelineReset = () => { scrollLeft = 0; };
 document.addEventListener('pointerdown', e => {
   const el = e.target.closest('.vs-clip');
   if (!el || e.button !== 0 || drag) return;
   e.preventDefault();
   const mode = e.target.dataset.edge || 'move';
   const pxPerFrame = +el.closest('.vs-canvas').dataset.scale / 30;
   drag = {el, mode, pxPerFrame, audio:el.classList.contains('audio'), pointer:e.pointerId, x:e.clientX, start:+el.dataset.start,
           end:+el.dataset.end, offset:+el.dataset.offset, delta:0};
   el.setPointerCapture(e.pointerId);
 });
 document.addEventListener('pointermove', e => {
   if (!drag || drag.pointer !== e.pointerId) return;
   const pxPerFrame = drag.pxPerFrame;
   let d = Math.round((e.clientX - drag.x) / pxPerFrame);
   if (drag.mode === 'left') d = Math.max(-(drag.audio ? Math.min(drag.start, drag.offset) : drag.start), Math.min(d, drag.end-drag.start-1));
   else if (drag.mode === 'right') d = Math.max(d, drag.start+1-drag.end);
   else d = Math.max(d, -drag.start);
   drag.delta = d;
   const start = drag.start + (drag.mode === 'right' ? 0 : d);
   const end = drag.end + (drag.mode === 'left' ? 0 : d);
   drag.el.style.left = (start * pxPerFrame) + 'px';
   drag.el.style.width = ((end-start) * pxPerFrame) + 'px';
 });
 function finish(e, cancel) {
   if (!drag || drag.pointer !== e.pointerId) return;
   const d = drag; drag = null;
   if (cancel) {
     d.el.style.left = (d.start * d.pxPerFrame) + 'px';
     d.el.style.width = ((d.end-d.start) * d.pxPerFrame) + 'px';
     return;
   }
   emitEvent('vs_select', {id:d.el.dataset.id, activate:!d.delta && Math.abs(e.clientX-d.x) < 5});
   if (d.delta) emitEvent('vs_edit', {id:d.el.dataset.id,
     start:d.start+(d.mode === 'right' ? 0 : d.delta),
     end:d.end+(d.mode === 'left' ? 0 : d.delta),
     offset:d.offset+(d.mode === 'left' && d.audio ? d.delta : 0)});
 }
 document.addEventListener('pointerup', e => finish(e, false));
 document.addEventListener('pointercancel', e => finish(e, true));
})();
</script>
"""


def timeline_html(project, selected, scale=70, generating=None):
    from video_studio.narration import narration_status
    clips = project.clips or []
    seconds = max(10, ceil(max((c.end for c in clips), default=0) / FPS) + 2)
    width = seconds * scale
    labels = {scene.id: scene.script for scene in project.scenes}
    numbers = {scene.id: index for index, scene in enumerate(project.scenes, 1)}
    statuses = {scene.id: "Generando" if scene.id == generating else
                narration_status(scene, project.narration_defaults) for scene in project.scenes}
    audio_ids = {scene.id for scene in project.scenes if scene.audio}
    out = [f'<div class="vs-scroll"><div class="vs-canvas" data-scale="{scale}" style="width:{width + 72}px">',
           f'<div class="vs-ruler" style="width:{width}px">']
    tick = max(1, ceil(55 / scale))
    out.extend(f'<span class="vs-tick" style="left:{s * scale}px">{s}s</span>' for s in range(0, seconds, tick))
    out.append('</div>')
    for kind, name in (("image", "Imagen"), ("audio", "Audio")):
        out.append(f'<div class="vs-name">{name}</div><div class="vs-track" style="width:{width}px">')
        for clip in clips:
            if clip.kind != kind or (kind == "audio" and clip.scene_id not in audio_ids):
                continue
            css = " selected" if clip.scene_id == selected else ""
            label = escape(f"Bloque {numbers[clip.scene_id]} · {statuses[clip.scene_id]} · {labels.get(clip.scene_id, '')}", quote=True)
            out.append(f'<div class="vs-clip {kind}{css}" data-id="{escape(clip.id, quote=True)}" '
                       f'data-start="{clip.start}" data-end="{clip.end}" data-offset="{clip.offset}" '
                       f'title="{label}" style="left:{clip.start * scale / FPS}px;'
                       f'width:{(clip.end - clip.start) * scale / FPS}px">'
                       f'<span class="vs-handle" data-edge="left"></span><span class="vs-label">{label}</span>'
                       '<span class="vs-handle" data-edge="right"></span></div>')
        out.append('</div>')
    out.append('</div></div>')
    return "".join(out)
