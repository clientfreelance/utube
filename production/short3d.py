"""3D tooth mystery Short with the family cast.

  python short3d.py audio --models DIR --work DIR    (kokoro venv: voice, music, cue times)
  python short3d.py render --work DIR [--still N]    (bpy venv: frames; skips frames already rendered)
  python short3d.py mux --work DIR                   (join frames and audio)
"""
import argparse, json, math, random, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EP = ROOT / "episodes" / "short004-tooth-mystery-3d"
FPS = 24
LINES = [
 ("hook", "Uh oh! What are these yellow spots on my tooth?", 0.6, None),
 ("hook", "Detective Tinku is on the case!", 0.5, None),
 ("clue", "Clue one: a sticky cookie crumb.", 0.9, ("clue", 0)),
 ("clue", "Clue two: a very dry toothbrush.", 0.9, ("clue", 1)),
 ("clue", "Who did it? Can you guess?", 2.0, None),
 ("answer", "Mum knows! It was plaque. Sticky stuff that stays when we skip brushing.", 0.6, ("answer", 0)),
 ("brush", "Let's brush. Round and round, top and bottom.", 2.5, ("brush", 0)),
 ("shine", "Clean and shiny! Brush morning and night, with a grown-up.", 1.8, ("shine", 0)),
]


def audio(models, work):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    import render as r
    tts = Kokoro(str(models / "kokoro-v1.0.onnx"), str(models / "voices-v1.0.bin"))
    buf, cues, dur = r.build_audio(tts, LINES)
    for c in cues:
        if c["event"]:
            for i, step in enumerate((0, 4, 7, 12)):
                r.mix(buf, r.tone(659.25 * 2 ** (step / 12), .4, .05, 9), c["start"] + i * .07)
    sf.write(work / "audio.wav", buf, r.SR)
    (work / "cues.json").write_text(json.dumps({"duration": dur, "cues": cues}, indent=1))
    (EP / "output").mkdir(parents=True, exist_ok=True)
    (EP / "output" / "short004.srt").write_text("".join(
        f"{i}\n{r.stamp(c['start'])} --> {r.stamp(c['end'] + .3)}\n{c['line']}\n\n" for i, c in enumerate(cues, 1)))
    print("duration", dur)


