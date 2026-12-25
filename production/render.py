"""Renders episode 001 (long-form, 2 Shorts, 3 thumbnails) from original procedural art.

Usage: python render.py --models DIR [--only long|shorts|thumbs]
DIR holds kokoro-v1.0.onnx and voices-v1.0.bin (kokoro-onnx GitHub release model-files-v1.0).
"""
import argparse, json, math, subprocess, tempfile
from functools import lru_cache
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parents[1]
EP = ROOT / "episodes" / "ep001-five-apples"
OUT = EP / "output"
FPS, SR, VOICE, SPEED = 30, 24000, "af_bella", 0.92
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
INK = (58, 46, 52)
FRIENDS = ["Pinku", "Tinku", "Fern", "Clover", "Puddle"]
WORDS = ["One", "Two", "Three", "Four", "Five"]

# (scene, spoken line, pause after in seconds, event)
LONG = [
 ("plan", "Five friends are coming to the picnic.", 0.8, None),
 ("plan", "Pinku wants one apple for every friend.", 0.8, None),
 ("plan", "Will you help count?", 3.0, None),
 ("count", "Here is the apple tree. Let's put the apples in the basket.", 0.8, None),
 *[("count", f"{w}.", 2.4, ("apple", i)) for i, w in enumerate(WORDS)],
 ("count", "How many apples are in the basket?", 3.0, None),
 ("count", "Five! There are five apples.", 1.6, ("total", 5)),
 ("share", "Here come the friends. Each friend gets one apple.", 1.0, None),
 ("share", "One apple for Pinku, the hedgehog.", 2.0, ("give", 0)),
 ("share", "One apple for Tinku, the snail.", 2.0, ("give", 1)),
 ("share", "One apple for Fern, the frog.", 2.0, ("give", 2)),
 ("share", "One apple for Clover, the rabbit.", 2.0, ("give", 3)),
 ("share", "And one apple for Puddle, the duck.", 2.0, ("give", 4)),
 ("share", "Does every friend have an apple?", 2.8, None),
 ("share", "Yes! And there are none left over.", 1.6, None),
 ("again", "Let's count again. This time, we will start on the other side.", 1.0, None),
 *[("again", f"{w}.", 1.8, ("point", 4 - i)) for i, w in enumerate(WORDS)],
 ("again", "Still five! We can start on either side.", 1.8, ("total", 5)),
 ("picnic", "Five friends, and five apples. Picnic time!", 1.5, None),
 ("picnic", "Can you find five things near you? Ask a grown-up to count with you.", 2.5, None),
 ("picnic", "Thank you for counting with us. Bye bye!", 3.0, None),
]
CHAPTERS = {"plan": "The picnic plan", "count": "Count five apples", "share": "One apple for each friend",
            "again": "Count from the other side", "picnic": "Picnic time"}
SHORTS = {
 "short1-count-five": [
  ("count", "Can you count five apples with Pinku?", 0.6, None),
  *[("count", f"{w}.", 1.7, ("apple", i)) for i, w in enumerate(WORDS)],
  ("count", "Five! Five apples in the basket. Good counting.", 2.0, ("total", 5))],
 "short2-one-each": [
  ("share", "Five friends, five apples. One for each friend!", 0.8, None),
  *[("share", f"{n}.", 1.3, ("give", i)) for i, n in enumerate(FRIENDS)],
  ("share", "Everyone has one apple. Enjoy your picnic!", 2.0, None)],
}


def sprite(w, h, paint, ss=3):
    im = Image.new("RGBA", (w * ss, h * ss))
    d = ImageDraw.Draw(im)
    def S(v): return [x * ss for x in v]
    class P:
        def e(_, box, fill, ow=5, o=INK): d.ellipse(S(box), fill, o if ow else None, ow * ss)
        def p(_, pts, fill, ow=5):
            q = [(x * ss, y * ss) for x, y in pts]
            d.polygon(q, fill)
            if ow: d.line(q + q[:2], INK, ow * ss, "curve")
        def l(_, pts, width, fill=INK): d.line([(x * ss, y * ss) for x, y in pts], fill, width * ss, "curve")
        def a(_, box, a0, a1, width=5, fill=INK): d.arc(S(box), a0, a1, fill, width * ss)
        def r(_, box, rad, fill, ow=5): d.rounded_rectangle(S(box), rad * ss, fill, INK if ow else None, ow * ss)
    paint(P())
    return im.resize((w, h), Image.LANCZOS)


