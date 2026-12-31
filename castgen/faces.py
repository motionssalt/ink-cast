#!/usr/bin/env python3
"""The Inkcast face language: white outlined eyes with small dot pupils and working lids, thin
expressive brows with tension lines, many mouth shapes, and comic marks (blush, sweat, tears,
shade, sparkles). Original art drawn from curves; nothing is traced.
Usage: faces.py OUT_DIR [--sheet sheet.png] [--recipe cast/x.json]"""
import argparse, json, math, os, random, zlib
from PIL import Image, ImageDraw, ImageFont

W, H, SS = 876, 574, 3
INK = (24, 20, 22, 255)
WHITE = (255, 253, 249, 255)
TONGUE = (214, 104, 104, 255)
DEFAULT = {"eye_gap": 320, "eye_w": 222, "eye_h": 180, "brow_w": 22, "mouth_w": 350,
           "line": 15, "cheeks": True}
CX, EY, MY = W / 2, 218, 436
STOCK_NAMES = ("smile", "talk", "mad", "shock", "panic", "dead")
STORY_NAMES = ("sad", "sleepy", "smirk", "blink", "worry")


def E(kind="open", top=(-1, -1), bot=(1, 1), pupil=(0, 0, 13), size=1.0, **kw):
    """One eye. top/bot are lid heights at the (outer, inner) corner, -1 = top, 1 = bottom."""
    return dict(kind=kind, top=top, bot=bot, pupil=pupil, size=size, **kw)


def X(eyes, brow, mouth, extra=(), right=None, rbrow=None):
    """brow = (outer, middle, inner) heights relative to the eye centre, negative is up."""
    return dict(eyes=eyes, brow=brow, mouth=mouth, extra=tuple(extra), right=right, rbrow=rbrow)


