"""Vista de pistas y gestos de puntero para NiceGUI."""
from html import escape
import json
from math import ceil
from pathlib import Path

from video_studio.timeline import FPS, editor_clips

TRACK_HEADER_WIDTH = 180

STYLE_AND_SCRIPT = r"""
<style>
html, body, #q-app {min-height:100%; overflow:auto}
body {background:#0b101a}
body.body--light {background:#dbe3ee}
.nicegui-content {width:100%; max-width:none; height:100dvh; min-height:0;
 margin:0 auto; padding:10px 16px; gap:8px; overflow:auto; flex-wrap:nowrap}
.vs-header {display:grid; grid-template-columns:1fr auto 1fr; align-items:center; width:100%; flex:none}
.vs-header > :last-child {justify-self:end}
.vs-editor {flex:1 0 0; min-height:min-content; width:100%; display:flex; flex-direction:column; align-items:stretch; gap:8px}
.vs-editor > nicegui-refreshable {display:contents}
.vs-top {display:grid; grid-template-columns:minmax(230px, 1fr) minmax(280px, 1.2fr) minmax(260px, 1.35fr);
 align-items:start; width:100%; gap:12px; flex:none}
.vs-section {border:1px solid #64748b55; border-radius:8px; padding:8px; min-width:0}
.vs-section-title {font-weight:600; font-size:15px}
.vs-inactive {opacity:.6; pointer-events:none}
.vs-project-panel {display:flex; flex-direction:column; gap:8px; min-width:0}
.vs-create-actions {display:flex; flex-wrap:wrap; gap:6px; width:100%; min-width:0;
 justify-content:center; margin-inline:auto}
.vs-create-actions {max-width:214px}
.vs-active-actions {display:grid; grid-template-columns:repeat(3,minmax(0,84px)); gap:6px;
 width:100%; max-width:264px; min-width:0; margin-inline:auto; justify-content:start}
.vs-create-actions .vs-panel-card {width:104px; max-width:calc((100% - 6px)/2)}
.vs-active-actions .vs-panel-card {width:100%}
.vs-project-panel {container-type:inline-size}
@container (min-width:434px) {
 .vs-create-actions {max-width:434px}
}
@container (min-width:354px) {
 .vs-active-actions {max-width:354px; grid-template-columns:repeat(4,minmax(0,84px))}
}
.vs-panel-card.q-btn {flex:0 0 auto; aspect-ratio:1; min-width:0; min-height:0 !important;
 padding:4px; border-radius:10px; text-transform:none; white-space:normal;
 border:1px solid #64748b66; box-shadow:0 2px 5px #0003}
.vs-panel-card .q-btn__content {display:flex; flex-direction:column; flex-wrap:nowrap;
 gap:4px; width:100%; min-width:0; text-align:center; line-height:1.15}
.vs-panel-card .q-icon {font-size:24px; margin:0 !important}
.vs-panel-card .block {white-space:normal; max-width:100%; font-size:12px}
.vs-active-panel .vs-panel-card .block {font-size:11.5px}
.vs-create-panel .vs-panel-card .q-icon {font-size:28px}
.vs-create-panel .vs-panel-card .block {font-size:12px}
.vs-create-panel .vs-panel-card.q-btn {background:#194a79 !important; color:#f1f7ff !important;
 border-color:#548bc2; box-shadow:0 4px 9px #0004; font-weight:600}
.vs-active-panel .vs-panel-card.q-btn {background:#293848 !important; color:#e2e8f0 !important;
 border-color:#526578}
.vs-panel-card:focus-visible {outline:2px solid #60a5fa; outline-offset:2px}
body.body--light .vs-create-panel .vs-panel-card.q-btn {background:#dbeafe !important; color:#173b74 !important}
body.body--light .vs-active-panel .vs-panel-card.q-btn {background:#eef2f7 !important; color:#26374b !important}
.vs-player-panel {display:grid; grid-template-columns:minmax(0,1fr) auto;
 align-items:center; gap:6px; min-width:0; container-type:inline-size}
.vs-player-panel > .vs-section-title {grid-column:1 / -1; grid-row:1; text-align:center}
.vs-player-panel > nicegui-refreshable, .vs-player-content, .vs-player-content > [data-live-plan] {display:contents}
.vs-player-panel .vs-live-stage, .vs-player-empty {grid-column:1 / -1; grid-row:2; justify-self:center}
.vs-preview {width:100%; max-width:min(360px, 58dvh); aspect-ratio:16/9; background:#111827; overflow:hidden;
 border:1px solid #64748b66; border-radius:8px; display:flex; align-items:center; justify-content:center}
.vs-preview img, .vs-preview video {width:100%; height:100%; object-fit:contain}
.vs-output-actions {display:flex; grid-column:2; grid-row:3; justify-self:start; align-items:center}
.vs-output-actions .q-btn {padding:0 8px; min-height:32px; white-space:nowrap}
.vs-output-actions .q-btn__content {flex-wrap:nowrap}
.vs-toolbar {display:flex; align-items:center; flex-wrap:wrap; gap:8px; width:100%; flex:none}
.vs-toolbar .q-btn {width:25px; height:25px; min-width:25px !important; min-height:25px !important;
 padding:0 !important; border-radius:50%}
.vs-toolbar .q-btn .q-icon {font-size:17px !important}
.vs-toolbar .q-btn__content {gap:0}

.vs-timeline-area {flex:1 0 200px; min-height:200px; min-width:0; width:100%; display:flex; gap:8px}
.vs-track-panel {flex:1; min-width:0; min-height:0; display:flex; flex-direction:column; gap:3px}
.vs-history {flex:0 0 210px; min-height:0; display:flex; flex-direction:column; gap:4px;
 border:1px solid #64748b55; border-radius:8px; padding:6px; overflow:hidden}
.vs-history-heading {display:flex; align-items:center; justify-content:space-between; flex:none}
.vs-history-list {overflow-y:auto; min-height:0; display:flex; flex-direction:column; align-items:stretch}
.vs-history-entry {font-size:11px !important; min-height:26px !important; text-align:left}
.vs-history-entry .q-icon {font-size:16px !important; margin-right:4px}
.vs-history-entry .q-btn__content {flex-wrap:nowrap; justify-content:flex-start; overflow:hidden}
.vs-history-current {background:#2563eb44}
.vs-range-tools {display:flex; align-items:center; gap:5px; padding-left:__TRACK_WIDTH__px; min-height:28px; flex:none}
.vs-timeline {flex:1; min-height:0; width:100%; overflow:hidden; border:1px solid #64748b55; border-radius:8px}
.vs-timeline > nicegui-refreshable, .vs-timeline .nicegui-html {display:block; height:100%; min-height:0}
.vs-transport {display:flex; grid-column:1; grid-row:3; align-items:center; justify-self:end; gap:4px; margin:4px 0; min-width:0}
.vs-master-volume {display:flex; align-items:center; gap:2px; min-width:0}
.vs-volume-mute {display:inline-flex; align-items:center; justify-content:center; background:transparent; color:inherit;
 border:0; cursor:pointer; padding:2px}
.vs-volume-mute .material-icons {font-size:20px}
.vs-volume-slider {display:flex; flex-direction:column; justify-content:center; width:clamp(48px, 8vw, 90px); min-width:0}
.vs-volume-slider input {width:100%; min-width:0; height:18px; margin:0; accent-color:#60a5fa; cursor:pointer}
.vs-volume-meter {height:3px; border-radius:2px; background:#64748b55; overflow:hidden}
.vs-volume-meter span {display:block; height:100%; width:0; background:#34d399}
.vs-meter-unavailable {opacity:.3}
.vs-volume-value {font-size:10px; line-height:11px; text-align:center; font-variant-numeric:tabular-nums}
@container (max-width:360px) {
 .vs-transport {gap:2px}
 .vs-transport-button {width:28px !important}
 .vs-volume-slider {width:48px}
}
@container (max-width:330px) {
 .vs-output-actions .q-btn .block {display:none}
 .vs-output-actions .q-btn {min-width:36px; padding:0 6px}
}
.vs-transport-button {display:inline-flex; align-items:center; justify-content:center; width:34px; height:32px;
 border:1px solid #64748b66; border-radius:6px; background:transparent; color:inherit; cursor:pointer}
.vs-transport-button:disabled {opacity:.4; cursor:default}
.vs-transport-button:focus-visible {outline:2px solid #60a5fa}
@media (max-width:850px) {
 .vs-top {grid-template-columns:minmax(230px,1fr) minmax(280px,1.2fr); gap:8px}
 .vs-player-panel {grid-column:1 / -1}
 .vs-history {flex-basis:160px}
 .nicegui-content {height:auto; min-height:100dvh}
 .vs-editor {flex:1 0 auto}
 .vs-timeline-area {flex:1 0 300px; min-height:300px}
}
@media (max-width:560px) {
 .nicegui-content {padding:8px}
 .vs-top {grid-template-columns:minmax(0,1fr)}
 .vs-player-panel {grid-column:auto}
 .vs-timeline-area {height:auto; flex-direction:column}
 .vs-track-panel {flex:0 0 300px}
 .vs-history {flex:0 0 auto; max-height:130px}
 .vs-range-tools {padding-left:0}
}
@media (max-height:560px) and (min-width:851px) {
 .nicegui-content {height:auto; min-height:100dvh}
 .vs-editor {flex:1 0 auto}
 .vs-timeline-area {flex:1 0 200px}
}
.vs-modal {width:min(640px, 94vw); max-height:90dvh; overflow-y:auto}
.vs-scroll {overflow-x:auto; overflow-y:auto; height:100%; width:100%; padding:8px 0 16px}
.vs-canvas {position:relative; min-width:100%; min-height:100%; user-select:none; font:13px sans-serif; outline:none; touch-action:pan-x}
.vs-ruler,.vs-track {position:relative;
 background:repeating-linear-gradient(to right,#64748b55 0px,#64748b55 1px,transparent 1px,transparent var(--vs-scale))}
.vs-ruler {margin-left:__TRACK_WIDTH__px; height:28px; color:#94a3b8}
.vs-tick {position:absolute; top:4px; padding-left:3px; pointer-events:none}
.vs-track-row {display:flex; width:max-content; height:58px}
.vs-track {height:58px; border-bottom:1px solid #64748b; background-color:#64748b18}
.vs-name {position:sticky; left:0; z-index:8; width:__TRACK_WIDTH__px; flex:0 0 __TRACK_WIDTH__px; display:flex;
 align-items:center; gap:4px; padding:3px 4px; font-weight:600; background:#253044; border-bottom:1px solid #64748b}
.vs-track-name {flex:1; min-width:0; text-align:left}
.vs-track-actions {display:grid; grid-template-columns:repeat(3,25px); gap:1px; flex:none; margin-left:auto}
.body--light .vs-name {background:#dbe3ee}
.vs-track-action {border:0; border-radius:50%; background:transparent; color:inherit; width:25px; height:25px;
 display:inline-flex; align-items:center; justify-content:center; cursor:pointer; padding:0}
.vs-track-action:hover {background:#64748b44}
.vs-track-action .material-icons {font-size:17px}
.vs-track.drop-target {outline:2px solid #60a5fa; outline-offset:-2px; background-color:#2563eb33}
.vs-tip {position:fixed; z-index:10000; pointer-events:none; background:#334155; color:white; padding:4px 8px;
 border-radius:4px; font:12px sans-serif; max-width:280px; box-shadow:0 2px 6px #0005}
.vs-clip {position:absolute; top:5px; height:46px; border:1px solid #60a5fa; border-radius:5px;
 background:#1e40af; color:white; cursor:grab; display:flex; align-items:center;
 overflow:hidden; box-sizing:border-box; touch-action:none}
.vs-clip.audio {background:#166534; border-color:#4ade80}
.vs-clip.music {background:#6b21a8; border-color:#c084fc}
.vs-clip.subtitle {background:#713f1255; border-color:#d97706}
.vs-clip.subtitle.off, .vs-clip.music.off {opacity:.5}
.vs-caption {position:absolute; top:0; bottom:0; border-right:1px solid #fbbf24; border-radius:3px;
 background:#854d0e; color:white; overflow:hidden; padding:4px; white-space:nowrap; text-overflow:ellipsis;
 box-sizing:border-box}
.vs-thumbnail {position:absolute; inset:0; width:100%; height:100%; object-fit:contain;
 object-position:left center; pointer-events:none}
.vs-clip.has-thumbnail .vs-label {position:absolute; bottom:0; left:0; right:0; background:#0f172aaa;
 font-size:11px; text-shadow:0 1px 2px #000}
.vs-clip.has-thumbnail .vs-handle {position:absolute; top:0}
.vs-clip.has-thumbnail .vs-handle[data-edge="left"] {left:0}
.vs-clip.has-thumbnail .vs-handle[data-edge="right"] {right:0}
.vs-wave {position:absolute; inset:3px 0; width:100%; height:calc(100% - 6px);
 color:#dcfce7; opacity:.72; pointer-events:none}
.music .vs-wave {color:#f3e8ff}
.vs-clip .vs-label, .vs-handle {position:relative; z-index:1}
.vs-clip.audio .vs-label, .vs-clip.music .vs-label {text-shadow:0 1px 3px #111827;
 align-self:flex-start; font-size:11px}
.vs-audio-limit {display:none; position:absolute; top:0; height:56px; width:2px; background:#facc15;
 z-index:7; pointer-events:none}
.vs-audio-limit span {position:absolute; top:0; left:3px; white-space:nowrap; background:#422006;
 color:#fef08a; font-size:11px; padding:1px 4px; border-radius:3px}
.vs-range-mark {position:absolute; top:0; bottom:0; width:2px; background:#22d3ee;
 pointer-events:none; z-index:4}
.vs-range-mark span {position:absolute; top:0; left:2px; background:#155e75; color:white;
 font-size:10px; white-space:nowrap; padding:1px 3px}
.vs-range-mark.end {background:#fb923c}
.vs-range-mark.end span {background:#9a3412; left:auto; right:2px}
.vs-pair-line {position:absolute; pointer-events:none; z-index:5; overflow:visible; color:#38bdf8;
 filter:drop-shadow(0 1px 2px #0f172a)}
.vs-pair-line.pair-subtitle, .vs-link.pair-subtitle {color:#fbbf24}
.vs-pair-line.pair-video, .vs-link.pair-video {color:#2dd4bf}
.vs-pair-line path {fill:none; stroke:currentColor; stroke-width:2}
.vs-pair-line circle {fill:currentColor; stroke:#0f172a; stroke-width:1}
.vs-pair-line.off path {stroke-dasharray:3 3}
.vs-pair-line.off, .vs-link.off {opacity:.65}
.vs-link {position:absolute; width:20px; height:20px; padding:1px; border:1px solid currentColor;
 border-radius:50%; background:#172033; color:#38bdf8; cursor:pointer; z-index:7; display:flex; align-items:center}
.vs-link:focus-visible {outline:2px solid #fbbf24}
.vs-link svg {width:16px; height:16px}
.vs-block-link {position:absolute; top:77px; width:20px; height:20px; padding:2px; z-index:6;
 border:1px solid #94a3b8; border-radius:50%; background:#334155; color:white; cursor:pointer}
.vs-block-link.off {background:#475569}
.vs-dissolve-boundary {position:absolute; top:28px; width:17px; height:17px; z-index:6;
 border:1px solid #94a3b8; border-radius:50%; padding:0; line-height:14px; cursor:pointer;
 background:#155e75; color:#ecfeff; font-size:12px}
.vs-dissolve-boundary.off {background:#475569; color:#cbd5e1}
.vs-dissolve-boundary:focus-visible {outline:2px solid #fbbf24}

.vs-block-link svg {width:14px; height:14px}
.vs-boundary {position:absolute; top:28px; height:116px; width:2px; background:#fbbf24;
 pointer-events:none; z-index:3}
.vs-snap-guide {position:absolute; top:0; bottom:0; width:2px; background:#22d3ee;
 box-shadow:0 0 5px #22d3ee; pointer-events:none; z-index:7; display:none}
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
 if (window.videoStudioTips) return;
 window.videoStudioTips = true;
 let timer=null, tip=null, active=null;
 const hide=() => { clearTimeout(timer); tip?.remove(); tip=null; active=null; };
 const show=el => {
   if (active===el) return;
   hide(); active=el;
   timer=setTimeout(() => {
     if (!el.isConnected) { hide(); return; }
     tip=document.createElement('div'); tip.className='vs-tip'; tip.setAttribute('role','tooltip');
     tip.textContent=el.dataset.tip; document.body.appendChild(tip);
     const r=el.getBoundingClientRect();
     tip.style.left=Math.max(4,Math.min(innerWidth-tip.offsetWidth-4,r.left+(r.width-tip.offsetWidth)/2))+'px';
     tip.style.top=Math.max(4,r.bottom+5+tip.offsetHeight<innerHeight ? r.bottom+5 : r.top-tip.offsetHeight-5)+'px';
   },250);
 };
 for (const event of ['pointerover','focusin']) document.addEventListener(event,e => {
   const el=e.target.closest('[data-tip]'); if (el) show(el);
 });
 for (const event of ['pointerout','focusout']) document.addEventListener(event,e => {
   if (active && !active.contains(e.relatedTarget)) hide();
 });
 document.addEventListener('scroll',hide,true);
 document.addEventListener('click',hide,true);
})();
</script>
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
 function pairGeometry(a, b, y1, y2, scale) {
   const anchor=c=>__TRACK_WIDTH__+c.start*scale+Math.min(28,(c.end-c.start)*scale/2);
   const x1=anchor(a), x2=anchor(b);
   const left=Math.min(x1,x2)-3, width=Math.abs(x1-x2)+6, height=y2-y1+6;
   return {left, width, height, x1:x1-left, x2:x2-left, button:(x1+x2)/2-10,
     path:'M'+(x1-left)+' 3 V'+height/2+' H'+(x2-left)+' V'+(height-3)};
 }
 function draw(canvas, positions) {
   const scale = +canvas.dataset.scale / 30;
   const byId = new Map(positions.map(c=>[c.id,c]));
   for (const el of clips(canvas)) {
     const c=byId.get(el.dataset.id);
     el.style.left=c.start*scale+'px';
     el.style.width=(c.end-c.start)*scale+'px';
     const wave=el.querySelector('.vs-wave');
     const offset=c.offset || 0;
     const active=gesture && ['left','right'].includes(gesture.mode) &&
       (c.end-c.start!==(Number(el.dataset.end)-Number(el.dataset.start)) || offset!==+el.dataset.offset);
     if (wave) {
       wave.setAttribute('viewBox', offset+' 0 '+Math.max(1,c.end-c.start)+' 32');
       const guide=canvas.querySelector('.vs-audio-limit[data-id="'+CSS.escape(c.id)+'"]');
       if (guide) {
         guide.style.left=(c.start + Math.max(0,+wave.dataset.duration-offset))*scale+'px';
         guide.style.display=active ? 'block' : 'none';
       }
     }
     for (const cue of el.querySelectorAll('.vs-caption')) {
       const start=Math.max(+cue.dataset.start,offset);
       const end=Math.min(+cue.dataset.end,offset+c.end-c.start);
       cue.style.display=end>start ? 'block' : 'none';
       cue.style.left=(start-offset)*scale+'px';
       cue.style.width=Math.max(0,end-start)*scale+'px';
     }
   }
   for (const el of canvas.querySelectorAll('.vs-pair-line, .vs-link')) {
     const a=byId.get(el.dataset.source), b=byId.get(el.dataset.target);
     if (!a || !b) continue;
     const y1=+el.dataset.y1, y2=+el.dataset.y2;
     const g=pairGeometry(a,b,y1,y2,scale);
     if (el.classList.contains('vs-link')) {
       el.style.left=g.button+'px';
       continue;
     }
     el.style.left=g.left+'px';
     el.style.width=g.width+'px';
     el.setAttribute('viewBox','0 0 '+g.width+' '+g.height);
     el.querySelector('path').setAttribute('d',g.path);
     const circles=el.querySelectorAll('circle');
     circles[0].setAttribute('cx',g.x1);
     circles[1].setAttribute('cx',g.x2);
   }
   for (const el of canvas.querySelectorAll('.vs-dissolve-boundary')) {
     const a=byId.get(el.dataset.left), b=byId.get(el.dataset.right);
     el.style.display=a && b && a.end===b.start ? '' : 'none';
     if (b) el.style.left=__TRACK_WIDTH__+b.start*scale-8+'px';
   }
   for (const el of canvas.querySelectorAll('.vs-block-link, .vs-boundary')) {
     const starts=positions.filter(c=>c.scene===el.dataset.right && ['image','audio'].includes(c.kind)).map(c=>c.start);
     if (starts.length) el.style.left=__TRACK_WIDTH__+Math.min(...starts)*scale-(el.matches('.vs-block-link') ? 10 : 1)+'px';
   }
 }
 const clips = canvas => [...canvas.querySelectorAll('.vs-clip')];
 const selected = canvas => clips(canvas).filter(el => el.classList.contains('selected'));
 const withLinks = (canvas, elements) => {
   const ids=window.videoStudioRipple.linkedIds(layout(canvas),elements.map(el=>el.dataset.id),false);
   return clips(canvas).filter(el=>ids.has(el.dataset.id));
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
 const frameAt = (canvas, x) => Math.max(0, Math.min(Math.floor((canvas.clientWidth-__TRACK_WIDTH__)*30 / +canvas.dataset.scale),
   Math.round((x-__TRACK_WIDTH__) * 30 / +canvas.dataset.scale)));
 let captureHover = null;
 window.videoStudioCapturePosition = () => {
   const canvas = document.querySelector('.vs-canvas[data-upload-token]');
   if (!canvas) return null;
   const frame = captureHover?.token === canvas.dataset.uploadToken ? captureHover.frame :
     frameAt(canvas, parseFloat(canvas.querySelector('.vs-playhead').style.left) || __TRACK_WIDTH__);
   return {frame, token:canvas.dataset.uploadToken, url:canvas.dataset.uploadUrl};
 };
 const sendImage = async (canvas, file, frame, video=false) => {
   if (!file || !canvas.dataset.uploadUrl || !canvas.dataset.uploadToken) {
     emitEvent('vs_drop_error', {message:'No está disponible la carga de esta sesión'}); return;
   }
   const ext = file.name.split('.').at(-1).toLowerCase();
   const form = new FormData();
   form.append('file', new File([file], (video ? 'vsvideo-' : 'vsdrop-')+
     canvas.dataset.uploadToken+'-'+frame+'.'+ext, {type:file.type}));
   try {
     const response = await fetch((window.path_prefix || '') + canvas.dataset.uploadUrl, {method:'POST', body:form});
     if (!response.ok) throw Error('HTTP '+response.status);
   } catch (error) {
     emitEvent('vs_drop_error', {message:'No se pudo enviar el archivo: '+error.message});
   }
 };
 document.addEventListener('dragover', e => {
   const track = e.target.closest('.vs-track[data-kind="image"]');
   if (!track || !e.dataTransfer?.types.includes('Files')) return;
   e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; track.classList.add('drop-target');
 });
 document.addEventListener('dragleave', e => {
   const track = e.target.closest('.vs-track[data-kind="image"]');
   if (track && !track.contains(e.relatedTarget)) track.classList.remove('drop-target');
 });
 document.addEventListener('drop', e => {
   const track = e.target.closest('.vs-track[data-kind="image"]');
   if (!track || !e.dataTransfer?.files.length) return;
   e.preventDefault(); track.classList.remove('drop-target');
   const canvas = track.closest('.vs-canvas');
   if (e.dataTransfer.files.length !== 1) { emitEvent('vs_drop_error', {message:'Arrastra un solo archivo por operación'}); return; }
   const file = e.dataTransfer.files[0];
   const image = /\.(png|jpe?g|webp)$/i.test(file.name);
   sendImage(canvas, file, frameAt(canvas, position(canvas, e).x), !image);
 });
 const marker = (canvas, frame, commit = true) => {
   canvas.querySelector('.vs-playhead').style.left = (__TRACK_WIDTH__ + frame * +canvas.dataset.scale / 30)+'px';
   const stamp = window.videoStudioLive?.seek(frame, true);
   if (commit) emitEvent('vs_mark', {...stamp, frame});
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
 function updatePointer(e) {
   const canvas = gesture?.canvas || e.target.closest('.vs-canvas');
   if (!canvas) return;
   const p = position(canvas, e);
   if (e.target.closest('.vs-track[data-kind="image"]') && p.x >= __TRACK_WIDTH__)
     captureHover = {token:canvas.dataset.uploadToken, frame:frameAt(canvas, p.x)};
   const hover = canvas.querySelector('.vs-hover');
   hover.style.left = (__TRACK_WIDTH__ + frameAt(canvas, p.x) * +canvas.dataset.scale / 30)+'px';
   hover.style.display = p.x >= __TRACK_WIDTH__ && p.x <= canvas.clientWidth ? 'block' : 'none';
   if (!gesture || gesture.pointer !== e.pointerId) return;
   const g = gesture;
   if (g.mode === 'scrub') {
     marker(canvas, frameAt(canvas, p.x), false);
     return;
   }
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
   g.requested = requested;
   const plan=window.videoStudioRipple.magneticPlan(layout(canvas),g.mode,g.items.map(i=>i.el.dataset.id),
     g.items[0].el.dataset.id,requested,+canvas.dataset.scale);
   g.delta=plan.delta;
   draw(canvas,plan.clips);
   const guide=canvas.querySelector('.vs-snap-guide');
   guide.style.display=plan.snap===null ? 'none' : 'block';
   if (plan.snap!==null) guide.style.left=(__TRACK_WIDTH__+plan.snap * +canvas.dataset.scale/30)+'px';
 }
 let scrollFrame = 0, lastPointer = null, lastScrollTime = 0;
 function scrollDuringDrag(time) {
   scrollFrame = 0;
   if (!gesture || gesture.mode !== 'move' || !gesture.moved || !lastPointer) return;
   const scroller = gesture.canvas.closest('.vs-scroll');
   if (!scroller) return;
   const bounds = scroller.getBoundingClientRect();
   const left = Math.max(0, bounds.left + __TRACK_WIDTH__), right = Math.min(window.innerWidth, bounds.right);
   const margin = Math.min(64, (right-left)/3);
   if (margin <= 0) return;
   const x = lastPointer.clientX;
   const strength = x < left+margin ? -Math.min(1,(left+margin-x)/margin) :
                    x > right-margin ? Math.min(1,(x-right+margin)/margin) : 0;
   const elapsed = lastScrollTime ? Math.min(40,time-lastScrollTime) : 16;
   lastScrollTime = time;
   if (strength) {
     const before = scroller.scrollLeft;
     scroller.scrollLeft += strength * 0.4 * elapsed;
     if (scroller.scrollLeft !== before) updatePointer(lastPointer);
   }
   scrollFrame = requestAnimationFrame(scrollDuringDrag);
 }
 document.addEventListener('pointermove', e => {
   lastPointer = {clientX:e.clientX, clientY:e.clientY, pointerId:e.pointerId};
   updatePointer(e);
   if (gesture?.mode === 'move' && gesture.moved && !scrollFrame)
     scrollFrame = requestAnimationFrame(scrollDuringDrag);
 });
 document.addEventListener('pointerdown', e => {
   const canvas = e.target.closest('.vs-canvas');
   if (!canvas || e.button !== 0 || gesture) return;
   if (e.target.closest('button, .vs-name')) return;
   const p = position(canvas,e);
   if (p.x < __TRACK_WIDTH__ || p.x > canvas.clientWidth) return;
   e.preventDefault();
   restoreFocus = false;
   canvas.focus({preventScroll:true});
   const el = e.target.closest('.vs-clip');
   let mode, items = [], base = selected(canvas);
   if (e.target.closest('.vs-ruler')) {
     mode = 'scrub';
   } else if (el) {
     if (!el.classList.contains('selected')) select(canvas, e.shiftKey ? [...base, el] : [el], el);
     else select(canvas, base, el);
     mode = e.target.dataset.edge || 'move';
     if (mode !== 'move' && selected(canvas).length > 1) {
       select(canvas, [el], el);
     }
     items = (mode === 'move' ? withLinks(canvas, selected(canvas)) : [el]).map(item => ({
       el:item, start:+item.dataset.start, end:+item.dataset.end, offset:+item.dataset.offset,
       audio:['audio','video','video_audio','subtitle','music'].some(kind=>item.classList.contains(kind))
     }));
   } else {
     mode = e.shiftKey && !e.target.closest('.vs-ruler') ? 'box' : 'empty';
     if (mode === 'empty') select(canvas, [], null);
   }
   gesture = {canvas, pointer:e.pointerId, x:p.x, y:p.y, mode, items, base, el,
              shift:e.shiftKey, moved:false, delta:0,
              previous:frameAt(canvas, parseFloat(canvas.querySelector('.vs-playhead').style.left) || __TRACK_WIDTH__)};
   if (mode === 'scrub') marker(canvas, frameAt(canvas, p.x), false);
   canvas.setPointerCapture(e.pointerId);
 });
 function finish(e, cancel) {
   if (!gesture || gesture.pointer !== e.pointerId) return;
   const g = gesture; gesture = null;
   if (scrollFrame) cancelAnimationFrame(scrollFrame);
   scrollFrame = 0; lastScrollTime = 0; lastPointer = null;
   g.canvas.querySelector('.vs-marquee').style.display = 'none';
   g.canvas.querySelector('.vs-snap-guide').style.display = 'none';
   for (const guide of g.canvas.querySelectorAll('.vs-audio-limit')) guide.style.display='none';
   if (cancel) {
     draw(g.canvas,layout(g.canvas).clips);
     if (g.mode === 'scrub') marker(g.canvas, g.previous);
     if (g.mode === 'box') select(g.canvas, g.base, g.base.at(-1));
     return;
   }
   if (g.mode === 'scrub') {
     marker(g.canvas, frameAt(g.canvas, position(g.canvas, e).x));
   } else if (g.mode === 'box') {
     select(g.canvas, selected(g.canvas), selected(g.canvas).at(-1));
   } else if (g.mode === 'move' && (g.delta || g.requested)) {
     emitEvent('vs_move', {ids:g.items.map(i => i.el.dataset.id), delta:g.delta || g.requested});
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
   const action=e.target.closest('.vs-track-action');
   if (action) {
     e.preventDefault();
     if (action.dataset.action === 'image_upload') {
       const canvas = action.closest('.vs-canvas');
       const frame = frameAt(canvas, parseFloat(canvas.querySelector('.vs-playhead').style.left) || __TRACK_WIDTH__);
       const input = canvas.querySelector('.vs-image-picker');
       input.value = '';
       input.onchange = () => sendImage(canvas, input.files[0], frame);
       input.click();
       return;
     }
     emitEvent('vs_track_action', {action:action.dataset.action});
     return;
   }
   const dissolve=e.target.closest('.vs-dissolve-boundary');
   if (dissolve) {
     e.preventDefault();
     emitEvent('vs_dissolve_boundary',{left:dissolve.dataset.left,right:dissolve.dataset.right});
     return;
   }
   const boundary=e.target.closest('.vs-block-link');
   if (boundary) {
     e.preventDefault();
     emitEvent('vs_block_link',{left:boundary.dataset.left,right:boundary.dataset.right});
     return;
   }
   const link = e.target.closest('.vs-link');
   if (link) {
     e.preventDefault();
     if (link.dataset.pair==='subtitle') emitEvent('vs_subtitle_link',{id:link.dataset.clip});
     else emitEvent('vs_link', {scene:link.dataset.scene});
   }
 });
 document.addEventListener('keydown', e => {
   if (e.target.closest('input, textarea, [contenteditable="true"], .q-field')) return;
   if ((e.ctrlKey || e.metaKey) && !e.altKey) {
     const key = e.key.toLowerCase();
     const direction = key === 'y' || (key === 'z' && e.shiftKey) ? 'redo' : key === 'z' ? 'undo' : null;
     if (direction && document.querySelector('.vs-history')) {
       e.preventDefault();
       emitEvent('vs_history', {direction});
       return;
     }
   }
   const canvas = e.target.closest('.vs-canvas');
   if (canvas && !gesture && e.key.toLowerCase() === 's' && !e.ctrlKey && !e.metaKey) {
     e.preventDefault();
     emitEvent('vs_split', {ids:selected(canvas).map(el=>el.dataset.id)});
     return;
   }
   if (canvas && !gesture && ['Delete','Backspace'].includes(e.key)) {
     const items = selected(canvas);
     if (items.length) {
       e.preventDefault();
       restoreFocus = true;
       emitEvent('vs_delete', {ids:items.map(el=>el.dataset.id)});
     }
     return;
   }
   if (!canvas || gesture || !['ArrowLeft','ArrowRight'].includes(e.key)) return;
   const items = selected(canvas);
   if (!items.length) return;
   e.preventDefault();
   restoreFocus = true;
   emitEvent('vs_move', {ids:withLinks(canvas, items).map(el => el.dataset.id), delta:e.key === 'ArrowLeft' ? -1 : 1});
 });
})();
</script>
""".replace("__RIPPLE_SCRIPT__", Path(__file__).with_name("timeline_ripple.js").read_text(encoding="utf-8")).replace("__TRACK_WIDTH__", str(TRACK_HEADER_WIDTH))


