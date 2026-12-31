#!/usr/bin/env python3
"""The Inkcast face language: bean eyes with one glint, thick expressive brows, a soft-cornered
mouth and three short slanted cheek marks. Original art, drawn from curves; nothing is traced.
Usage: faces.py OUT_DIR [--sheet sheet.png] [--recipe cast/x.json]"""
import argparse, json, math, os, random, zlib
from PIL import Image, ImageDraw, ImageFont

W, H, SS = 876, 574, 3
INK = (24, 20, 22, 255)
TONGUE = (222, 98, 98, 255)
TEETH = (255, 252, 246, 255)
CHEEK = (196, 84, 74, 170)
DEFAULT = {"eye_gap": 270, "eye_w": 62, "eye_h": 88, "brow_w": 22, "mouth_w": 190, "cheeks": True}
# eyes: open|wide|happy|closed|cross|half ; brow: (inner dy, outer dy, lift) in px, +y is down
EXPRESSIONS = {
    "smile": dict(eyes="open", brow=(-2, 2, 0), mouth="smile"),
    "talk": dict(eyes="open", brow=(-4, 0, -8), mouth="talk"),
    "mad": dict(eyes="half", brow=(34, -22, 14), mouth="grit"),
    "shock": dict(eyes="wide", brow=(-6, -6, -46), mouth="o"),
    "panic": dict(eyes="wide", brow=(-34, 20, -24), mouth="wobble_open"),
    "dead": dict(eyes="cross", brow=(0, 0, 4), mouth="flat"),
    "sad": dict(eyes="open", brow=(-28, 16, 0), mouth="frown"),
    "sleepy": dict(eyes="half", brow=(4, 6, 18), mouth="small"),
    "smirk": dict(eyes="half", brow=(6, -20, -4), mouth="smirk"),
    "blink": dict(eyes="closed", brow=(-2, 2, 4), mouth="smile"),
    "worry": dict(eyes="open", brow=(-24, 8, -14), mouth="wave"),
}
STOCK_NAMES = ("smile", "talk", "mad", "shock", "panic", "dead")


def bezier(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


class Pen:
    def __init__(self, seed):
        self.im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.rng = random.Random(seed)

    def dot(self, x, y, r, c=INK):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=c)

    def stroke(self, pts, width, c=INK, taper=0.45):
        """Variable-width hand line with a slow wobble."""
        ph = self.rng.uniform(0, 6.3)
        dense = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 2))
            dense += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        dense.append(pts[-1])
        for i, (x, y) in enumerate(dense):
            t = i / max(1, len(dense) - 1)
            w = width * (taper + (1 - taper) * math.sin(math.pi * t) ** 0.6)
            self.dot(x + 1.4 * math.sin(t * 9 + ph), y + 1.4 * math.cos(t * 7 + ph), w / 2, c)

    def shape(self, pts, fill):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)

    def done(self):
        return self.im.resize((W, H), Image.LANCZOS)


def eye(p, x, y, kind, s, side):
    rx, ry = s["eye_w"] / 2, s["eye_h"] / 2
    if kind in ("open", "wide", "half"):
        if kind == "wide":
            rx, ry = rx * 1.3, ry * 1.3
        pts = [(x + rx * math.cos(a), y + ry * math.sin(a)) for a in (i / 60 * math.tau for i in range(61))]
        if kind == "half":  # flat lid across the upper part
            pts = [(px, max(py, y - ry * 0.12)) for px, py in pts]
        p.shape(pts, INK)
        if kind == "half":
            p.stroke([(x - rx - 12, y - ry * 0.12), (x + rx + 12, y - ry * 0.12)], 16)
        else:
            gx, gy, r = x + rx * 0.28, y - ry * 0.38, rx * (0.2 if kind == "wide" else 0.27)
            p.dot(gx, gy, r, TEETH)
    elif kind == "closed":
        p.stroke(bezier((x - rx - 6, y), (x, y + 34), (x + rx + 6, y)), 20)
    elif kind == "cross":
        p.stroke([(x - rx, y - rx), (x + rx, y + rx)], 20)
        p.stroke([(x + rx, y - rx), (x - rx, y + rx)], 20)