def render(work, still):
    import bpy
    from mathutils import Vector
    import intro3d as s

    data = json.loads((work / "cues.json").read_text())
    cues, frames = data["cues"], int(data["duration"] * FPS)
    at = {(k if k != "clue" else f"clue{i}"): c["start"] for c in cues if c["event"] for k, i in [c["event"]]}
    start = {}
    for c in cues: start.setdefault(c["scene"], c["start"])

    bpy.ops.wm.read_factory_settings(use_empty=True)
    s.MATS.clear(); s.MESH.clear()
    clouds, _ = s.scenery()
    scene, cam = s.stage()
    cam.data.lens = 50
    cam.location, cam.rotation_euler = (0, -16, 4.5), (math.radians(90), 0, 0)

    tinku = s.person("Tinku", .86, (250, 140, 40), (50, 90, 180), (50, 30, 30), "cap")
    pinku = s.person("Pinku", .82, (255, 95, 150), (255, 200, 60), (50, 30, 30), "pigtails", dress=True)
    mum = s.person("Mum", 1.05, (30, 170, 150), (110, 60, 130), (60, 35, 30), "bun", dress=True)
    cast = [(tinku, 0.0, -.6), (pinku, -1.95, 0), (mum, 1.95, 0)]

    # the giant tooth and its face
    tooth = s.empty((0, 0, 5.3))
    s.obj("cube", (250, 250, 252), (0, 0, .25), (1.6, .7, 1.45), tooth, bevel=.65, rough=.15)
    for x in (-.95, .95):
        s.obj("cube", (250, 250, 252), (x, 0, -1.45), (.45, .42, .75), tooth, bevel=.36, rough=.15)
    for x in (-.55, .55):
        s.obj("ball", (50, 30, 35), (x, -.72, .55), (.19, .08, .24), tooth, rough=.1)
        s.obj("ball", (255, 255, 255), (x + .06, -.8, .64), (.06, .03, .06), tooth, glow=1)
        s.obj("ball", (245, 140, 140), (x * 1.8, -.71, .05), (.22, .04, .13), tooth)
    frown = s.curve([(-.4, -.75, -.35), (0, -.76, -.1), (.4, -.75, -.35)], .06, (130, 50, 70), tooth)
    smile = s.curve([(-.45, -.75, -.08), (0, -.76, -.45), (.45, -.75, -.08)], .07, (130, 50, 70), tooth)
    for part in tooth.children:                      # smooth the rounded tooth body
        for poly in part.data.polygons if part.type == "MESH" else []:
            poly.use_smooth = True
    spots = [s.obj("ball", (240, 185, 30), (x, -.7, z), (a, .08, b), tooth) for x, z, a, b in
             ((-1.0, 1.05, .28, .2), (.95, .75, .22, .28), (-1.1, -.25, .24, .18), (.75, -.55, .2, .17), (.1, 1.3, .2, .14))]

    cookie = s.empty((-2.0, -.8, 3.0))
    s.obj("cyl", (214, 160, 94), (0, 0, 0), (.6, .6, .12), cookie, rot=(math.radians(90), 0, 0), bevel=.1)
    for x, z in ((-.25, .2), (.22, .28), (.05, -.05), (-.2, -.28), (.3, -.2)):
        s.obj("ball", (100, 66, 45), (x, -.14, z), (.1, .06, .09), cookie)

    def toothbrush(loc):
        g = s.empty(loc)
        s.obj("cube", (240, 100, 150), (.35, 0, 0), (1.15, .14, .13), g, bevel=.12)
        for i in range(5):
            s.obj("cube", (90, 190, 245), (-.65 + i * .2, 0, .34), (.08, .1, .24), g, bevel=.05)
        return g
    dry = toothbrush((1.9, -.8, 3.0))
    brush = toothbrush((0, -1.25, 5.0))

    lens = s.empty((-.95, -1.4, 1.9))
    s.curve([(.48 * math.cos(i * math.pi / 8), 0, .48 * math.sin(i * math.pi / 8)) for i in range(17)], .07, (60, 60, 80), lens)
    s.curve([(.34, 0, -.34), (.8, 0, -.8)], .11, (150, 105, 72), lens)

    bubbles = [s.obj("ball", (205, 235, 255), (0, -1.2, 5), (.2, .2, .2), rough=.05, glow=.25) for _ in range(20)]

    def star_mesh():
        pts = [((1 if i % 2 == 0 else .32) * math.sin(i * math.pi / 4), 0, (1 if i % 2 == 0 else .32) * math.cos(i * math.pi / 4)) for i in range(8)]
        m = bpy.data.meshes.new("star"); m.from_pydata(pts, [], [list(range(8))]); return m
    colours = ((255, 225, 50), (255, 90, 160), (90, 220, 255), (180, 120, 255), (255, 255, 255))
    stars = []
    for i in range(60):
        o = bpy.data.objects.new("star", star_mesh()); scene.collection.objects.link(o)
        o.data.materials.append(s.mat(colours[i % 5], glow=1.0)); stars.append(o)

    bits = s.confetti()
    font = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf")
    titles = {}
    for key, word in (("hook", "UH OH!"), ("clue", "WHO DID IT?"), ("answer", "PLAQUE!"), ("brush", "BRUSH!"), ("shine", "ALL CLEAN!")):
        holder = s.empty((0, -.5, 8.55))
        for offset, rgb, grow, ext in ((0, (255, 214, 40), 0, .1), (.14, (90, 40, 110), .016, .05)):
            c = bpy.data.curves.new(word, "FONT"); c.body, c.font, c.size = word, font, .9 if len(word) > 9 else 1.05
            c.extrude, c.bevel_depth, c.offset, c.align_x, c.align_y = ext, .02 + grow * 2, grow, "CENTER", "CENTER"
            o = bpy.data.objects.new(word, c); scene.collection.objects.link(o)
            c.materials.append(s.mat(rgb, .3, .12 if not grow else 0))
            o.parent, o.location, o.rotation_euler = holder, (0, offset, 0), (math.radians(90), 0, 0)
        titles[key] = holder

    def show(o, on):
        for x in [o, *o.children_recursive]:
            x.hide_render = not on

    def pose(p, i, x, y, t, mode):
        beat = abs(math.sin(math.pi * (t * (2.1 if mode == "cheer" else 1.2) + i * .4)))
        p["root"].location = (x, y, beat * (.34 if mode == "cheer" else .09))
        p["body"].scale = (1 + .05 * (1 - beat), 1 + .05 * (1 - beat), 1 - .06 * (1 - beat))
        p["body"].rotation_euler = (0, .09 * math.sin(t * 5 + i), 0)
        p["head"].rotation_euler = (-.12, .11 * math.sin(t * 2.7 + i), .18 * math.sin(t * 1.5 + i))
        for k, (side, arm) in enumerate(zip((-1, 1), p["arms"])):
            if mode == "cheer":
                angle = 2.3 + .45 * math.sin(t * 13 + k * 2 + i)
            elif mode == "wonder":
                angle = 2.0 + .25 * math.sin(t * 6) if k == (i % 2) else .35
            else:
                angle = .3 + .22 * math.sin(t * 4 + i + k)
            arm.rotation_euler = (0, -side * angle, 0)
        for e in p["eyes"]:
            e.scale = (1, 1, .12 if (t + i * .6) % 2.7 < .12 else 1)

    def animate(f):
        t = f / FPS
        current = "hook"
        for name, when in start.items():
            if t >= when - .25: current = name
        on = lambda k: k in at and t >= at[k]
        clean = min(1, max(0, (t - at["brush"]) / 3.2))
        for i, (p, x, y) in enumerate(cast):
            mode = "cheer" if current in ("brush", "shine") else "wonder" if current in ("hook", "clue") else "idle"
            if p is mum and current == "answer": mode = "cheer"
            pose(p, i, x + (.35 * math.sin(t * 1.4) if p is tinku and current in ("hook", "clue") else 0), y, t, mode)
        happy = current == "shine"
        tooth.location.z = 5.3 + abs(math.sin(math.pi * t * (1.8 if happy else 1.0))) * (.45 if happy else .15)
        tooth.rotation_euler = (0, (.16 if happy else .08) * math.sin(t * (6 if current == "brush" else 2.6)), .15 * math.sin(t * 1.1))
        for i, o in enumerate(spots):
            base = ((.28, .2), (.22, .28), (.24, .18), (.2, .17), (.2, .14))[i]
            k = (1 - clean) * (1 + .15 * math.sin(t * 7 + i * 2))
            o.scale = (base[0] * k, .08, base[1] * k); o.hide_render = k < .02
        frown.hide_render, smile.hide_render = clean > .6, clean <= .6
        for key, holder in titles.items():
            show(holder, key == current)
            u = s.back_out((t - start[key]) / .45) if key == current else 0
            holder.scale = (max(.001, u * (1 + .04 * math.sin(t * 6))),) * 3
        for key, o, x in (("clue0", cookie, -2.0), ("clue1", dry, 1.8)):
            visible = current == "clue" and on(key)
            show(o, visible)
            if visible:
                o.scale = (max(.001, s.back_out((t - at[key]) / .45)) * (1 if key == "clue0" else .8),) * 3
                o.location = (x, -.8, 3.05 + .15 * math.sin(t * 5)); o.rotation_euler = (0, .2 * math.sin(t * 3), 0)
        show(lens, current in ("hook", "clue"))
        lens.location = (-.95 + .2 * math.sin(t * 1.4), -1.6, 1.9 + .35 * math.sin(t * 2.8)); lens.rotation_euler = (0, .3 * math.sin(t * 3), 0)
        show(brush, current == "brush")
        brush.location = (1.15 * math.sin(t * 9), -1.25, 4.8 + .85 * math.sin(t * 3))
        for i, o in enumerate(bubbles):
            u = (t * .8 + i * .31) % 1
            o.hide_render = current != "brush"
            o.location = (2.1 * math.cos(i * 2.4 + t), -1.1, 4.0 + 1.1 * math.sin(i * 1.7) + 2.4 * u)
            o.scale = (.08 + .2 * u,) * 3
        bursts = [(at.get("clue0"), (-2.0, 3.0)), (at.get("clue1"), (1.9, 3.0)), (at.get("answer"), (0, 5.3)), (at.get("shine"), (0, 5.3))]
        live = [(t - when, centre) for when, centre in bursts if when is not None and 0 <= t - when <= 1.1]
        for i, o in enumerate(stars):
            if live:
                age, (cx, cz) = live[-1]
                u = age / 1.1
                reach = (1 - (1 - u) ** 2) * (1.6 + (i % 4) * .45)
                o.location = (cx + reach * math.cos(i * 2.4), -1.5, cz + reach * math.sin(i * 2.4))
                o.scale, o.hide_render = (.26 * (1 - u) + .001,) * 3, False
            else:                                            # gentle twinkles between bursts
                u = (t * .6 + i * .37) % 1
                o.location = (((i * 137) % 100) / 100 * 6.4 - 3.2, 2, 2.5 + ((i * 61) % 100) / 100 * 7)
                o.scale, o.hide_render = (.13 * math.sin(math.pi * u) + .001,) * 3, i > 14
            o.rotation_euler = (0, t * 2 + i, 0)
        for o, delay, fall, spin in bits:
            a = t - start["shine"] - delay * .5
            o.hide_render = a <= 0
            o.location.x = max(-3.2, min(3.2, o.location.x)); o.location.z = 10.5 - fall * 2 * a
            o.rotation_euler = (a * spin, a * spin * .7, a * 2)
        for k, c in enumerate(clouds):
            c.location.x = (-7, -2, 4, 8)[k] + t * .12

    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = 6, True, 3
    scene.render.use_persistent_data = True
    scene.render.resolution_x, scene.render.resolution_y = 720, 1280
    scene.view_settings.view_transform = "Standard"
    (work / "frames").mkdir(exist_ok=True)
    for f in (still if still else range(frames)):
        path = work / "frames" / f"f{f:04}.png"
        if path.exists() and not still: continue
        animate(f)
        scene.render.filepath = str(path if not still else work / f"still{f:04}.png")
        bpy.ops.render.render(write_still=True)


def mux(work):
    data = json.loads((work / "cues.json").read_text())
    out = EP / "output" / "short004-tooth-mystery-3d.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(work / "frames" / "f%04d.png"),
                    "-i", str(work / "audio.wav"), "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-crf", "21",
                    "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", str(out)], check=True)
    (EP / "render-manifest.json").write_text(json.dumps({"duration_s": round(data["duration"], 2), "size": "1080x1920 (rendered 720x1280)",
        "fps": FPS, "tools": "Blender (bpy) Cycles, kokoro-onnx, ffmpeg", "cost_usd": 0, "status": "rendered draft, not uploaded",
        "youtube_video_id": None, "cues": [{"start": round(c["start"], 2), "end": round(c["end"], 2), "line": c["line"]} for c in data["cues"]]}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["audio", "render", "mux"])
    ap.add_argument("--models", type=Path); ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--still", type=int, nargs="*")
    a = ap.parse_args()
    a.work.mkdir(parents=True, exist_ok=True)
    if a.step == "audio": audio(a.models, a.work)
    elif a.step == "render": render(a.work, a.still)
    else: mux(a.work)