EXPRESSIONS = {
    # engine names
    "smile": X(E(), (-108, -140, -122), "smile"),
    "talk": X(E(), (-114, -146, -128), "talk"),
    "mad": X(E(top=(-.75, .05), pupil=(.1, .2, 11)), (-150, -108, -46), "snarl", ["tension"]),
    "shock": X(E(size=1.12, pupil=(0, 0, 9)), (-136, -170, -162), "gape"),
    "panic": X(E(size=1.1, pupil=(.2, 0, 8)), (-112, -150, -166), "yelp", ["sweat"]),
    "dead": X(E("cross"), (-100, -104, -100), "flat"),
    # story extras
    "sad": X(E(top=(-.3, -.8), pupil=(0, .35, 14)), (-86, -120, -146), "frown", ["tension"]),
    "sleepy": X(E(top=(.1, .1), bot=(.85, .85), pupil=(0, .4, 12)), (-86, -94, -84), "small", ["bags"]),
    "smirk": X(E(top=(-.1, .1), pupil=(.45, .25, 12)), (-96, -112, -82), "smirk", [],
               rbrow=(-146, -156, -104)),
    "blink": X(E("shut"), (-100, -122, -106), "smile"),
    "worry": X(E(pupil=(-.2, .1, 11)), (-90, -126, -156), "wave", ["tension"]),
    # the 5 x 5 range: rows 1-5 by columns A-E
    "curious": X(E(size=1.05), (-116, -166, -150), "grin_flat", ["question"],
                 E(size=.92), (-112, -130, -104)),
    "laugh": X(E("arc_up"), (-122, -138, -130), "laugh", ["ticks", "tension"]),
    "cringe": X(E(top=(-.15, -.15), bot=(.55, .55), pupil=(.55, .1, 13)), (-118, -108, -76), "teeth",
                ["tension", "bags"]),
    "smug": X(E(top=(-.25, -.25), bot=(.7, .7), pupil=(.1, 0, 13)), (-100, -126, -104), "purse",
              ["tension"]),
    "nervous": X(E(size=1.14, pupil=(.72, .2, 9)), (-112, -166, -152), "tooth_open",
                 ["sweat", "sweat2", "tension"]),
    "excited": X(E(size=1.08, pupil=(.1, .1, 11)), (-156, -132, -92), "beam", ["sparkle", "blush2"]),
    "flustered": X(E(size=1.08, pupil=(.3, 0, 12)), (-96, -136, -154), "wobble", ["blush"]),
    "horrified": X(E(size=1.16, pupil=(0, 0, 17, "ring")), (-132, -158, -154), "grimace",
                   ["shade", "sweat", "sweat2", "blush"]),
    "bashful": X(E(top=(-.2, -.3), bot=(.7, .7), pupil=(.55, .15, 17)), (-90, -124, -122), "grin",
                 ["blush", "blush_more", "tension"]),
    "furious_blush": X(E(top=(-.6, .25), pupil=(.3, .15, 11)), (-158, -110, -40), "snarl",
                       ["tension", "blush", "sweat", "shake"]),
    "suspicious": X(E(top=(-.25, .05), bot=(.75, .75), pupil=(-.6, .25, 17)), (-108, -124, -72), "pout",
                    ["tension"]),
    "annoyed": X(E(top=(-.05, .2), bot=(.55, .55), pupil=(.1, .25, 14)), (-92, -88, -58), "flat_low",
                 ["tension", "bags"]),
    "uneasy": X(E(top=(.0, -.35), bot=(.65, .65), pupil=(.35, .3, 13)), (-86, -112, -128), "grimace",
                ["tension", "sweat", "sweat2", "bags"]),
    "concerned": X(E(size=1.04, pupil=(0, -.05, 10)), (-96, -148, -166), "flat", ["tension", "bags"]),
    "crying": X(E(top=(-.1, -.3), bot=(.45, .45), pupil=(.1, .2, 14)), (-106, -104, -74), "sob",
                ["tension", "tears", "blush"]),
    "manic": X(E(size=1.16, pupil=(.1, 0, 9)), (-166, -118, -56), "laugh",
               ["tension", "sweat", "shake", "bags"], E(size=.86, top=(-.5, 0), pupil=(.1, 0, 9))),
    "cackle": X(E(top=(-.3, -.3), bot=(.3, .3), pupil=(.15, 0, 10)), (-108, -144, -130), "beam",
                ["tension", "bags", "blush2"]),
    "joy": X(E("arc_up"), (-108, -168, -126), "big_smile", ["blush2"]),
    "sly": X(E(top=(-.2, .05), bot=(.6, .6), pupil=(0, .1, 11)), (-146, -118, -84), "sly",
             ["tension", "bags"]),
    "content": X(E(top=(-.15, -.15), bot=(.4, .4), pupil=(.25, 0, 22)), (-116, -134, -122), "soft",
                 ["blush2"]),
    "startled": X(E(size=.98, pupil=(.3, .05, 34, "glint")), (-124, -150, -126), "tiny", ["ticks_low"]),
    "unimpressed": X(E(top=(0, 0), bot=(.6, .6), pupil=(0, .25, 12)), (-78, -82, -80), "slot"),
    "strain": X(E("squeeze"), (-124, -84, -30), "knot", ["tension", "sweat"]),
    "sigh": X(E("arc_down"), (-100, -128, -146), "breath", ["tension"]),
    "wicked": X(E(top=(-.55, .2), bot=(.65, .65), pupil=(.1, .15, 11)), (-154, -104, -50), "wicked",
                ["tension"]),
}


def bezier(p0, p1, p2, n=36):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def arc(a, b, sag):
    """Curve from a to b whose middle sits `sag` px below the straight line."""
    return bezier(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 2 * sag), b)


class Pen:
    def __init__(self, seed, line):
        self.im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.rng = random.Random(seed)
        self.line = line

    def dot(self, x, y, r, c=INK):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=c)

    def stroke(self, pts, width=None, c=INK, taper=0.45):
        """Variable-width hand line with a slight wobble."""
        width = width or self.line
        ph = self.rng.uniform(0, 6.3)
        dense = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 1.5))
            dense += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        dense.append(pts[-1])
        for i, (x, y) in enumerate(dense):
            t = i / max(1, len(dense) - 1)
            w = width * (taper + (1 - taper) * math.sin(math.pi * t) ** 0.6)
            self.dot(x + .9 * math.sin(t * 9 + ph), y + .9 * math.cos(t * 7 + ph), w / 2, c)

    def shape(self, pts, fill=WHITE):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=fill)

    def blob(self, pts, fill=WHITE, width=None):
        self.shape(pts, fill)
        self.stroke(pts + [pts[0]], width, taper=.85)

    def done(self):
        return self.im.resize((W, H), Image.LANCZOS)