def mouth(p, cx, y, kind, s):
    w = s["mouth_w"] / 2
    if kind == "smile":
        p.stroke(bezier((cx - w, y - 10), (cx, y + 72), (cx + w, y - 10)), 24)
        for side in (-1, 1):  # soft corner ticks, part of the signature
            p.stroke([(cx + side * (w - 8), y - 28), (cx + side * (w + 14), y - 2)], 16)
    elif kind == "talk":
        top = bezier((cx - w * 0.62, y - 6), (cx, y - 30), (cx + w * 0.62, y - 6))
        bot = bezier((cx + w * 0.62, y - 6), (cx, y + 132), (cx - w * 0.62, y - 6))
        p.shape(top + bot, INK)
        p.shape(bezier((cx - 34, y + 46), (cx, y + 12), (cx + 34, y + 46)) + bezier((cx + 34, y + 46), (cx, y + 68), (cx - 34, y + 46)), TONGUE)
        p.stroke(top, 16); p.stroke(bot, 18)
    elif kind == "o":
        pts = [(cx + 48 * math.cos(a), y + 30 + 70 * math.sin(a)) for a in (i / 60 * math.tau for i in range(61))]
        p.shape(pts, INK); p.stroke(pts, 16, taper=0.8)
    elif kind == "grit":
        box = [(cx - w * 0.75, y), (cx + w * 0.75, y - 8), (cx + w * 0.62, y + 58), (cx - w * 0.62, y + 62)]
        p.shape(box, TEETH)
        p.stroke(box + [box[0]], 18, taper=0.9)
        p.stroke([(cx - w * 0.68, y + 30), (cx + w * 0.68, y + 24)], 9, taper=1)
    elif kind == "wobble_open":
        top = [(cx - w * 0.7 + i / 40 * w * 1.4, y + 10 * math.sin(i / 40 * math.tau * 2)) for i in range(41)]
        bot = bezier(top[-1], (cx, y + 150), top[0])
        p.shape(top + bot, INK); p.stroke(top, 16); p.stroke(bot, 16)
    elif kind == "frown":
        p.stroke(bezier((cx - w * 0.6, y + 50), (cx, y - 22), (cx + w * 0.6, y + 50)), 24)
    elif kind == "flat":
        p.stroke([(cx - w * 0.55, y + 22), (cx + w * 0.55, y + 18)], 22)
    elif kind == "small":
        p.stroke(bezier((cx - 30, y + 18), (cx, y + 34), (cx + 30, y + 18)), 20)
    elif kind == "smirk":
        p.stroke(bezier((cx - w * 0.6, y + 30), (cx + 20, y + 52), (cx + w * 0.75, y - 24)), 24)
        p.stroke([(cx + w * 0.62, y - 36), (cx + w * 0.86, y - 12)], 16)
    elif kind == "wave":
        p.stroke([(cx - w * 0.6 + i / 40 * w * 1.2, y + 24 + 13 * math.sin(i / 40 * math.tau * 1.5)) for i in range(41)], 20)


def face(name, style=None):
    s = dict(DEFAULT, **(style or {}))
    e = EXPRESSIONS[name]
    p = Pen(zlib.crc32(name.encode()))
    cx, ey = W / 2, 250
    inner, outer, lift = e["brow"]
    for side in (-1, 1):
        x = cx + side * s["eye_gap"] / 2
        eye(p, x, ey, e["eyes"], s, side)
        by = ey - s["eye_h"] / 2 - 56 + lift
        o = outer - (16 if name == "smirk" and side == 1 else 0)
        a, b = (x - side * 52, by + inner), (x + side * 56, by + o)
        p.stroke(bezier(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 18), b), s["brow_w"])
        if s["cheeks"]:
            chx = x + side * 62
            for k in range(3):
                p.stroke([(chx + side * k * 22 - 6, ey + 112), (chx + side * k * 22 + 6, ey + 86)], 10, CHEEK)
    mouth(p, cx, 396, e["mouth"], s)
    return p.done()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--recipe")
    ap.add_argument("--sheet")
    a = ap.parse_args()
    style = json.load(open(a.recipe)).get("face_set") if a.recipe else None
    os.makedirs(a.out, exist_ok=True)
    made = {n: face(n, style) for n in EXPRESSIONS}
    for n, im in made.items():
        im.save(os.path.join(a.out, n + ".png"))
    if a.sheet:
        sheet = Image.new("RGB", (4 * 440, 3 * 320), (245, 236, 218))
        d = ImageDraw.Draw(sheet)
        for i, (n, im) in enumerate(made.items()):
            x, y = i % 4 * 440, i // 4 * 320
            small = im.resize((420, 275), Image.LANCZOS)
            sheet.paste(small, (x + 10, y + 5), small)
            d.text((x + 16, y + 288), n, fill=(40, 30, 30), font=ImageFont.load_default(size=26))
        sheet.save(a.sheet)


if __name__ == "__main__":
    main()