def face(p, cx, cy, gap=34, r=9, shut=False):
    for s in (-1, 1):
        x = cx + s * gap
        if shut:
            p.a((x - r - 2, cy - r, x + r + 2, cy + r), 20, 160, 6)
        else:
            p.e((x - r, cy - r, x + r, cy + r), INK, 0)
            p.e((x - 2, cy - 6, x + 4, cy), "white", 0)
        p.e((x + s * 14 - 13, cy + 16, x + s * 14 + 13, cy + 32), (245, 150, 150), 0)
    p.a((cx - 22, cy + 2, cx + 22, cy + 32), 20, 160, 6)


@lru_cache(None)
def friend(i, shut=False):
    def paint(p):
        if i == 0:  # hedgehog
            pts = []
            for k in range(27):
                a = math.pi * (0.85 + 1.3 * k / 26)
                r = 140 if k % 2 else 112
                pts.append((150 + r * math.cos(a), 185 + r * math.sin(a)))
            p.p(pts + [(245, 260), (55, 260)], (139, 101, 78))
            p.e((72, 100, 228, 275), (244, 210, 170))
            face(p, 150, 165, shut=shut); p.e((138, 183, 162, 200), INK, 0)
        elif i == 1:  # snail
            p.r((45, 190, 260, 278), 44, (178, 214, 150))
            p.e((130, 80, 285, 245), (232, 150, 90))
            p.a((157, 107, 258, 218), 0, 300, 9); p.a((182, 135, 232, 190), 0, 300, 9)
            for x in (60, 125):
                p.l([(100, 175), (x, 70)], 9); p.e((x - 14, 52, x + 14, 80), "white")
                p.e((x - 6, 60, x + 6, 72), INK, 0)
            p.e((40, 135, 165, 260), (178, 214, 150)); face(p, 102, 185, 24, shut=shut)
        elif i == 2:  # frog
            p.e((55, 140, 245, 285), (110, 185, 105))
            for x in (100, 200): p.e((x - 40, 70, x + 40, 150), (110, 185, 105))
            p.e((60, 105, 240, 235), (110, 185, 105), 0)
            p.e((100, 215, 200, 280), (210, 235, 170), 0)
            face(p, 150, 118, 50, 14, shut=shut)
        elif i == 3:  # rabbit
            for x in (110, 190):
                p.e((x - 27, 5, x + 27, 150), (236, 232, 236)); p.e((x - 11, 25, x + 11, 120), (245, 175, 185), 0)
            p.e((75, 175, 225, 285), (236, 232, 236)); p.e((70, 90, 230, 235), (236, 232, 236))
            face(p, 150, 148, shut=shut); p.e((140, 165, 160, 180), (230, 120, 140), 0)
        else:  # duck
            p.e((55, 160, 250, 285), (255, 217, 82))
            p.p([(230, 205), (285, 175), (245, 250)], (255, 217, 82))
            p.e((75, 70, 225, 215), (255, 217, 82))
            face(p, 150, 118, shut=shut); p.e((112, 140, 188, 178), (245, 145, 50)); p.l([(118, 159), (182, 159)], 4)
    return sprite(300, 300, paint)


@lru_cache(None)
def apple(s=120):
    def paint(p):
        p.e((8, 25, 75, 112), (222, 67, 62)); p.e((45, 25, 112, 112), (222, 67, 62))
        p.e((25, 32, 95, 110), (222, 67, 62), 0)
        p.l([(60, 38), (66, 8)], 8, (105, 75, 50)); p.e((68, 6, 100, 26), (90, 165, 80), 3)
        p.a((22, 40, 60, 85), 180, 250, 8, (255, 190, 180))
    return sprite(120, 120, paint).resize((s, s), Image.LANCZOS)


