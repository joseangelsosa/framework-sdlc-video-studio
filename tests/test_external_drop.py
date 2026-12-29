import json
import re
import shutil
import subprocess
import unittest

from video_studio.project import Project
from video_studio.timeline_view import STYLE_AND_SCRIPT, timeline_html


class ExternalDropTests(unittest.TestCase):
    def test_canvas_exposes_session_upload_url(self):
        html = timeline_html(Project("Prueba", clips=[]), None, upload_token="abc",
                             upload_url="/upload/session")
        self.assertIn('data-upload-url="/upload/session"', html)
        self.assertIn('data-upload-token="abc"', html)

    @unittest.skipUnless(shutil.which("node"), "Node no disponible")
    def test_drop_sends_image_and_video_and_reports_transport_errors(self):
        script = re.findall(r"<script>(.*?)</script>", STYLE_AND_SCRIPT, re.S)[-1]
        harness = r"""
const source = JSON.parse(require('fs').readFileSync(0,'utf8'));
global.MutationObserver = class {observe(){}};
global.window = {path_prefix:'/prefix'};
const handlers = {}, events = [], requests = [];
global.document = {addEventListener:(name,fn)=>{(handlers[name] ||= []).push(fn)}};
global.emitEvent = (name,args)=>events.push([name,args]);
global.fetch = async (url,options)=>{
  const file=options.body.get('file');
  requests.push([url,file.name,await file.text()]);
  return {ok:true};
};
eval(source);
const canvas={dataset:{uploadToken:'abc',uploadUrl:'/upload'},clientWidth:880,
  getBoundingClientRect:()=>({x:-80,y:0,left:-80,top:0})};
canvas.dataset.scale='70';
const track={closest:()=>canvas,classList:{remove:()=>{}}};
const target={closest:()=>track};
function drop(file) {
  for (const fn of handlers.drop) fn({target,clientX:170,clientY:0,preventDefault:()=>{},
    dataTransfer:{files:[file]}});
}
(async()=>{
  drop(new File(['image'],'photo.png',{type:'image/png'}));
  drop(new File(['video'],'movie.mp4',{type:'video/mp4'}));
  await new Promise(resolve=>setTimeout(resolve,30));
  global.fetch=async()=>({ok:false,status:503});
  drop(new File(['x'],'bad.png'));
  await new Promise(resolve=>setTimeout(resolve,30));
  console.log(JSON.stringify({requests,events}));
})().catch(e=>{console.error(e);process.exit(1)});
"""
        result = subprocess.run(["node", "-e", harness], input=json.dumps(script), text=True,
                                capture_output=True, check=True)
        data = json.loads(result.stdout)
        self.assertEqual(data["requests"], [
            ["/prefix/upload", "vsdrop-abc-30.png", "image"],
            ["/prefix/upload", "vsvideo-abc-30.mp4", "video"]])
        self.assertEqual(data["events"][0][0], "vs_drop_error")
        self.assertIn("503", data["events"][0][1]["message"])