def link_geometry(source, target, y1, y2, scale):
    """Conecta puntos interiores de dos clips en las filas fijas del editor."""
    def anchor(clip):
        return TRACK_HEADER_WIDTH + clip.start * scale / FPS + min(28, (clip.end - clip.start) * scale / FPS / 2)

    a, b = anchor(source), anchor(target)
    left = min(a, b) - 3
    width = abs(a - b) + 6
    height = y2 - y1 + 6
    middle = height / 2
    path = f"M{a - left:g} 3 V{middle:g} H{b - left:g} V{height - 3:g}"
    return left, y1 - 3, width, height, path, a - left, b - left, (a + b) / 2


def timeline_links(clips, scenes, subtitle_ids):
    """Resuelve parejas por identidad de escena y de voz, incluso si están separadas."""
    visuals = {}
    for clip in clips:
        if clip.kind in ("image", "video"):
            visuals.setdefault(clip.scene_id, []).append(clip)
    sounds = {}
    for clip in clips:
        if clip.kind in ("audio", "video_audio"):
            sounds.setdefault(clip.scene_id, []).append(clip)
    pairs = set()
    distance = lambda a, b: (abs(a.offset - b.offset), abs(a.start - b.start))
    for scene, group in visuals.items():
        related = sounds.get(scene, [])
        if not related:
            continue
        # Cada visual tiene un control aunque una voz abarque varios fragmentos.
        matches = [(visual, min(related, key=lambda sound: distance(visual, sound))) for visual in group]
        matched = {sound.id for _, sound in matches}
        matches.extend((min(group, key=lambda visual: distance(visual, sound)), sound)
                       for sound in related if sound.id not in matched)
        for visual, clip in matches:
            if (visual.id, clip.id) in pairs:
                continue
            pairs.add((visual.id, clip.id))
            yield visual_sound_link(visual, clip, scenes)
    by_id = {clip.id: clip for clip in clips}
    for clip in clips:
        subtitle = by_id.get("subtitle:" + clip.id)
        if clip.kind == "audio" and clip.scene_id in subtitle_ids and subtitle:
            linked = clip.subtitle_linked
            title = "Romper enlace con los subtítulos" if linked else "Enlazar voz y subtítulos"
            yield clip, subtitle, "subtitle", linked, title, 188, 214


