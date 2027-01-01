"""Crea dos proyectos sintéticos de demostración en macOS con voz local."""
import argparse
import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PIL import Image, ImageDraw, ImageFont
from video_studio.project import Project, Scene
from video_studio.project_files import write_archive
from video_studio.timeline import initialize

ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = Path("/System/Library/Fonts/Supplemental")
DATA = [
    ("Atlas de mareas", "atlas-mareas", [
        ("La costa respira", "La marea cambia el paisaje de la costa a lo largo del día."),
        ("Pleamar", "En pleamar, el agua alcanza su nivel más alto en la costa."),
        ("Bajamar", "En bajamar, quedan al descubierto playas y zonas de roca."),
        ("Un ciclo continuo", "Observar el ciclo ayuda a comprender el ritmo del litoral."),
    ]),
    ("Energía solar en casa", "energia-solar", [
        ("Del sol al hogar", "Los paneles solares transforman la luz en electricidad."),
        ("Captar la luz", "Las células fotovoltaicas producen corriente continua al recibir luz."),
        ("Usar la energía", "Un inversor convierte la corriente para alimentar los equipos de casa."),
        ("Equilibrar el consumo", "La energía disponible cambia con las horas de sol y el consumo."),
    ]),
]


def font(size, serif=False, bold=False):
    name = "Georgia.ttf" if serif else ("Arial Bold.ttf" if bold else "Arial.ttf")
    return ImageFont.truetype(str(FONT_DIR / name), size)


def artwork(title, index, topic, solar):
    top, bottom = ((17, 35, 54), (39, 78, 91)) if not solar else ((30, 37, 61), (82, 65, 81))
    im = Image.new("RGB", (1600, 900))
    d = ImageDraw.Draw(im)
    for y in range(900):
        t = y / 899
        d.line((0, y, 1600, y), fill=tuple(round(a * (1-t) + b*t) for a,b in zip(top,bottom)))
    grid = (44, 66, 79) if not solar else (62, 57, 78)
    for x in range(0, 1600, 80):
        d.line((x, 0, x, 900), fill=grid, width=1)
    for y in range(0, 900, 80):
        d.line((0, y, 1600, y), fill=grid, width=1)
    accent = (108, 220, 202) if not solar else (255, 190, 110)
    pale = (221, 238, 230) if not solar else (255, 232, 199)
    cx, cy = 1155, 365
    for r in range(285, 60, -26):
        d.ellipse((cx-r,cy-r,cx+r,cy+r), outline=grid if r%3 else accent, width=2)
    if solar:
        d.ellipse((cx-72,cy-190,cx+72,cy-46), fill=accent)
        for k in range(9):
            x = 840+k*65
            d.line((x,130,x+135,345), fill=(113,84,86), width=3)
        roof = [(850,514),(1115,369),(1427,490),(1171,641)]
        d.polygon(roof, fill=(56,103,127), outline=pale, width=4)
        for n in range(1,6):
            t=n/6
            d.line((850+265*t,514-145*t,1171+256*t,641-151*t),fill=(123,182,193),width=3)
        for n in range(1,4):
            t=n/4
            d.line((850+321*t,514+127*t,1115+312*t,369+121*t),fill=(123,182,193),width=3)
        d.polygon([(850,514),(1171,641),(1171,774),(850,641)], fill=(108,87,91), outline=pale, width=3)
        d.polygon([(1171,641),(1427,490),(1427,623),(1171,774)], fill=(75,68,88), outline=pale, width=3)
    else:
        d.ellipse((cx-62,cy-176,cx+62,cy-52), fill=accent)
        colors=[(43,111,125),(37,96,113),(30,79,100),(24,63,84),(20,48,70)]
        for layer,col in enumerate(colors):
            pts=[]
            for x in range(0,1601,8):
                y=450+layer*72+27*math.sin(x/110+layer*.8+index*.5)+15*math.sin(x/240+layer)
                pts.append((x,round(y)))
            d.polygon(pts+[(1600,900),(0,900)], fill=col)
            d.line(pts, fill=accent if layer==0 else (66,133,145), width=3)
        for n in range(6):
            y=560+n*43
            pts=[(x,round(y+17*math.sin(x/125+n*.7))) for x in range(780,1601,8)]
            d.line(pts,fill=(61,122,138),width=2)
    # Editorial lettering and registration marks.
    d.rounded_rectangle((76,76,410,123),radius=22,fill=accent)
    d.text((98,84),"CUADERNO VISUAL",font=font(25,bold=True),fill=top)
    d.text((76,178),f"{index+1:02d} / 04",font=font(27,bold=True),fill=accent)
    words=topic.split()
    lines=[" ".join(words[:2])," ".join(words[2:])] if len(topic)>15 else [topic]
    for n,line in enumerate(lines):
        d.text((72,229+n*85),line,font=font(69,serif=True),fill=pale)
    d.text((78,790),title.upper(),font=font(26,bold=True),fill=pale)
    d.line((78,839,430,839),fill=accent,width=3)
    d.text((1440,810),"VS",font=font(32,bold=True),fill=accent)
    return im


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        for title, slug, scenes in DATA:
            root=Path(temp)/slug
            root.mkdir()
            project=Project(title)
            for i,(topic,script) in enumerate(scenes):
                scene=Scene(id=f"B{i+1:03}",script=script)
                project.scenes.append(scene)
                image=artwork(title,i,topic,slug=="energia-solar")
                image_path=root/f"{i+1}.png"
                image.save(image_path,optimize=True)
                assets=root/"assets"
                assets.mkdir(exist_ok=True)
                stem=f"{i+1:02d}-"+topic.lower().replace(" ","-")
                image_name=stem+".png"
                (assets/image_name).write_bytes(image_path.read_bytes())
                scene.image="assets/"+image_name
                aiff=root/f"{i+1}.aiff"
                wav=root/f"{i+1}.wav"
                subprocess.run(["say","-v","Mónica","-r","165","-o",str(aiff),script],check=True)
                subprocess.run(["ffmpeg","-v","error","-y","-i",str(aiff),"-ar","24000","-ac","1",str(wav)],check=True)
                audio_name=stem+"-voz.wav"
                (assets/audio_name).write_bytes(wav.read_bytes())
                scene.audio="assets/"+audio_name
                scene.narration={"imported":True}
            initialize(project,root)
            write_archive(project,root,{},output/f"{slug}.zip",overwrite=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"site/examples")
    build(parser.parse_args().output.resolve())