def eye(p, x, y, e, s, side):
    """side is -1 (viewer's left) or 1; the inner corner faces the nose."""
    rx, ry = s["eye_w"] / 2 * e["size"], s["eye_h"] / 2 * e["size"]
    inx = -side  # direction of the inner corner
    k = e["kind"]
    if k == "arc_up":
        p.stroke(arc((x - rx * .85, y + 20), (x + rx * .85, y + 20), -36), p.line * 1.5)
    elif k in ("arc_down", "shut"):
        p.stroke(arc((x - rx * .8, y - 6), (x + rx * .8, y - 6), 28), p.line * 1.4)
    elif k == "squeeze":
        tip = (x + inx * rx * .9, y + 14)
        p.stroke(arc((x - inx * rx, y - 30), tip, 6), p.line * 1.5)
        p.stroke(arc((x - inx * rx, y + 40), tip, 4), p.line)
        p.stroke([(x - inx * rx * .9, y - 2), (x + inx * rx * .2, y + 16)], p.line * .6)
    elif k == "cross":
        for d in (1, -1):
            p.stroke([(x - 46, y - 46 * d), (x + 46, y + 46 * d)], p.line * 1.4)
    else:
        upper, lower = [], []
        for i in range(61):
            u = i / 60 * 2 - 1  # -1 left .. 1 right
            px, h = x + u * rx, math.sqrt(max(0, 1 - u * u))
            t = (u * inx + 1) / 2  # 0 outer .. 1 inner
            lid_t = e["top"][0] + (e["top"][1] - e["top"][0]) * t
            lid_b = e["bot"][0] + (e["bot"][1] - e["bot"][0]) * t
            bow = 1 - u * u  # lids are curved, not ruled
            lid_t, lid_b = lid_t - .1 * bow * (lid_t > -1), lid_b + .2 * bow * (lid_b < 1)
            yt, yb = max(-h, lid_t), min(h, lid_b)
            if yb < yt:
                yt = yb = (yt + yb) / 2
            upper.append((px, y + yt * ry))
            lower.append((px, y + yb * ry))
        p.shape(upper + lower[::-1])
        pu = e["pupil"]
        r = pu[2]
        top_y, bot_y = (sum(e["top"]) / 2 - .08) * ry, (sum(e["bot"]) / 2 + .18) * ry
        dx = x + pu[0] * (rx - r - p.line)
        dy = y + max(top_y + r * .6, min(bot_y - r * .6, pu[1] * ry))
        p.dot(dx, dy, r)
        if "ring" in pu:
            p.dot(dx, dy, r * .55, WHITE)
        if "glint" in pu:
            p.dot(dx + r * .35, dy - r * .4, r * .25, WHITE)
        p.stroke(upper, p.line * (1.55 if e["top"][0] > -1 else 1.05))
        p.stroke(lower, p.line * .9)
        # Close the tapered outline at both corners so skin tint cannot bleed in.
        for corner in (0, -1):
            a, b = upper[corner], lower[corner]
            p.stroke([a, b], p.line, taper=1)
            p.dot(*a, p.line * .45)
            p.dot(*b, p.line * .45)


