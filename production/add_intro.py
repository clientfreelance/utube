"""Prepends brand/intro-3d.mp4 to each long episode, shifting captions and chapters. Usage: python add_intro.py"""
import json, re, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTRO, LEN = ROOT / "brand" / "intro-3d.mp4", 8.0
SPOKEN = [(.5, 2.2, "Here comes the family!"), (2.6, 3.8, "Tinkumelon!"), (4.6, 6.4, "Come and play with us!")]


def stamp(s):
    ms = round(s * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def secs(t):
    h, m, s = t.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


for folder, name in (("ep001-five-apples", "ep001-long"), ("ep002-which-basket", "ep002-long")):
    ep = ROOT / "episodes" / folder
    out = ep / "output"
    norm = "scale=1920:1080:flags=lanczos,fps=30,setsar=1,format=yuv420p"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(INTRO), "-i", str(out / f"{name}.mp4"), "-filter_complex",
                    f"[0:v]{norm}[a];[1:v]{norm}[b];[a][0:a][b][1:a]concat=n=2:v=1:a=1[v][s]", "-map", "[v]", "-map", "[s]",
                    "-c:v", "libx264", "-crf", "22", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    str(out / f"{name}-with-intro.mp4")], check=True)
    cues = SPOKEN + [(secs(a) + LEN, secs(b) + LEN, line) for a, b, line in
                     re.findall(r"(\d\d:\d\d:\d\d,\d{3}) --> (\d\d:\d\d:\d\d,\d{3})\n(.+)", (out / f"{name}.srt").read_text())]
    (out / f"{name}-with-intro.srt").write_text("".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n" for i, (a, b, t) in enumerate(cues, 1)))
    chapters = json.loads((ep / "render-manifest.json").read_text())["outputs"][name]["chapters"]
    shifted = []
    for i, (t, title) in enumerate(chapters):           # the intro is under 10 s, so it joins the first chapter
        s = 0 if i == 0 else int(t[:2]) * 60 + int(t[3:]) + int(LEN)
        shifted.append(f"{s//60:02}:{s%60:02} {title}")
    md = ep / "metadata.md"
    it = iter(shifted)
    text = re.sub(r"(?m)^\d\d:\d\d .*$", lambda _: next(it), md.read_text())
    text = text.replace(f"output/{name}.srt", f"output/{name}-with-intro.srt")
    if "Upload file:" not in text:
        text += f"\n**Upload file:** output/{name}-with-intro.mp4 (chapters and captions above include the 8 s intro)\n"
    md.write_text(text)
    print(folder, shifted)