@lru_cache(None)
def basket():
    def paint(p):
        p.a((60, 10, 660, 260), 180, 360, 20, (150, 100, 60))
        p.p([(20, 135), (700, 135), (640, 300), (80, 300)], (196, 140, 82))
        for y in (175, 215, 255):
            k = (y - 135) * 60 / 165
            p.l([(24 + k, y), (696 - k, y)], 6, (150, 100, 60))
        p.r((5, 120, 715, 150), 14, (170, 118, 68))
    return sprite(720, 310, paint)


@lru_cache(None)
def tree():
    def paint(p):
        p.r((190, 290, 290, 700), 20, (150, 105, 72))
        for b in ((20, 130, 250, 350), (230, 130, 460, 350), (100, 20, 380, 280), (110, 180, 370, 390)):
            p.e(b, (101, 168, 92))
        for b in ((60, 120, 420, 320), (130, 60, 350, 260)): p.e(b, (101, 168, 92), 0)
    return sprite(480, 700, paint)


@lru_cache(None)
def background(w, h):
    g = int(h * 0.68)
    a = np.zeros((h, w, 3), np.uint8)
    t = np.linspace(0, 1, g)[:, None, None]
    a[:g] = (np.array([64, 176, 255]) * (1 - t) + np.array([200, 240, 255]) * t).astype(np.uint8)
    a[g:] = (108, 208, 72)
    im = Image.fromarray(a).convert("RGBA")
    def paint(p):
        p.e((-w * .3, g - 90, w * .65, g + 200), (142, 224, 86), 0)
        p.e((w * .4, g - 60, w * 1.3, g + 230), (126, 216, 80), 0)
        p.p([(0, g + 40), (w, g + 40), (w, h), (0, h)], (108, 208, 72), 0)
    im.alpha_composite(sprite(w, h, paint, 2))
    return im


def _star(colour, size=64):
    pts = [(32 + (30 if i % 2 == 0 else 10) * math.sin(i * math.pi / 4), 32 - (30 if i % 2 == 0 else 10) * math.cos(i * math.pi / 4)) for i in range(8)]
    return sprite(64, 64, lambda p: p.p(pts, colour, 0))


SPARK = [(255, 236, 80), (255, 255, 255), (255, 110, 170), (120, 230, 255), (190, 140, 255)]


@lru_cache(None)
def star(k):
    return _star(SPARK[k % len(SPARK)])


def sparkles(im, t, t0, x, y, reach=260, n=14):
    """A one-off burst of stars flying outward from (x, y), starting at t0."""
    u = (t - t0) / 1.1
    if not 0 <= u <= 1: return
    for i in range(n):
        a = i * 2 * math.pi / n + i
        d = reach * (1 - (1 - u) ** 2) * (.6 + .4 * (i % 3) / 2)
        put(im, star(i), x + d * math.cos(a), y + d * math.sin(a) + 90 * u * u, max(.1, (1 - u) * 1.3))


@lru_cache(None)
def _sun():
    def paint(p):
        for i in range(12):
            a = i * math.pi / 6
            p.p([(150 + 75 * math.cos(a - .16), 150 + 75 * math.sin(a - .16)), (150 + 145 * math.cos(a), 150 + 145 * math.sin(a)),
                 (150 + 75 * math.cos(a + .16), 150 + 75 * math.sin(a + .16))], (255, 190, 40), 0)
    return sprite(300, 300, paint, 2)


@lru_cache(None)
def _sunface():
    def paint(p):
        p.e((5, 5, 155, 155), (255, 224, 60), 4)
        face(p, 80, 70, 28, 8)
    return sprite(160, 160, paint)


@lru_cache(None)
def _cloud():
    def paint(p):
        for x, y, r in ((60, 75, 45), (115, 55, 58), (175, 78, 44)):
            p.e((x - r, y - r, x + r, y + r), (255, 255, 255), 0)
    return sprite(230, 130, paint)


