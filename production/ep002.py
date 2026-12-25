"""Episode 002: sort picnic fruit by colour. Usage: python production/ep002.py --models DIR"""
import argparse, json, math
from functools import lru_cache
from pathlib import Path
from PIL import Image
from kokoro_onnx import Kokoro
import render as r

EP = r.ROOT / "episodes" / "ep002-which-basket"
OUT = EP / "output"
COLOURS = [("red", (222, 67, 62)), ("yellow", (255, 211, 55)), ("green", (76, 160, 70))]
FRUIT = ["apple", "banana", "pear"]          # one shape per colour, so shape also tells them apart
ORDER = [0, 1, 2, 1, 2, 0, 2, 0, 1]          # colour of each item on the blanket


def intro(c): return f"A {COLOURS[c][0]} {FRUIT[c]}."

LONG = [
 ("hello", "Pinku and Tinku have picnic fruit to put away.", 1.0, None),
 ("hello", "Three baskets: red, yellow, and green.", 1.6, None),
 ("hello", "Can you help them sort by colour?", 3.0, None),
]
for n, c in enumerate(ORDER):
    LONG.append(("sort", intro(c) + " Which basket?", 2.8, ("show", n)))
    LONG.append(("sort", f"The {COLOURS[c][0]} basket!", 1.6, ("sort", n)))
LONG += [
 ("check", "All sorted. Let's look in each basket.", 1.0, None),
 ("check", "Red apples. One, two, three.", 2.0, ("look", 0)),
 ("check", "Yellow bananas. One, two, three.", 2.0, ("look", 1)),
 ("check", "Green pears. One, two, three.", 2.0, ("look", 2)),
 ("bye", "You sorted by colour. Red, yellow, and green!", 2.0, None),
 ("bye", "What red things can you see near you? Tell a grown-up.", 3.0, None),
 ("bye", "Bye bye!", 2.5, None),
]
SHORTS = {
 "short1-sort-three": [("sort", "Which basket? A red apple.", 2.0, ("show", 0)), ("sort", "Red!", 0.8, ("sort", 0)),
                       ("sort", "A yellow banana.", 2.0, ("show", 1)), ("sort", "Yellow!", 0.8, ("sort", 1)),
                       ("sort", "A green pear.", 2.0, ("show", 2)), ("sort", "Green! Good sorting.", 1.8, ("sort", 2))],
 "short2-find-yellow": [("find", "Can you find the yellow one?", 3.5, None),
                        ("find", "The banana is yellow!", 2.5, ("look", 1))],
}
CHAPTERS = {"hello": "Meet the baskets", "sort": "Sort the fruit", "check": "Look in each basket", "bye": "Find colours at home"}


@lru_cache(None)
def fruit(c):
    if c == 0: return r.apple(150)
    def paint(p):
        if c == 1:
            outer, inner = [], []
            for i in range(25):
                u = i / 24
                ang, w = math.radians(35 + 110 * u), 7 + 20 * math.sin(math.pi * u)
                for side, rad in ((outer, 88 + w), (inner, 88 - w)):
                    side.append((75 + rad * math.cos(ang), 15 + rad * math.sin(ang)))
            p.p(outer + inner[::-1], COLOURS[1][1]); p.l([(147, 66), (140, 50)], 10, (105, 75, 50))
        else:
            p.e((30, 65, 120, 145), COLOURS[2][1]); p.e((50, 22, 100, 100), COLOURS[2][1])
            p.e((48, 62, 102, 105), COLOURS[2][1], 0); p.l([(75, 28), (80, 8)], 8, (105, 75, 50))
    return r.sprite(150, 150, paint)


@lru_cache(None)
def bin_(c):
    def paint(p):
        p.p([(10, 40), (290, 40), (255, 190), (45, 190)], (196, 140, 82))
        p.r((5, 25, 295, 75), 16, COLOURS[c][1])
    return r.sprite(300, 200, paint)