def mouth(p, cx, y, kind, s):
    w = s["mouth_w"] / 2
    L = p.line
    at = lambda dx, dy: (cx + dx * w, y + dy)

    def teeth(top, bot, n=4):
        p.shape(top + bot[::-1])
        for i in range(1, n):
            j = int(i / n * (len(top) - 1))
            p.stroke([top[j], bot[j]], L * .55, taper=1)
        p.stroke(top, L * 1.1)
        p.stroke(bot, L * .9)
        p.stroke([top[0], bot[0]], L * .8, taper=.8)
        p.stroke([top[-1], bot[-1]], L * .8, taper=.8)

    def open_mouth(a, b, lift, drop, tongue=True, band=False):
        top, bot = arc(a, b, lift), arc(a, b, drop)
        p.shape(top + bot[::-1], INK if band else WHITE)
        if band:  # upper teeth then tongue inside a dark mouth
            under = arc(a, b, lift + (drop - lift) * .3)
            p.shape(top + under[::-1])
            if tongue:
                lo = bot[9:-9]
                p.shape(arc(lo[0], lo[-1], -drop * .12) + lo[::-1], TONGUE)
        p.stroke(top, L)
        p.stroke(bot, L * 1.15)

    if kind == "smile":
        p.stroke(arc(at(-.7, -8), at(.7, -14), 34))
        p.stroke([at(.64, -28), at(.82, -6)], L * .7)
    elif kind == "talk":
        open_mouth(at(-.55, -20), at(.55, -24), 4, 74, band=True)
    elif kind == "snarl":
        top = bezier(at(-.65, 2), at(-.2, -44), at(.68, 30))
        bot = bezier(at(-.65, 40), at(0, 24), at(.68, 42))
        teeth(top, bot, 3)
    elif kind == "gape":
        p.blob([(cx + 70 * math.cos(a), y + 6 + 62 * math.sin(a)) for a in (i / 40 * math.tau for i in range(40))], INK)
    elif kind == "yelp":
        p.blob([at(-.3, 40), at(.14, -34), at(.34, 46)], INK)
        p.shape([at(-.14, 22), at(.12, -10), at(.17, 8)])
    elif kind == "tooth_open":
        p.blob([at(-.18, 30), at(.28, -34), at(.42, 44)], INK)
        p.shape([at(.0, 8), at(.26, -20), at(.29, -2)])
    elif kind == "flat":
        p.stroke(arc(at(-.45, 14), at(.45, 8), -4))
    elif kind == "flat_low":
        p.stroke(arc(at(-.55, 20), at(.55, 8), -8))
        p.stroke([at(-.2, 46), at(.2, 42)], L * .6)
    elif kind == "frown":
        p.stroke(arc(at(-.5, 38), at(.5, 34), -36))
    elif kind == "small":
        p.stroke(arc(at(-.22, 8), at(.22, 8), 12))
    elif kind == "smirk":
        p.stroke(bezier(at(-.55, 14), at(.15, 46), at(.72, -34)))
        p.stroke([at(.62, -44), at(.84, -18)], L * .7)
    elif kind == "wave":
        p.stroke([at(-.55 + i / 40 * 1.1, 14 + 12 * math.sin(i / 40 * math.tau * 1.5)) for i in range(41)])
    elif kind == "grin_flat":
        a, b = at(-.5, 2), at(.55, -26)
        open_mouth(a, b, 14, 48, tongue=False)
    elif kind == "laugh":
        open_mouth(at(-.9, -34), at(.9, -48), 30, 118, band=True)
    elif kind == "teeth":
        teeth(arc(at(-.85, 2), at(.85, -4), -8), arc(at(-.85, 34), at(.85, 28), 10), 5)
    elif kind == "purse":
        p.stroke([at(-.5, 18), at(-.2, 14), at(.1, 2), at(.48, -18)])
        p.stroke(arc(at(.44, -38), at(.62, -10), -8), L * .6)
        p.stroke([at(-.36, 46), at(-.16, 40), at(-.06, 44)], L * .6)
    elif kind == "beam":
        a, b = at(-.6, -34), at(.6, -38)
        top, bot = arc(a, b, 6), bezier(a, at(.02, 205), b)
        p.shape(top + bot[::-1])
        p.stroke(top, L)
        p.stroke(bot, L)
    elif kind == "wobble":
        p.stroke([at(-.62, 26), at(-.38, 36), at(-.05, 18), at(.3, 14), at(.62, -10)])
        p.stroke([at(.56, -22), at(.7, -2)], L * .6)
    elif kind == "grimace":
        open_mouth(at(-.55, 30), at(.55, 28), -36, 6, tongue=False)
        p.stroke(arc(at(-.45, 14), at(.45, 12), -26), L * .6)
    elif kind == "grin":
        open_mouth(at(-.72, -26), at(.72, -34), 24, 90, band=True)
    elif kind == "pout":
        p.stroke(arc(at(-.42, 28), at(.38, 30), -18))
        p.stroke([at(-.28, 46), at(.02, 44)], L * .6)
    elif kind == "sob":
        p.stroke([at(-.7, 40), at(-.35, 6), at(-.05, -4), at(.3, 8), at(.7, 36)])
        p.stroke([at(-.24, 34), at(.05, 28), at(.2, 34)], L * .6)
    elif kind == "big_smile":
        p.stroke(bezier(at(-.85, -44), at(0, 140), at(.85, -52)), L * 1.15)
        for d in (-1, 1):
            p.stroke(arc(at(d * .96, -50), at(d * .74, -56), -6), L * .7)
    elif kind == "sly":
        teeth(arc(at(-.62, -4), at(.7, -12), 30), arc(at(-.62, -4), at(.7, -12), 56), 2)
    elif kind == "soft":
        p.stroke(arc(at(-.5, -4), at(.48, -10), 28))
    elif kind == "tiny":
        p.stroke(arc(at(.02, 24), at(.45, 20), -6))
    elif kind == "slot":
        teeth(arc(at(-.5, 6), at(.5, 4), -4), arc(at(-.5, 34), at(.5, 32), 2), 1)
    elif kind == "knot":
        p.stroke(arc(at(-.42, 36), at(.2, 32), -18))
        p.stroke(arc(at(-.3, 52), at(.0, 52), -6), L * .6)
        p.stroke([at(-.56, 22), at(-.48, 36)], L * .6)
    elif kind == "breath":
        open_mouth(at(-.3, 30), at(.3, 28), -34, 8, tongue=False)
    elif kind == "wicked":
        a, b = at(-.75, -26), at(.75, -10)
        top, bot = arc(a, b, 30), bezier(a, at(-.05, 118), b)
        p.shape(top + bot[::-1])
        p.shape([at(-.1, 36), at(.25, 34), at(.08, 54)], INK)
        p.stroke(top, L)
        p.stroke(bot, L * 1.2)
    else:
        raise ValueError("unknown mouth " + kind)