@lru_cache(None)
def _flower(k):
    colour = [(255, 90, 140), (255, 200, 40), (170, 110, 255), (255, 130, 40)][k % 4]
    def paint(p):
        p.l([(40, 60), (40, 118)], 8, (50, 150, 60))
        for i in range(6):
            x, y = 40 + 22 * math.cos(i * math.pi / 3), 40 + 22 * math.sin(i * math.pi / 3)
            p.e((x - 16, y - 16, x + 16, y + 16), colour, 0)
        p.e((27, 27, 53, 53), (255, 245, 150), 3)
    return sprite(80, 120, paint)


@lru_cache(None)
def _wing(k):
    colour = [(255, 100, 180), (255, 160, 40)][k]
    def paint(p):
        p.e((4, 6, 46, 48), colour, 3); p.e((44, 6, 86, 48), colour, 3)
        p.e((12, 40, 46, 70), colour, 3); p.e((44, 40, 78, 70), colour, 3)
        p.r((40, 14, 50, 68), 5, INK, 0)
    return sprite(90, 76, paint)


def scenery(w, h, t):
    """Moving background: turning sun, drifting clouds, swaying flowers, butterflies."""
    im = background(w, h).copy()
    put(im, _sun().rotate(t * 14, Image.BICUBIC), w - 180, 140)
    put(im, _sunface(), w - 180, 140, 1 + .04 * math.sin(t * 3))
    for i, (x, y, v) in enumerate(((100, 130, 28), (w * .45, 80, 18), (w * .75, 330, 36))):
        put(im, _cloud(), (x + t * v) % (w + 300) - 150, y + 8 * math.sin(t + i))
    for i in range(10):
        x = (i + .5) * w / 10 + 25 * math.sin(i * 7)
        put(im, _flower(i).rotate(10 * math.sin(t * 2.4 + i), Image.BICUBIC, center=(40, 118)), x, h - 75 - 35 * (i % 2))
    for k in range(2):
        x = (w * (.15 + .55 * k) + 90 * t * (1 if k == 0 else -1)) % (w + 200) - 100
        y = h * (.22 + .12 * k) + 60 * math.sin(t * 2 + k * 2)
        wing = _wing(k)
        flap = .35 + .65 * abs(math.sin(t * 9 + k))
        put(im, wing.resize((max(1, int(wing.width * flap)), wing.height), Image.BILINEAR), x, y)
    return im


@lru_cache(None)
def _limb(colour):
    return sprite(90, 44, lambda p: p.e((3, 3, 87, 41), colour))


@lru_cache(None)
def _shadow():
    return sprite(220, 40, lambda p: p.e((0, 0, 219, 39), (40, 90, 30, 70), 0))


LIMB = [(139, 101, 78), (150, 190, 120), (110, 185, 105), (236, 232, 236), (245, 180, 60)]


def actor(im, i, x, y, scale, t, cheer=False):
    """A character that hops with squash and stretch, sways, waves and blinks."""
    beat = abs(math.sin(t * math.pi * (1.9 if cheer else 1.15) + i * .8))
    lift = beat * (90 if cheer else 34) * scale
    squash = .12 * (1 - min(1, beat * 3))
    sx, sy = scale * (1 + squash), scale * (1 - squash)
    put(im, _shadow(), x, y + 135 * scale, scale * (1.1 - .35 * beat))
    body = friend(i, (t + i * .7) % 2.9 < .14)
    layer = Image.new("RGBA", (440, 440))
    if i != 1:                                     # the snail has no arms or feet
        wave = 35 * math.sin(t * 9 + i) if cheer else 18 * math.sin(t * 3.5 + i)
        for s in (-1, 1):
            put(layer, _limb(LIMB[i]).rotate(s * (25 + wave), Image.BICUBIC, expand=True), 220 + s * 130, 260 - s * 0 - wave * .6)
            put(layer, _limb(LIMB[i]), 220 + s * 55, 355)
    put(layer, body, 220, 220)
    layer = layer.rotate((9 if cheer else 5) * math.sin(t * 2.6 + i), Image.BICUBIC, center=(220, 360))
    layer = layer.resize((int(440 * sx), int(440 * sy)), Image.BILINEAR)
    put(im, layer, x, y - lift + 220 * (scale - sy) * .6)


