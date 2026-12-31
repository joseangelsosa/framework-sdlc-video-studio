"""Prueba de unión por imán en Chrome con un servidor local aislado."""
import asyncio, json, os, socket, subprocess, tempfile, time, urllib.request
from pathlib import Path
import websockets

def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]

def request(url, data=None):
    req=urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type":"application/json","X-Video-Studio":"1"})
    with urllib.request.urlopen(req,timeout=5) as response:
        return json.load(response)

def ready(url):
    for _ in range(120):
        try: return request(url)
        except Exception: time.sleep(.25)
    raise RuntimeError("No se inició el servicio de prueba")

async def main():
    app_port,debug_port=port(),port()
    base=f"http://127.0.0.1:{app_port}"
    profile=tempfile.mkdtemp(prefix="video-studio-chrome-check-")
    config=tempfile.mkdtemp(prefix="video-studio-settings-check-")
    env={**os.environ,"VIDEO_STUDIO_PORT":str(app_port),"VIDEO_STUDIO_NO_BROWSER":"1","VIDEO_STUDIO_CONFIG_DIR":config}
    app=chrome=None
    try:
        app=subprocess.Popen([".venv/bin/python","-B","-m","video_studio.ui"],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        await asyncio.to_thread(ready,base+"/api/state")
        def action(name,**data): return request(base+"/api/action",{"name":name,"data":data})
        action("new",title="Gestos")
        state=action("block")
        image=next(c for c in state["clips"] if c["type"]=="image")
        action("settings",panel="clip",values={"clipId":image["id"],"script":"Una frase completa aquí"})
        action("zoom",scale=160)
        chrome=subprocess.Popen([os.environ.get("CHROME_EXECUTABLE","/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),"--headless=new",
            "--no-first-run","--no-default-browser-check",f"--user-data-dir={profile}",
            f"--remote-debugging-port={debug_port}","--window-size=1440,900","about:blank"],
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        pages=await asyncio.to_thread(ready,f"http://127.0.0.1:{debug_port}/json/list")
        wsurl=next(p["webSocketDebuggerUrl"] for p in pages if p["type"]=="page")
        async with websockets.connect(wsurl,max_size=10_000_000) as ws:
            seq=0
            async def call(method,params={}):
                nonlocal seq
                seq+=1; ident=seq
                await ws.send(json.dumps({"id":ident,"method":method,"params":params}))
                while True:
                    msg=json.loads(await ws.recv())
                    if msg.get("id")==ident:
                        if "error" in msg: raise RuntimeError(msg["error"])
                        return msg.get("result",{})
            async def js(expression):
                out=await call("Runtime.evaluate",{"expression":expression,"returnByValue":True,"awaitPromise":True})
                if "exceptionDetails" in out: raise RuntimeError(out["exceptionDetails"])
                return out.get("result",{}).get("value")
            async def mouse(kind,x,y,button="none"):
                await call("Input.dispatchMouseEvent",{"type":kind,"x":x,"y":y,"button":button,
                    "buttons":1 if button=="left" and kind!="mouseReleased" else 0,"clickCount":1})
            async def point(selector):
                return await js("""(()=>{const e=document.querySelector(%s),r=e.getBoundingClientRect();
                    return {x:r.x+r.width/2,y:r.y+r.height/2,hit:e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)), top:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.outerHTML.slice(0,250)}})()""" % json.dumps(selector))
            async def click(selector):
                p=await point(selector)
                assert p["hit"], (selector,p)
                await mouse("mousePressed",p["x"],p["y"],"left")
                await mouse("mouseReleased",p["x"],p["y"],"left")
            await call("Page.enable")
            await call("Page.addScriptToEvaluateOnNewDocument",{"source":"""window.audioStarts=0;
                const start=AudioBufferSourceNode.prototype.start;
                AudioBufferSourceNode.prototype.start=function(...args){window.audioStarts++;return start.apply(this,args)};
                const play=HTMLMediaElement.prototype.play;
                HTMLMediaElement.prototype.play=function(...args){window.audioStarts++;return play.apply(this,args)};"""})
            await call("Page.navigate",{"url":base})
            for _ in range(100):
                if await js("document.querySelectorAll('.cue-clip').length")==1: break
                await asyncio.sleep(.2)
            else: raise RuntimeError("No aparece la frase")
            await click('.tick[data-frame="30"]')
            await asyncio.sleep(.2)
            assert request(base+"/api/state")["head"]==30
            p=await point('.tick[data-frame="60"]')
            assert p["hit"],p
            await mouse("mousePressed",p["x"],p["y"],"left")
            await mouse("mouseMoved",p["x"]+80,p["y"],"left")
            await asyncio.sleep(.1)
            assert (await js("document.querySelector('#current').textContent")).startswith("00:02:")
            assert await js("document.querySelector('#stageSubtitle').textContent")=="Una frase completa aquí"
            await mouse("mouseReleased",p["x"]+80,p["y"],"left")
            await asyncio.sleep(.2)
            assert await js("window.audioStarts")==0
            await click('.cue-clip .clip-name')
            await click('.tick[data-frame="60"]')
            await call("Input.dispatchKeyEvent",{"type":"keyDown","key":"s","code":"KeyS","windowsVirtualKeyCode":83})
            await call("Input.dispatchKeyEvent",{"type":"keyUp","key":"s","code":"KeyS","windowsVirtualKeyCode":83})
            await asyncio.sleep(.2)
            state=request(base+"/api/state")
            assert [r["text"] for r in state["subtitleDisplay"]]==["Una frase","completa aquí"],state["subtitleDisplay"]
            await asyncio.sleep(.5)
            await click('.cue-clip[data-cue-index="0"]')
            assert await js("document.querySelectorAll('.subtitle-magnet').length")==0
            before=request(base+"/api/state")
            voice=[c for c in before["clips"] if c["type"]=="voice"]
            await click('.cue-clip[data-cue-index="1"]')
            assert await js("document.querySelectorAll('.subtitle-magnet').length")==1
            await click('.subtitle-magnet')
            await asyncio.sleep(.2)
            state=request(base+"/api/state")
            assert [r["text"] for r in state["subtitleDisplay"]]==["Una frase completa aquí"],state["subtitleDisplay"]
            assert [(r["start"],r["end"]) for r in state["subtitleDisplay"]]==[(before["subtitleDisplay"][0]["start"],before["subtitleDisplay"][1]["end"])]
            assert [c for c in state["clips"] if c["type"]=="voice"]==voice
            await click('#undo')
            await asyncio.sleep(.2)
            state=request(base+"/api/state")
            assert state["subtitleDisplay"]==before["subtitleDisplay"]
            assert await js("window.audioStarts")==0
            print("Chrome verificó imán contextual, unión sin mover voz y deshacer")
    finally:
        for proc in (chrome,app):
            if proc:
                proc.terminate()
                try: proc.wait(timeout=8)
                except subprocess.TimeoutExpired: proc.kill();proc.wait()

asyncio.run(main())