def frame(scene, t, events, vertical):
    W, H = (1080, 1920) if vertical else (1920, 1080)
    im = r.scenery(W, H, t)
    shown = {i: s for k, i, s in events if k == "show"}
    done = {i: s for k, i, s in events if k == "sort"}
    look = next((i for k, i, _ in reversed(events) if k == "look"), None)
    if scene in ("check", "bye"):          # sorting happened in an earlier scene; keep the baskets full
        done = {n: -10 for n in range(len(ORDER))}
    bx = [190, 540, 890] if vertical else [520, 960, 1400]
    by, k = (1430, 1.0) if vertical else (850, 1.2)
    if vertical:
        r.text(im, "FIND YELLOW" if scene == "find" else "SORT IT!", W / 2, 230, 125, (255, 232, 110))
    else:
        cheer = scene == "bye" or any(t - s < 1.8 for s in done.values())
        r.actor(im, 0, 170, 800, .9, t, cheer)
        r.actor(im, 1, 1750, 810, .9, t, cheer)
    if scene == "find":
        for c in range(3):
            big = 1.8 if look == c else 1.25
            r.put(im, fruit(c), bx[c], 900, big)
        r.actor(im, 0, 300, 1450, 1.1, t, look is not None); r.actor(im, 1, 780, 1470, 1.1, t, look is not None)
        if look is not None: r.sparkles(im, t, next(s for k, _, s in events if k == "look"), bx[look], 900, 300, 18)
        return im.convert("RGB")
    for c in range(3):
        r.put(im, bin_(c), bx[c], by, k * (1.1 if look == c else 1.0))
        r.text(im, COLOURS[c][0], bx[c], by + 175, 64)
    count = 3 if vertical else len(ORDER)
    for n in range(count):
        c = ORDER[n]
        nth = ORDER[:n].count(c)                      # position inside its basket
        home = (bx[c] + (nth - 1) * 85 * k, by - 125 * k)
        start = (bx[n] if vertical else 560 + 100 * n, 560 if vertical else 250)
        if n in done:
            u = r.ease((t - done[n]) / 1.2)
            x = start[0] + (home[0] - start[0]) * u
            y = start[1] + (home[1] - start[1]) * u - 140 * math.sin(math.pi * u)
            r.put(im, fruit(c), x, y, .75)
            r.sparkles(im, t, done[n] + 1.2, *home, 170, 11)
        elif n in shown:
            u = r.ease((t - shown[n]) / .6)
            x = start[0] + (W / 2 - start[0]) * u
            y = start[1] + ((850 if vertical else 450) - start[1]) * u
            r.put(im, fruit(c).rotate(12 * math.sin(t * 6), Image.BICUBIC), x, y + 14 * math.sin(t * 5), .9 + .9 * u)
        else:
            r.put(im, fruit(c), *start, .75)
    if scene == "check" and look is not None:
        r.text(im, "1  2  3", bx[look], by - 260 * k, 70)
    return im.convert("RGB")


def thumbs():
    for n in (1, 2, 3):
        im = r.background(1920, 1080).copy()
        if n == 1:
            for c, x in enumerate((620, 1060, 1500)):
                r.put(im, bin_(c), x, 800, 1.35); r.put(im, fruit(c), x, 590, 1.8)
            r.put(im, r.friend(0), 200, 690, 1.3)
            r.text(im, "SORT COLOURS", 960, 200, 200, (255, 232, 110))
        elif n == 2:
            for c, x in enumerate((420, 960, 1500)): r.put(im, fruit(c), x, 680, 3)
            r.text(im, "WHICH COLOUR?", 960, 220, 190, (255, 232, 110))
        else:
            r.put(im, r.friend(0), 480, 650, 2.4); r.put(im, r.friend(1), 1420, 660, 2.4)
            for c, x in enumerate((760, 960, 1160)): r.put(im, fruit(c), x, 900, 1.4)
            r.text(im, "COLOURS", 960, 210, 230, (255, 232, 110))
        im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(OUT / f"thumbnail-{n}.jpg", quality=92)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--models", type=Path, required=True)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True); thumbs()
    tts = Kokoro(str(a.models / "kokoro-v1.0.onnx"), str(a.models / "voices-v1.0.bin"))
    info = {"outputs": {}, "tools": "Pillow, kokoro-onnx (af_heart), numpy, ffmpeg", "cost_usd": 0,
            "status": "rendered draft, not uploaded", "youtube_video_id": None}
    for name, lines, vertical in [("ep002-long", LONG, False)] + [(k, v, True) for k, v in SHORTS.items()]:
        cues, dur = r.render(tts, name, lines, vertical, frame, OUT)
        starts = {}
        for c in cues: starts.setdefault(c["scene"], 0 if not starts else int(c["start"]))
        info["outputs"][name] = {"duration_s": round(dur, 2),
            "chapters": [] if vertical else [[f"{s//60:02}:{s%60:02}", CHAPTERS[k]] for k, s in starts.items()],
            "cues": [{"start": round(c["start"], 2), "end": round(c["end"], 2), "scene": c["scene"], "line": c["line"]} for c in cues]}
    (EP / "render-manifest.json").write_text(json.dumps(info, indent=1))