def put(im, s, cx, cy, scale=1.0):
    if scale != 1.0:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BILINEAR)
    im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def text(im, s, cx, cy, size, fill=(255, 255, 255), stroke=INK):
    ImageDraw.Draw(im).text((cx, cy), s, font=ImageFont.truetype(FONT, size), fill=fill, anchor="mm",
                            stroke_width=max(4, size // 11), stroke_fill=stroke)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def frame(scene, t, events, vertical):
    """events: list of (kind, index, start_time) that have started by time t."""
    W, H = (1080, 1920) if vertical else (1920, 1080)
    im = scenery(W, H, t)
    bob = lambda i: 6 * math.sin(t * 2.1 + i * 1.3)
    got = {k: {i: s for kk, i, s in events if kk == k} for k in ("apple", "give", "point")}
    total = next((i for k, i, _ in events if k == "total"), None)
    xs = [170 + 185 * i for i in range(5)] if vertical else [240 + 360 * i for i in range(5)]
    scale = 0.68 if vertical else 1.0
    fy = 1250 if vertical else 720
    if scene == "plan":
        actor(im, 0, W / 2, H * .30, 1.6, t, True)
        for i, x in enumerate(xs):
            put(im, sprite_plate(), x, fy + 110, scale)
            actor(im, i, x, fy - 40, scale * .8, t)
    elif scene == "count":
        tx, ty = (540, 750) if vertical else (400, 520)
        bx, by = (540, 1400) if vertical else (1250, 780)
        put(im, tree(), tx, ty, 1.15)
        k = .9 if vertical else 1.0
        slot = lambda i: (bx + (i - 2) * 128 * k, by - 85 * k)
        start = lambda i: (tx + (-150, 120, -10, -110, 140)[i], ty + (-200, -180, -90, -60, -40)[i])
        moving = []
        for i in range(5):
            if i not in got["apple"]:
                put(im, apple(), *start(i))
            else:
                moving.append(i)
        put(im, basket(), bx, by + 70, k)
        for i in moving:
            u = ease((t - got["apple"][i]) / 1.1)
            (x0, y0), (x1, y1) = start(i), slot(i)
            y = y0 + (y1 - y0) * u - 180 * math.sin(math.pi * u)
            put(im, apple(), x0 + (x1 - x0) * u, y, 1 + .15 * u)
            sparkles(im, t, got["apple"][i] + 1.1, x1, y1, 150, 10)
            if u >= 1: text(im, str(i + 1), x1, y1 - 120 * k + 10 * math.sin(t * 6 + i), int(90 * k))
        if not vertical:
            actor(im, 0, 1760, 830, .85, t, total is not None)
        if vertical:
            text(im, "COUNT TO 5", W / 2, 230, 130, (255, 232, 110))
        if total:
            text(im, "5 apples", bx, 1750 if vertical else 300, 170)
    else:
        if vertical:
            pos = [(230, 1010), (540, 1010), (850, 1010), (385, 1450), (695, 1450)]
            k, bx, by = 1.0, 540, 520
        else:
            pos, k, bx, by = [(x, fy - 30) for x in xs], 1.0, W / 2, 210
        if scene == "share":
            put(im, basket(), bx, by + 70, .75)
        for i, (x, y) in enumerate(pos):
            put(im, sprite_plate(), x, y + 160 * k, k)
            actor(im, i, x, y, k, t, i in got["give"] and t - got["give"][i] < 2.5 or scene == "picnic")
        for i, (x, y) in enumerate(pos):
            if scene == "share":
                sx, sy = bx + (i - 2) * 100, by
                u = ease((t - got["give"][i]) / 1.2) if i in got["give"] else 0
                put(im, apple(), sx + (x - sx) * u, sy + (y + 165 * k - sy) * u, k)
                if i in got["give"]: sparkles(im, t, got["give"][i] + 1.2, x, y + 100 * k, 170, 10)
            else:
                put(im, apple(), x, y + 165 * k)
        if vertical:
            text(im, "ONE EACH!", W / 2, 230, 130, (255, 232, 110))
        if scene == "again":
            for i, s in got["point"].items():
                text(im, str(5 - i), xs[i], fy - 250 * scale - 40, int(150 * scale))
            if total: text(im, "Still 5!", W / 2, 220, 190)
        if scene == "picnic":
            text(im, "5 friends   5 apples", W / 2, 260 if not vertical else 420, 110 if not vertical else 80)
    return im.convert("RGB")


@lru_cache(None)
def sprite_plate():
    return sprite(260, 80, lambda p: (p.e((5, 5, 255, 75), (250, 248, 240)), p.e((45, 17, 215, 60), (232, 228, 218), 0)))


def tone(f, dur, vol, decay):
    t = np.arange(int(SR * dur)) / SR
    env = np.minimum(1, t / .008) * np.exp(-t * decay)
    return vol * env * (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8))


def mix(buf, clip, at):
    i = int(at * SR)
    n = max(0, min(len(clip), len(buf) - i))
    buf[i:i + n] += clip[:n]


def music(n):
    """Original soft pentatonic loop, synthesized here (no third-party audio)."""
    buf = np.zeros(n)
    notes = [392, 440, 523.25, 440, 329.63, 392, 440, 293.66]
    beat, k = 0.5, 0
    rng = np.random.default_rng(1)
    shaker = rng.standard_normal(int(SR * .07)) * np.exp(-np.arange(int(SR * .07)) / SR * 70) * .006
    while k * beat < n / SR:
        mix(buf, tone(notes[k % 8], .9, .026, 5), k * beat)
        mix(buf, tone(notes[(k + 2) % 8] * 2, .3, .008, 12), (k + .5) * beat)
        mix(buf, shaker, (k + .5) * beat)
        if k % 4 == 0: mix(buf, tone(notes[k % 8] / 2, 2.8, .018, 1.4), k * beat)
        k += 1
    return buf


def build_audio(tts, lines):
    t, cues, voice = 0.6, [], []
    for scene, line, pause, event in lines:
        a, sr = tts.create(line, voice=VOICE, speed=SPEED, lang="en-us")
        assert sr == SR
        d = len(a) / SR
        cues.append(dict(scene=scene, line=line, start=t, end=t + d, event=event))
        voice.append((a, t))
        t += d + pause
    buf = music(int(t * SR))
    for a, at in voice: mix(buf, a * .9 / max(.9, np.abs(a).max()), at)
    for c in cues:
        if c["event"] and c["event"][0] in ("apple", "give", "sort"):
            mix(buf, tone(880, .5, .07, 9), c["end"] + .15)
    f = int(SR * 1.2)
    buf[-f:] *= np.linspace(1, 0, f)
    return buf.astype(np.float32), cues, t


def stamp(s, sep=","):
    ms = round(s * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02}{sep}{ms%1000:03}"


def effects(im, t, cues, scene):
    W, H = im.size
    im = im.convert("RGBA")
    for i in range(9):                                   # slow twinkles
        u = (t * .7 + i * .37) % 1
        x, y = (i * 397 + int(t * .7 + i * .37) * 211) % W, 320 + (i * 173) % int(H * .35)
        put(im, star(i), x, y, max(.05, .7 * math.sin(math.pi * u)))
    if scene == cues[-1]["scene"]:                       # confetti for the ending
        start = next(c["start"] for c in cues if c["scene"] == scene)
        d = ImageDraw.Draw(im)
        for i in range(70):
            y = (t - start) * (170 + i % 5 * 45) - (i * 67) % 900
            if not -20 < y < H: continue
            x = (i * 149) % W + 30 * math.sin(t * 3 + i)
            a = t * 5 + i
            d.line((x - 11 * math.cos(a), y - 11 * math.sin(a), x + 11 * math.cos(a), y + 11 * math.sin(a)), SPARK[i % 5], 9)
    pop = max([0] + [1 - (t - c["start"]) / .5 for c in cues if c["event"] and 0 <= t - c["start"] < .5])
    z = 1.015 + .012 * math.sin(t * .8) + .045 * math.sin(math.pi * pop)
    w, h = W / z, H / z
    x0 = (W - w) / 2 * (1 + .8 * math.sin(t * .35))
    return im.resize((W, H), Image.BILINEAR, box=(x0, (H - h) / 2, x0 + w, (H - h) / 2 + h)).convert("RGB")


def render(tts, name, lines, vertical, draw=None, out=None):
    draw, out = draw or frame, out or OUT
    audio, cues, dur = build_audio(tts, lines)
    W, H = (1080, 1920) if vertical else (1920, 1080)
    with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
        sf.write(wav.name, audio, SR)
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav.name,
            "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
            "-shortest", "-movflags", "+faststart", str(out / f"{name}.mp4")], stdin=subprocess.PIPE)
        for n in range(int(dur * FPS)):
            t = n / FPS
            scene, events = cues[0]["scene"], []
            for c in cues:
                if c["start"] - .25 <= t and c["scene"] != scene:
                    scene, events = c["scene"], []
                if c["event"] and c["start"] <= t and c["scene"] == scene:
                    events.append((*c["event"], c["start"]))
            ff.stdin.write(effects(draw(scene, t, events, vertical), t, cues, scene).tobytes())
        ff.stdin.close()
        assert ff.wait() == 0
    (out / f"{name}.srt").write_text("".join(
        f"{i}\n{stamp(c['start'])} --> {stamp(c['end'] + .3)}\n{c['line']}\n\n" for i, c in enumerate(cues, 1)))
    return cues, dur


