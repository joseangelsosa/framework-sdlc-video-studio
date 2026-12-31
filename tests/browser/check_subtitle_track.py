"""Prueba de arrastre y vista previa en Chrome con un servidor local aislado."""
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
        action("new",title="Prueba de subtítulos")
        state=action("block")
        image=next(c for c in state["clips"] if c["type"]=="image")
        action("settings",panel="clip",values={"clipId":image["id"],"script":" ".join(f"Frase {i}." for i in range(1,16))})
        state=request(base+"/api/state")
        action("resize",id=image["id"],start=0,end=9000,source=0)
        state=request(base+"/api/state")
        sub=next(c for c in state["clips"] if c["type"]=="subtitle")
        rows=[{"start":i*20,"end":i*20+10,"text":f"Frase {i+1}."} for i in range(15)]
        action("settings",panel="subtitles",values={"subSize":4.5,"subColor":"Blanco","subOpacity":68,
            "cueDrafts":{sub["id"]:rows}})
        action("zoom",scale=160)
        chrome=subprocess.Popen([os.environ.get("CHROME_EXECUTABLE","/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),"--headless=new",
            "--no-first-run","--no-default-browser-check",f"--user-data-dir={profile}",
            f"--remote-debugging-port={debug_port}","--window-size=1440,900","about:blank"],
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        pages=await asyncio.to_thread(ready,f"http://127.0.0.1:{debug_port}/json/list")
        wsurl=next(p["webSocketDebuggerUrl"] for p in pages if p["type"]=="page")
        async with websockets.connect(wsurl, max_size=10_000_000) as ws:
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
            await call("Page.enable")
            await call("Page.navigate",{"url":base})
            for _ in range(100):
                if await js("document.querySelectorAll('.cue-clip').length") == 15: break
                await asyncio.sleep(.2)
            else: raise RuntimeError("No aparecen las 15 frases")
            await js("""(()=>{const scroll=document.querySelector('#timelineScroll');
                const edge=document.querySelectorAll('.cue-clip')[14].querySelector('.trim.end');
                const r=edge.getBoundingClientRect(),s=scroll.getBoundingClientRect();
                scroll.scrollLeft+=r.x-(s.left+s.width*.65);
                edge.scrollIntoView({block:'nearest',inline:'nearest'});})()""")
            await asyncio.sleep(.2)
            box=await js("""(()=>{const e=document.querySelectorAll('.cue-clip')[14].querySelector('.trim.end'),r=e.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2}})()""")
            assert await js("""(()=>{const e=document.querySelectorAll('.cue-clip')[14].querySelector('.trim.end');
                const r=e.getBoundingClientRect();return document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===e})()""")
            for typ,x,button in [("mouseMoved",box["x"],"none"),("mousePressed",box["x"],"left"),
                                  ("mouseMoved",box["x"]-12,"left"),("mouseReleased",box["x"]-12,"left")]:
                await call("Input.dispatchMouseEvent",{"type":typ,"x":x,"y":box["y"],"button":button,"clickCount":1})
            await asyncio.sleep(.5)
            state=request(base+"/api/state")
            cues=next(iter(state["subtitles"].values()))["cues"]
            assert cues[14]["end"] < 290, cues[14]
            await js("window.StudioPanels.open('subtitles')")
            result=await js("""(()=>{const el=document.querySelector('#subtitleSampleText');return {
                count:document.querySelectorAll('[data-text-id]').length,
                font:parseFloat(getComputedStyle(el).fontSize),
                height:el.parentElement.getBoundingClientRect().height,
                bg:getComputedStyle(el).backgroundColor,
                dialog:document.querySelector('#panelDialog').open}})()""")
            assert result["count"]==15 and result["dialog"],result
            assert abs(result["font"]/result["height"]-0.045)<0.006,result
            print(json.dumps({"browser":"Chrome","drag":"passed","preview":result},ensure_ascii=False))
    finally:
        for proc in (chrome,app):
            if proc:
                proc.terminate()
                try: proc.wait(timeout=8)
                except subprocess.TimeoutExpired: proc.kill();proc.wait()

asyncio.run(main())
