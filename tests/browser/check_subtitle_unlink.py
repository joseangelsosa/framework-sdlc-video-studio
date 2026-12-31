"""Prueba de posición independiente en Chrome con un servidor local aislado."""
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
        action("new",title="Posición independiente")
        state=action("block")
        image=next(c for c in state["clips"] if c["type"]=="image")
        action("settings",panel="clip",values={"clipId":image["id"],"script":"Una frase completa aquí"})
        import io, wave
        audio=io.BytesIO()
        with wave.open(audio,"wb") as w:
            w.setparams((1,2,24000,0,"NONE","not compressed"))
            w.writeframes(b"\0\0"*120000)
        from urllib.parse import urlencode
        req=urllib.request.Request(base+"/api/upload?"+urlencode({"kind":"audio","filename":"voz.wav","scene":image["group"]}),
            data=audio.getvalue(),headers={"X-Video-Studio":"1"},method="POST")
        with urllib.request.urlopen(req,timeout=30) as r: state=json.load(r)
        sub=next(c for c in state["clips"] if c["type"]=="subtitle")
        action("zoom",scale=42)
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
            async def mouse(kind,x,y,button="none",modifiers=0):
                await call("Input.dispatchMouseEvent",{"type":kind,"x":x,"y":y,"button":button,
                    "buttons":1 if button=="left" and kind!="mouseReleased" else 0,"clickCount":1,"modifiers":modifiers})
            async def point(selector):
                return await js("""(()=>{const e=document.querySelector(%s),r=e.getBoundingClientRect();
                    return {x:r.x+r.width/2,y:r.y+r.height/2,hit:e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}})()""" % json.dumps(selector))
            async def click(selector):
                p=await point(selector)
                assert p["hit"], (selector,p)
                await mouse("mousePressed",p["x"],p["y"],"left")
                await mouse("mouseReleased",p["x"],p["y"],"left")
            await call("Page.enable")
            await call("Page.navigate",{"url":base})
            for _ in range(100):
                if await js("document.querySelectorAll('.cue-clip').length")==1: break
                await asyncio.sleep(.2)
            else: raise RuntimeError("No aparece la frase")
            await click('.pair-btn[data-target^="subtitle:"]')
            await asyncio.sleep(.2)
            unlinked=request(base+"/api/state")
            assert next(c for c in unlinked["clips"] if c["type"]=="subtitle")["subLinked"] is False
            p=await point('.cue-clip .clip-name')
            assert p["hit"],p
            before=request(base+"/api/state")
            voice=next(c for c in before["clips"] if c["type"]=="voice")
            await mouse("mousePressed",p["x"],p["y"],"left")
            await mouse("mouseMoved",p["x"]+84,p["y"],"left")
            await mouse("mouseReleased",p["x"]+84,p["y"],"left")
            await asyncio.sleep(.3)
            after=request(base+"/api/state")
            v=next(c for c in after["clips"] if c["id"]==voice["id"])
            assert (v["start"],v["end"])==(voice["start"],voice["end"]),(v,voice)
            assert after["subtitleDisplay"][0]["start"]>before["subtitleDisplay"][0]["start"],after["subtitleDisplay"]
            assert after["subtitleDisplay"][0]["text"]=="Una frase completa aquí"
            assert after["bounds"][1]>voice["end"],after["bounds"]
            row=after["subtitleDisplay"][0]
            action("subtitle_split",id=sub["id"],index=0,frame=(row["start"]+row["end"])//2)
            await call("Page.navigate",{"url":base})
            for _ in range(100):
                if await js("document.querySelectorAll('.cue-clip').length")==2: break
                await asyncio.sleep(.2)
            else: raise RuntimeError("No aparecen las dos frases")
            before_group=request(base+"/api/state")["subtitleDisplay"]
            p=await point('.cue-clip[data-cue-index="0"] .clip-name')
            assert p["hit"],p
            await mouse("mousePressed",p["x"],p["y"],"left",1)
            await mouse("mouseMoved",p["x"]+42,p["y"],"left",1)
            await mouse("mouseReleased",p["x"]+42,p["y"],"left",1)
            await asyncio.sleep(.3)
            group=request(base+"/api/state")
            assert [r["start"] for r in group["subtitleDisplay"]]==[r["start"]+30 for r in before_group],group["subtitleDisplay"]
            v=next(c for c in group["clips"] if c["id"]==voice["id"])
            assert (v["start"],v["end"])==(voice["start"],voice["end"])
            print("Chrome verificó conector, movimiento individual y movimiento de grupo sin desplazar la narración")
    finally:
        for proc in (chrome,app):
            if proc:
                proc.terminate()
                try: proc.wait(timeout=8)
                except subprocess.TimeoutExpired: proc.kill();proc.wait()

asyncio.run(main())