def thumbs():
    for n in (1, 2, 3):
        im = background(1920, 1080).copy()
        if n == 1:
            put(im, friend(0), 500, 640, 2.7)
            for i, (x, y) in enumerate(((1100, 420), (1400, 420), (1700, 420), (1250, 700), (1550, 700))):
                put(im, apple(280), x, y); text(im, str(i + 1), x, y + 20, 130)
            text(im, "COUNT TO 5", 960, 150, 200, (255, 232, 110))
        elif n == 2:
            for i, x in enumerate((240, 600, 960, 1320, 1680)):
                put(im, friend(i), x, 660, 1.3); put(im, apple(210), x, 920)
            text(im, "ONE EACH!", 960, 220, 250, (255, 232, 110))
        else:
            put(im, basket(), 1200, 800, 1.6)
            for i in range(5): put(im, apple(230), 750 + i * 220, 640)
            put(im, friend(0), 340, 660, 2.2)
            text(im, "5", 1500, 250, 440, (255, 232, 110))
        im.convert("RGB").resize((1280, 720), Image.LANCZOS).save(OUT / f"thumbnail-{n}.jpg", quality=92)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", type=Path, required=True)
    ap.add_argument("--only", choices=["long", "shorts", "thumbs"])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.only in (None, "thumbs"): thumbs()
    if a.only == "thumbs": raise SystemExit
    tts = Kokoro(str(a.models / "kokoro-v1.0.onnx"), str(a.models / "voices-v1.0.bin"))
    jobs = ([("ep001-long", LONG, False)] if a.only != "shorts" else []) + \
           ([(k, v, True) for k, v in SHORTS.items()] if a.only != "long" else [])
    manifest = EP / "render-manifest.json"
    info = json.loads(manifest.read_text()) if manifest.exists() else {"outputs": {}}
    for name, lines, vertical in jobs:
        cues, dur = render(tts, name, lines, vertical)
        chapters = {}
        for c in cues: chapters.setdefault(c["scene"], 0 if not chapters else int(c["start"]))
        info["outputs"][name] = {"file": f"output/{name}.mp4", "duration_s": round(dur, 2),
            "size": "1080x1920" if vertical else "1920x1080", "fps": FPS,
            "chapters": [[f"{s//60:02}:{s%60:02}", CHAPTERS[k]] for k, s in chapters.items()] if not vertical else [],
            "cues": [{"start": round(c["start"], 2), "end": round(c["end"], 2), "scene": c["scene"], "line": c["line"]} for c in cues]}
    info.update(tools="Pillow, kokoro-onnx (voice af_heart), numpy, ffmpeg/libx264", cost_usd=0,
                status="rendered draft, not uploaded", youtube_video_id=None)
    manifest.write_text(json.dumps(info, indent=1))
