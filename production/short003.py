"""Short 003: original tooth mystery with Pinku and Tinku. Usage: python production/short003.py --models DIR"""
import argparse, json, math
from functools import lru_cache
from pathlib import Path
from PIL import Image
from kokoro_onnx import Kokoro
import render as r

EP = r.ROOT / "episodes" / "short003-tooth-mystery"
OUT = EP / "output"
W, H = 1080, 1920
YELLOW = (255, 232, 110)

LINES = [
 ("hook", "Uh oh! What are these yellow spots on my tooth?", 0.6, None),
 ("hook", "Detective Tinku is on the case!", 0.5, None),
 ("clue", "Clue one: a sticky cookie crumb.", 0.9, ("clue", 0)),
 ("clue", "Clue two: a very dry toothbrush.", 0.9, ("clue", 1)),
 ("clue", "Who did it? Can you guess?", 2.0, None),
 ("answer", "It was plaque! Sticky stuff that stays when we skip brushing.", 0.6, ("answer", 0)),
 ("brush", "Let's brush. Round and round, top and bottom.", 2.5, ("brush", 0)),
 ("shine", "Clean and shiny! Brush morning and night, with a grown-up.", 1.8, ("shine", 0)),
]


@lru_cache(None)
def tooth():
    def paint(p):
        p.r((70, 250, 210, 590), 70, "white", 8); p.r((390, 250, 530, 590), 70, "white", 8)
        p.r((40, 30, 560, 420), 170, "white", 8)
        p.e((78, 250, 202, 420), "white", 0); p.e((398, 250, 522, 420), "white", 0)
        for s in (-1, 1):
            x = 300 + s * 90
            p.e((x - 24, 156, x + 24, 204), r.INK, 0); p.e((x - 6, 164, x + 10, 180), "white", 0)
    return r.sprite(600, 600, paint, 2)


def mouth(im, happy, cx, cy):
    def paint(p):
        if happy: p.a((20, -60, 180, 80), 30, 150, 12)
        else: p.a((40, 40, 160, 140), 215, 325, 12)
    r.put(im, r.sprite(200, 120, paint), cx, cy)


@lru_cache(None)
def brush():
    def paint(p):
        for x in range(30, 190, 32): p.r((x, 10, x + 24, 80), 10, (120, 200, 235), 4)
        p.r((15, 70, 520, 125), 27, (240, 120, 150))
    return r.sprite(540, 140, paint)


@lru_cache(None)
def star():
    pts = [(60 + (55 if i % 2 == 0 else 18) * math.sin(i * math.pi / 4), 60 - (55 if i % 2 == 0 else 18) * math.cos(i * math.pi / 4)) for i in range(8)]
    return r.sprite(120, 120, lambda p: p.p(pts, YELLOW))


@lru_cache(None)
def cookie():
    def paint(p):
        p.e((10, 10, 210, 210), (214, 160, 94))
        for x, y in ((60, 70), (140, 55), (110, 120), (60, 150), (160, 140)): p.e((x, y, x + 26, y + 24), (100, 66, 45), 0)
    return r.sprite(220, 220, paint)


@lru_cache(None)
def lens():
    def paint(p):
        p.l([(165, 165), (265, 265)], 34, (150, 105, 72))
        p.e((10, 10, 200, 200), (190, 230, 245, 110), 16)
    return r.sprite(280, 280, paint)