def drop(p, x, y, r=16):
    """A sweat or tear drop, point upward."""
    pts = [(x, y - r * 2.4)] + [(x + r * math.cos(a), y + r * math.sin(a))
                                for a in (math.radians(-15 + i * 7) for i in range(31))]
    p.blob(pts, width=p.line * .65)


def extra(p, name, s):
    L, g = p.line, s["eye_gap"] / 2
    left, right = CX - g, CX + g
    if name == "tension":
        for dx, lean, n in ((-22, -5, 44), (0, 4, 56), (22, 9, 32)):
            p.stroke([(CX + dx - lean, EY - 140), (CX + dx + lean, EY - 140 + n)], L * .6)
    elif name == "bags":
        for x in (left, right) if s.get("_bag_both", True) else (right,):
            p.stroke(arc((x - 48, EY + 82), (x + 42, EY + 86), 10), L * .55)
    elif name in ("blush", "blush_more"):
        dy, xs = (118, (-180, -148, -116, 108, 140, 172)) if name == "blush" else (112, range(-90, 100, 36))
        for x in xs:
            p.stroke([(CX + x - 18, EY + dy + 30), (CX + x + 18, EY + dy - 14)], L * .4)
    elif name == "blush2":
        for x in (left - 34, left, right, right + 34):
            p.stroke([(x - 14, EY + 134), (x + 10, EY + 104)], L * .55)
    elif name == "sweat":
        drop(p, CX + 88, 60, 14)
        drop(p, right + 126, 340, 17)
    elif name == "sweat2":
        drop(p, left - 118, 370, 17)
        drop(p, CX - 92, 520, 13)
    elif name == "tears":
        for x in (left + 34, right - 34):
            side_l = [(x - 9 - 5 * (i / 20) + 6 * math.sin(i / 20 * 5), EY + 40 + i * 7) for i in range(21)]
            side_r = [(px + 18 + 10 * (i / 20), py) for i, (px, py) in enumerate(side_l)]
            end, ey = (side_l[-1][0] + side_r[-1][0]) / 2, side_l[-1][1]
            tip = bezier(side_l[-1], (end, ey + 34), side_r[-1])
            p.shape(side_l + tip + side_r[::-1])
            p.stroke(side_l + tip + side_r[::-1], L * .65, taper=.85)
        drop(p, right + 104, 500, 14)
    elif name == "shade":
        for i in range(19):
            x = 118 + i * 34
            top = 24 + 3 * (i - 9) ** 2 * .6
            p.stroke([(x, top + 170), (x + 82, top)], L * .3)
    elif name == "sparkle":
        for x, y, r in ((54, 120, 44), (48, 238, 36)):
            pts = []
            for i in range(9):
                a, rr = i * math.pi / 4, r if i % 2 == 0 else r * .28
                pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
            p.blob(pts[:-1], width=L * .7)
    elif name == "question":
        p.stroke(bezier((36, 64), (66, 10), (86, 58)) + bezier((86, 58), (92, 84), (64, 104)) + [(66, 124)])
        p.dot(68, 154, L * .8)
    elif name in ("ticks", "ticks_low"):
        x, y = (44, 80) if name == "ticks" else (30, 330)
        for i in range(3 if name == "ticks" else 2):
            p.stroke([(x + i * 26, y + i * 4), (x + 22 + i * 26, y - 40 + i * 4)], L * .7)
    elif name == "shake":
        for x, y in ((W - 40, 190), (W - 24, 260)):
            p.stroke(bezier((x - 14, y - 44), (x + 16, y - 16), (x - 4, y + 22)), L * .7)
    else:
        raise ValueError("unknown mark " + name)