def visual_sound_link(visual, clip, scenes):
    linked = scenes[clip.scene_id].linked
    pair = "image" if clip.kind == "audio" else "video"
    title = "Romper enlace con la voz" if linked else "Enlazar imagen y voz"
    if pair == "video":
        title = "Romper enlace con el audio del vídeo" if linked else "Enlazar vídeo y su audio"
    return visual, clip, pair, linked, title, 72, 156 if pair == "image" else 96


def timeline_html(project, selected, scale=70, generating=None, selected_ids=(), root=None, ffmpeg="ffmpeg",
                  controls=True, image_url=None, upload_token="", upload_url=""):
    from video_studio.narration import narration_status
    from video_studio.ripple import block_spans, neighboring_blocks
    from video_studio.project import asset_path
    from video_studio.waveform import waveform, svg_wave
    from video_studio.subtitles import scene_cues
    import hashlib
    clips = editor_clips(project)
    seconds = max(10, ceil(max((c.end for c in clips), default=0) / FPS) + 2,
                  ceil(project.playhead_frame / FPS) + 2)
    width = seconds * scale
    labels = {scene.id: scene.script for scene in project.scenes}
    numbers = {scene.id: index for index, scene in enumerate(project.scenes, 1)}
    statuses = {scene.id: "Generando" if scene.id == generating else
                narration_status(scene, project.narration_defaults, project.pronunciations) for scene in project.scenes}
    audio_ids = {scene.id for scene in project.scenes if scene.audio}
    subtitle_ids = {scene.id for scene in project.scenes if scene.audio and scene.script.strip()}
    scenes = {scene.id: scene for scene in project.scenes}
    layout = {
        "clips": [{"id": c.id, "scene": c.scene_id, "kind": c.kind, "start": c.start, "end": c.end,
                   "offset": c.offset, "visible": ((c.kind != "audio" or c.scene_id in audio_ids) and
                                                    (c.kind != "subtitle" or c.scene_id in subtitle_ids)),
                   "vertical": c.kind in ("image", "audio", "video", "video_audio") and scenes[c.scene_id].linked,
                   "voice": c.id.removeprefix("subtitle:") if c.kind == "subtitle" else None,
                   "subtitleLinked": c.subtitle_linked} for c in clips],
        "links": project.block_links,
    }
    layout_json = escape(json.dumps(layout, separators=(",", ":")), quote=True)
    out = [f'<div class="vs-scroll"><div class="vs-canvas" tabindex="0" data-header-width="{TRACK_HEADER_WIDTH}" data-scale="{scale}" '
           f'data-upload-token="{escape(upload_token, quote=True)}" '
           f'data-upload-url="{escape(upload_url, quote=True)}" '
           f'data-width="{width}" data-max-frame="{seconds * FPS}" data-layout="{layout_json}" '
           f'style="width:{width + TRACK_HEADER_WIDTH}px;--vs-scale:{scale}px">',
           f'<input type="file" class="vs-image-picker" accept=".png,.jpg,.jpeg,.webp" hidden>'
           f'<div class="vs-ruler" style="width:{width}px">']
    tick = max(1, ceil(55 / scale))
    out.extend(f'<span class="vs-tick" style="left:{s * scale}px">{s}s</span>' for s in range(0, seconds, tick))
    out.append('</div>')
    for kind, name in (("image", "Visual"), ("video_audio", "Audio vídeo"), ("audio", "Voz"), ("subtitle", "Subtítulos"), ("music", "Música")):
        actions = []
        if kind == "image":
            actions = [("image_upload", "add_photo_alternate", "Añadir imagen en el cursor")]
        elif kind == "video_audio":
            actions = [("video_audio_toggle", "visibility" if project.video_enabled else "visibility_off", "Activar o desactivar audio de vídeo"),
                       ("video_audio_volume", "volume_up", "Volumen de audio de vídeo")]
        elif kind == "audio":
            actions = [("voice_volume", "volume_up", "Volumen de voz")]
        elif kind == "subtitle":
            toggle = ("subtitles_toggle", "visibility" if project.subtitles_enabled else "visibility_off",
                      "Desactivar subtítulos" if project.subtitles_enabled else "Activar subtítulos")
            actions = [toggle, ("subtitles", "tune", "Editar subtítulos y estilo")]
        elif kind == "music":
            toggle = ("music_toggle", "visibility" if project.music_enabled else "visibility_off",
                      "Desactivar música" if project.music_enabled else "Activar música")
            actions = [toggle, ("music_volume", "volume_up", "Volumen de música"),
                       ("music", "library_music", "Añadir música")]
        if not controls:
            actions = []
        buttons = "".join(
            f'<button type="button" class="vs-track-action" style="grid-column:{4 - len(actions) + index}" data-action="{action}" '
            f'data-tip="{label}" aria-label="{label}"><i class="material-icons" aria-hidden="true">{icon}</i></button>'
            for index, (action, icon, label) in enumerate(actions))
        out.append(f'<div class="vs-track-row"><div class="vs-name"><span class="vs-track-name">{name}</span>'
                   f'<div class="vs-track-actions">{buttons}</div></div>'
                   f'<div class="vs-track" data-kind="{kind}" style="width:{width}px">')
        for clip in clips:
            if (not (clip.kind == kind or kind == "image" and clip.kind == "video") or (kind == "audio" and clip.scene_id not in audio_ids)
                    or (kind == "subtitle" and clip.scene_id not in subtitle_ids)):
                continue
            css = " selected" if clip.id in selected_ids else ""
            if kind == "music":
                label = escape(project.music.get("title", "Música de fondo"), quote=True)
                if not project.music_enabled:
                    css += " off"
            elif clip.kind == "video":
                label = escape(f"Vídeo · {numbers[clip.scene_id]}", quote=True)
            elif kind == "video_audio":
                label = escape(f"Audio vídeo · {numbers[clip.scene_id]}", quote=True)
                if not project.video_enabled or not project.video_audio_controls.get(clip.id, {}).get("enabled", True):
                    css += " off"
            elif kind == "subtitle":
                label = escape(f"Subtítulos · Bloque {numbers[clip.scene_id]}", quote=True)
                if not project.subtitles_enabled:
                    css += " off"
            else:
                label = (escape(f"Cortinilla · Bloque {numbers[clip.scene_id]}", quote=True)
                         if scenes[clip.scene_id].visual_only else
                         escape(f"Bloque {numbers[clip.scene_id]} · {statuses[clip.scene_id]} · {labels.get(clip.scene_id, '')}", quote=True))
            wave = ""
            thumbnail = ""
            captions = ""
            if kind == "subtitle" and statuses[clip.scene_id] == "Lista":
                for cue in scene_cues(scenes[clip.scene_id], project.clips or []):
                    start = max(cue.start, clip.offset)
                    end = min(cue.end, clip.offset + clip.end - clip.start)
                    text = escape(cue.text, quote=True)
                    captions += (f'<span class="vs-caption" data-vs-user data-start="{cue.start}" data-end="{cue.end}" title="{text}" '
                                 f'style="display:{"block" if end > start else "none"};'
                                 f'left:{(start - clip.offset) * scale / FPS}px;'
                                 f'width:{max(0, end - start) * scale / FPS}px">{text}</span>')
            if root and image_url and kind == "image" and scenes[clip.scene_id].image:
                try:
                    path = asset_path(root, scenes[clip.scene_id].image)
                    if path.is_file():
                        url = escape(image_url(path), quote=True)
                        thumbnail = f'<img class="vs-thumbnail" src="{url}" alt="" loading="lazy">'
                except (OSError, ValueError):
                    pass
            if root and image_url and clip.kind == "video" and scenes[clip.scene_id].video:
                from video_studio.video_thumbnails import video_thumbnail
                try:
                    path = video_thumbnail(root, scenes[clip.scene_id].video, clip.offset, ffmpeg)
                    if path:
                        url = escape(image_url(path), quote=True)
                        thumbnail = f'<img class="vs-thumbnail" src="{url}" alt="" loading="lazy">'
                except (OSError, ValueError):
                    pass
            data = None
            if root and kind in ("audio", "music", "video_audio"):
                ref = (project.music.get("file") if kind == "music" else scenes[clip.scene_id].video if kind == "video_audio" and scenes[clip.scene_id].video_has_audio else scenes[clip.scene_id].audio if kind == "audio" else None)
                if ref:
                    try:
                        data = waveform(asset_path(root, ref), ffmpeg)
                    except (OSError, ValueError):
                        pass
                wave = svg_wave(data, hashlib.sha256(clip.id.encode()).hexdigest(),
                                clip.offset, clip.end - clip.start, repeat=kind == "music")
            if thumbnail:
                css += " has-thumbnail"
            user_label = ' data-vs-user' if kind == "music" else ''
            out.append(f'<div class="vs-clip {clip.kind}{css}"{user_label} data-id="{escape(clip.id, quote=True)}" '
                       f'data-start="{clip.start}" data-end="{clip.end}" data-offset="{clip.offset}" '
                       f'title="{label}" style="left:{clip.start * scale / FPS}px;'
                       f'width:{(clip.end - clip.start) * scale / FPS}px">'
                       f'{wave}{thumbnail}{captions}<span class="vs-handle" data-edge="left"></span>'
                       f'<span class="vs-label">{"" if captions else label}</span>'
                       '<span class="vs-handle" data-edge="right"></span></div>')
            if data:
                limit = clip.start + max(0, data[0] - clip.offset)
                text = "Fin del audio" if kind == "audio" else "Fin del audio original"
                out.append(f'<div class="vs-audio-limit" data-id="{escape(clip.id, quote=True)}" '
                           f'style="left:{limit * scale / FPS}px"><span>{text}</span></div>')
        out.append('</div></div>')
    for source, target, pair, linked, title, y1, y2 in timeline_links(clips, scenes, subtitle_ids):
        left, top, width, height, path, ax, bx, center = link_geometry(source, target, y1, y2, scale)
        state = "" if linked else " off"
        src, dst = escape(source.id, quote=True), escape(target.id, quote=True)
        names = {"image": "Visual y voz", "video": "Vídeo y su audio", "subtitle": "Voz y subtítulos"}
        tip = escape(f"{names[pair]} · {title}", quote=True)
        out.append(f'<svg class="vs-pair-line pair-{pair}{state}" aria-hidden="true" '
                   f'data-source="{src}" data-target="{dst}" data-y1="{y1}" data-y2="{y2}" '
                   f'style="left:{left:g}px;top:{top:g}px;width:{width:g}px;height:{height:g}px" '
                   f'viewBox="0 0 {width:g} {height:g}"><path d="{path}"/>'
                   f'<circle cx="{ax:g}" cy="3" r="3"/><circle cx="{bx:g}" cy="{height - 3:g}" r="3"/></svg>')
        icon = ('<path d="M10 6l2-2a3 3 0 0 1 4 4l-2 2M8 10l-2 2a3 3 0 0 0 4 4l2-2M7 13l6-6"/>'
                + ('' if linked else '<path d="M3 3l14 14"/>'))
        out.append(f'<button type="button" class="vs-link pair-{pair}{state}" '
                   f'data-pair="{pair}" data-clip="{src}" data-source="{src}" data-target="{dst}" '
                   f'data-scene="{escape(source.scene_id, quote=True)}" title="{title}" data-tip="{tip}" '
                   f'aria-label="{tip}" aria-pressed="{str(linked).lower()}" '
                   f'style="left:{center - 10:g}px;top:{(y1 + y2) / 2 - 10:g}px">'
                   f'<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" '
                   f'stroke-linecap="round">{icon}</svg></button>')
    if controls:
        from video_studio.video_clips import visual_boundaries, dissolve_enabled
        for left, right in visual_boundaries(project):
            enabled = dissolve_enabled(project, left, right)
            label = "Desactivar disolución" if enabled else "Activar disolución"
            x = TRACK_HEADER_WIDTH + right.start * scale / FPS
            out.append(f'<button type="button" class="vs-dissolve-boundary{"" if enabled else " off"}" '
                       f'data-left="{escape(left.id, quote=True)}" data-right="{escape(right.id, quote=True)}" '
                       f'data-tip="{label}" aria-label="{label}" aria-pressed="{str(enabled).lower()}" '
                       f'style="left:{x - 8}px">◆</button>')
    spans = block_spans(project)
    for left, right in neighboring_blocks(project):
        linked = [left, right] in (project.block_links or [])
        x = TRACK_HEADER_WIDTH + spans[right][0] * scale / FPS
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
    from video_studio.video_range import current_bounds
    start, end = current_bounds(project)
    if end > start:
        for frame, label, css in ((start, "Inicio", "start"), (end, "Fin", "end")):
            out.append(f'<div class="vs-range-mark {css}" style="left:{TRACK_HEADER_WIDTH + frame * scale / FPS}px">'
                       f'<span>{label}</span></div>')
    out.append(f'<div class="vs-hover"></div><div class="vs-snap-guide"></div><div class="vs-playhead" '
               f'style="left:{TRACK_HEADER_WIDTH + project.playhead_frame * scale / FPS}px"></div>'
               '<div class="vs-marquee"></div></div></div>')
    return "".join(out)