def frame(scene, t, events, vertical):
    at = {k if k != "clue" else f"clue{i}": s for k, i, s in events}
    at.update(EVENTS)
    on = {k: s for k, s in at.items() if s <= t}
    im = r.scenery(W, H, t)
    clean = r.ease((t - on["brush"]) / 3.0) if "brush" in on else 0
    group = Image.new("RGBA", (W, H))                 # tooth, spots and face move together
    cy = 780
    r.put(group, tooth(), 540, cy)
    spots = Image.new("RGBA", (W, H))
    for i, (x, y, a, b) in enumerate(((420, 570, 80, 55), (700, 690, 60, 70), (400, 790, 70, 50), (660, 900, 55, 45))):
        blob = r.sprite(a, b, lambda p: p.e((0, 0, a - 1, b - 1), (240, 190, 40), 0))
        r.put(spots, blob, x, y, 1 + .16 * math.sin(t * 6 + i * 2))
    spots.putalpha(spots.getchannel("A").point(lambda v: int(v * (1 - clean))))
    group.alpha_composite(spots)
    mouth(group, clean > .6, 540, cy + 80)
    happy = scene == "shine"
    hop = abs(math.sin(t * math.pi * (1.8 if happy else 1.1))) * (80 if happy else 26)
    tilt = (10 if happy else 5) * math.sin(t * (5 if happy else 2.5))
    if scene == "brush": tilt, hop = 7 * math.sin(t * 14), 0
    group = group.rotate(tilt, Image.BICUBIC, center=(540, 1000))
    im.alpha_composite(group, (0, -int(hop)))
    title = {"hook": "UH OH!", "clue": "WHO DID IT?", "answer": "PLAQUE!", "brush": "BRUSH!", "shine": "ALL CLEAN!"}[scene]
    r.text(im, title, 540, 230 + 14 * math.sin(t * 4), int(140 + 10 * math.sin(t * 5)), YELLOW)
    cheer = scene in ("brush", "shine")
    r.actor(im, 0, 230, 1450, 1.2, t, cheer)
    r.actor(im, 1, 820 + (70 * math.sin(t * 1.3) if scene in ("hook", "clue") else 0), 1470, 1.2, t, cheer)
    if scene in ("hook", "clue"):
        r.put(im, lens().rotate(14 * math.sin(t * 3), Image.BICUBIC), 860 + 120 * math.sin(t * 1.3), 1230 + 40 * math.sin(t * 2.6), .9)
    if scene == "clue":
        for k, art, x, y, size in (("clue0", cookie(), 190, 1130, 1.0), ("clue1", brush(), 760, 1130, .65)):
            if k in on:
                grow = r.ease((t - on[k]) / .45) * size
                r.put(im, art.rotate(10 * math.sin(t * 4), Image.BICUBIC, expand=True), x, y + 18 * math.sin(t * 5), grow + .05)
                r.sparkles(im, t, on[k], x, y, 220, 14)
    if scene == "answer" and "answer" in on:
        r.sparkles(im, t, on["answer"], 540, 780, 480, 22)
    if "brush" in on and scene == "brush":
        x, y = 540 + 200 * math.sin((t - on["brush"]) * 8), 800 + 160 * math.sin((t - on["brush"]) * 3)
        r.put(im, brush(), x + 80, y)
        for i in range(18):
            u = (t * .9 + i * .31) % 1
            bx, by = 540 + 330 * math.cos(i * 2.4 + t), 900 + 180 * math.sin(i * 1.7) - 320 * u
            bubble = r.sprite(70, 70, lambda p: p.e((4, 4, 66, 66), (225, 245, 255, 200), 3, (90, 160, 210)))
            r.put(im, bubble, bx, by, .5 + .8 * u)
    if scene == "shine" and "shine" in on:
        start = on["shine"]
        for i, (x, y) in enumerate(((270, 560), (820, 600), (540, 430), (300, 960), (800, 930))):
            r.sparkles(im, t, start + (t - start) // 1.4 * 1.4 + i * .18, x, y, 170, 10)
            r.put(im, star(), x, y, .8 + .3 * math.sin(t * 7 + i))
    return im.convert("RGB")


EVENTS = {}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--models", type=Path, required=True)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    tts = Kokoro(str(a.models / "kokoro-v1.0.onnx"), str(a.models / "voices-v1.0.bin"))
    # render() forwards events only within the current scene, so later scenes need the earlier start times.
    _, cues, _ = r.build_audio(tts, LINES)
    EVENTS.update({c["event"][0]: c["start"] for c in cues if c["event"] and c["event"][0] in ("brush", "shine")})
    cues, dur = r.render(tts, "short003-tooth-mystery", LINES, True, frame, OUT)
    (EP / "render-manifest.json").write_text(json.dumps({"duration_s": round(dur, 2), "size": "1080x1920", "cost_usd": 0,
        "status": "rendered draft, not uploaded", "youtube_video_id": None,
        "cues": [{"start": round(c["start"], 2), "end": round(c["end"], 2), "line": c["line"]} for c in cues]}, indent=1))