def style_for(recipe):
    """Face style from a cast recipe: its face_set, with heavier ink on dark skin so it still reads."""
    style = dict(recipe.get("face_set") or {})
    skin = (recipe.get("skin") or "").lstrip("#")
    if len(skin) == 6:
        r, g, b = (int(skin[i:i + 2], 16) for i in (0, 2, 4))
        if .299 * r + .587 * g + .114 * b < 120:
            style["line"] = style.get("line", DEFAULT["line"]) * 1.3
            style["brow_w"] = style.get("brow_w", DEFAULT["brow_w"]) * 1.2
    return style


def face(name, style=None):
    s = dict(DEFAULT, **(style or {}))
    e = EXPRESSIONS[name]
    p = Pen(zlib.crc32(name.encode()), s["line"])
    if "shade" in e["extra"]:
        extra(p, "shade", s)
    for side in (-1, 1):
        x = CX + side * s["eye_gap"] / 2
        eye(p, x, EY, (side > 0 and e["right"]) or e["eyes"], s, side)
        o, m, i = (side > 0 and e["rbrow"]) or e["brow"]
        half = s["eye_w"] * .46
        outer, inner = (x + side * half, EY + o), (x - side * half * .9, EY + i)
        p.stroke(arc(outer, inner, m - (o + i) / 2), s["brow_w"] * .9)
    mouth(p, CX, MY, e["mouth"], s)
    for n in e["extra"]:
        if n != "shade":
            extra(p, n, dict(s, _bag_both=not e["right"]))
    # signature: two tiny ticks under the viewer's-left eye when no other blush is present
    if s["cheeks"] and not any(n.startswith("blush") or n == "tears" for n in e["extra"]):
        for k in range(2):
            x = CX - s["eye_gap"] / 2 - 70 + k * 22
            p.stroke([(x - 6, EY + 132), (x + 6, EY + 110)], p.line * .45)
    return p.done()


GRID = ("curious laugh cringe smug nervous excited flustered horrified bashful furious_blush "
        "suspicious annoyed uneasy concerned crying manic cackle joy sly content "
        "startled unimpressed strain sigh wicked").split()


def sheet(made, names, path, cols=5):
    """Contact sheet with each face inside a head circle."""
    cw, ch = 330, 360
    out = Image.new("RGB", (cols * cw, math.ceil(len(names) / cols) * ch), (247, 240, 226))
    d = ImageDraw.Draw(out)
    for i, n in enumerate(names):
        x, y = i % cols * cw, i // cols * ch
        d.ellipse([x + 10, y + 10, x + 320, y + 320], fill=(255, 255, 255), outline=INK[:3], width=4)
        small = made[n].resize((300, 197), Image.LANCZOS)
        out.paste(small, (x + 15, y + 68), small)
        d.text((x + 165, y + 340), n, fill=(40, 30, 30), font=ImageFont.load_default(size=24), anchor="mm")
    out.save(path, quality=88)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--recipe")
    ap.add_argument("--sheet")
    a = ap.parse_args()
    style = None
    if a.recipe:
        with open(a.recipe) as fh:
            style = style_for(json.load(fh))
    os.makedirs(a.out, exist_ok=True)
    made = {n: face(n, style) for n in EXPRESSIONS}
    for n, im in made.items():
        im.save(os.path.join(a.out, n + ".png"))
    if a.sheet:
        sheet(made, GRID, a.sheet)
        stem, ext = os.path.splitext(a.sheet)
        sheet(made, list(STOCK_NAMES + STORY_NAMES), stem + "_engine" + ext, cols=4)


if __name__ == "__main__":
    main()
