"""Original block characters: JSON recipe + pose + expression -> RGBA sprite.
Units are logical pixels at camera zoom 1; feet are at (0, 0), y grows downward.
Characters are drawn facing right and mirrored for facing left."""
import json, math, os, random
from PIL import Image, ImageDraw

INK = (28, 22, 30, 255)
ROOT = os.path.join(os.path.dirname(__file__), "..", "cast")
EXPRESSIONS = ["neutral", "talk_a", "talk_o", "smile", "mad", "shock", "panic", "sad", "blink"]
VIEWS = ["three_quarter", "side", "front"]

def shade(c, f=0.72):
    # one cool shadow tone: darken and push slightly to blue
    return (int(c[0] * f), int(c[1] * f), min(255, int(c[2] * f + 14)))

def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def load(cid):
    with open(os.path.join(ROOT, cid + ".json")) as f:
        return json.load(f)

SKINS = ["#5a3424", "#6b3f2a", "#7d4a2f", "#8f5a3a", "#a56c45", "#b97f55", "#4a2a1e"]
CLOTHS = ["#d94f3d", "#2f7dc0", "#e9b535", "#3d9b68", "#8e4fb0", "#e8762c", "#1f8f95", "#c43f76", "#f0e6d2", "#44506b"]

def crowd(seed):
    """Unlimited NPCs recombined from parts, deterministic per seed."""
    r = random.Random(seed)
    return {"id": "npc%d" % seed, "skin": r.choice(SKINS), "top": r.choice(CLOTHS), "bottom": r.choice(CLOTHS),
            "shoes": "#2b2622", "hair": r.choice(["short", "afro", "braids", "gele", "cap", "fila", "bun"]),
            "hair_color": "#1d1512", "accent": r.choice(CLOTHS), "height": r.uniform(0.86, 1.04),
            "width": r.uniform(0.9, 1.15), "skirt": r.random() < 0.4, "extras": []}

class Pen:
    def __init__(self, img, s, ox, oy):
        self.d, self.s, self.ox, self.oy = ImageDraw.Draw(img), s, ox, oy

    def xy(self, p):
        return (self.ox + p[0] * self.s, self.oy + p[1] * self.s)

    def poly(self, pts, fill, ink=4.6):
        q = [self.xy(p) for p in pts]
        self.d.polygon(q, fill=fill)
        if ink:
            self.d.line(q + q[:2], fill=INK, width=max(1, int(ink * self.s)), joint="curve")

    def rect(self, x0, y0, x1, y1, fill, ink=4.6):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, ink)

    def line(self, a, b, w, fill=INK):
        self.d.line([self.xy(a), self.xy(b)], fill=fill, width=max(1, int(w * self.s)))

def seg(a, ang, length):
    """End of a limb from a; angle in degrees, 0 = straight down, positive = forward."""
    r = math.radians(ang)
    return (a[0] + math.sin(r) * length, a[1] + math.cos(r) * length)

def limb(pen, a, b, w, color):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    px, py = uy, -ux  # perpendicular, +x when the limb hangs down
    h = w / 2
    a2, b2 = (a[0] - ux * 3, a[1] - uy * 3), (b[0] + ux * 3, b[1] + uy * 3)
    def p(c, k):
        return (c[0] + px * k, c[1] + py * k)
    pen.poly([p(a2, h), p(b2, h), p(b2, -h), p(a2, -h)], color)
    pen.poly([p(a2, -h * 0.25), p(b2, -h * 0.25), p(b2, -h), p(a2, -h)], shade(color), 0)
    pen.line(p(a2, -h), p(b2, -h), 4.6)

def hand(pen, wrist, ang, skin, grip=None):
    """A block mitten, deliberately bigger than the forearm, with a thumb; grip='point' adds a finger."""
    c = seg(wrist, ang, 18)
    r = math.radians(ang)
    ux, uy = math.sin(r), math.cos(r)
    px, py = uy, -ux
    def p(u, v):
        return (c[0] + ux * u + px * v, c[1] + uy * u + py * v)
    if grip == "point":
        pen.poly([p(8, 2), p(42, 2), p(42, 15), p(8, 15)], skin, 4)
    pen.poly([p(-19, -18), p(19, -18), p(19, 18), p(-19, 18)], skin)
    pen.poly([p(-19, -18), p(19, -18), p(19, -7), p(-19, -7)], shade(skin), 0)
    pen.poly([p(-10, 14), p(12, 16), p(12, 29), p(-10, 27)], skin, 4)

def face(pen, expr, x0, y0, w, h, skin, view):
    u, v = w / 16.0, h / 16.0
    def r(cx, cy, cw, ch, fill, ink=0):
        pen.rect(x0 + cx * u, y0 + cy * v, x0 + (cx + cw) * u, y0 + (cy + ch) * v, fill, ink)
    white, dark, lip = (250, 248, 240), (30, 20, 24), (120, 38, 44)
    eyes = [9.2] if view == "side" else [3.0, 9.6]
    for i, ex in enumerate(eyes):
        inner = 1 if (i == 0 and len(eyes) == 2) else -1  # direction towards the nose
        if expr == "blink":
            r(ex, 7.6, 3.6, .7, dark)
        elif expr == "smile":
            r(ex, 7.2, 3.6, .8, dark); r(ex - .3, 7.9, .9, .8, dark); r(ex + 3, 7.9, .9, .8, dark)
        else:
            tall = 4.2 if expr in ("shock", "panic") else 3.2
            top = 8.8 - tall if expr not in ("shock", "panic") else 5.2
            if expr == "mad":
                top, tall = 6.8, 2.2
            r(ex, top, 3.6, tall, white, 2.4)
            pw = 1.1 if expr in ("shock", "panic") else 1.8
            r(ex + 1.9 - pw / 2 + (0.4 if view != "front" else 0), top + tall - pw - .4, pw, pw, dark)
        # eyebrows: two blocks whose heights give the emotion
        left_h, right_h = {"mad": (4.6, 6.2), "sad": (5.4, 3.8), "panic": (4.6, 2.6), "shock": (2.8, 2.8),
                           "smile": (4.6, 4.6)}.get(expr, (4.6, 4.6))
        outer_y, inner_y = left_h, right_h
        bx = ex - .2
        a, b = (outer_y, inner_y) if inner == 1 else (inner_y, outer_y)
        pen.line((x0 + bx * u, y0 + a * v), (x0 + (bx + 4) * u, y0 + b * v), 7, dark)
    mx = 9.6 if view == "side" else 5.2
    mw = 4.0 if view == "side" else 5.8
    if expr in ("neutral", "blink"):
        r(mx + .6, 12.4, mw - 1.2, .8, lip)
    elif expr == "talk_a":
        r(mx + .6, 11.6, mw - 1.2, 2.6, lip, 2.4); r(mx + 1.1, 11.7, mw - 2.2, .7, white)
    elif expr == "talk_o":
        r(mx + 1.4, 11.8, mw - 2.8, 2.0, lip, 2.4)
    elif expr == "smile":
        r(mx, 11.6, mw, 2.2, lip, 2.4); r(mx + .5, 11.7, mw - 1, .8, white); r(mx - .7, 11.0, .9, .9, lip); r(mx + mw - .2, 11.0, .9, .9, lip)
    elif expr == "mad":
        r(mx, 11.8, mw, 2.0, white, 2.8); pen.line((x0 + mx * u, y0 + 12.8 * v), (x0 + (mx + mw) * u, y0 + 12.8 * v), 2.5, dark)
    elif expr == "shock":
        r(mx + 1.2, 11.2, mw - 2.4, 3.8, lip, 2.8)
    elif expr == "panic":
        r(mx, 11.4, mw, 3.2, lip, 2.8); r(mx + .4, 11.6, mw - .8, .8, white); r(14.4, 3, 1.2, 2.2, (120, 190, 240), 2)
    elif expr == "sad":
        r(mx + .8, 12.0, mw - 1.6, .8, lip); r(mx, 12.8, 1, 1, lip); r(mx + mw - 1, 12.8, 1, 1, lip)
        r(eyes[-1] + 2.4, 9.4, 1.0, 2.2, (130, 200, 250), 1.5)

def head(pen, c, cx, by, expr, view, tilt):
    skin, hc = rgb(c["skin"]), rgb(c["hair_color"])
    acc = rgb(c.get("accent", "#d94f3d"))
    w, h = (112, 128) if view == "side" else (138, 128)
    x0, x1, y0 = cx - w / 2 + 6, cx + w / 2 + 6, by - h
    depth = {"three_quarter": 30, "side": 26, "front": 0}[view]
    style = c.get("hair", "short")
    if style == "afro":
        pen.rect(x0 - depth - 20, y0 - 38, x1 + 14, y0 + 74, hc)
    if style == "braids":
        for k in range(3):
            pen.rect(x0 - depth - 16 + k * 17, y0 + 20, x0 - depth - 2 + k * 17, by + 44 - k * 10, hc)
    if depth:
        pen.poly([(x0 - depth, y0 + 10), (x0, y0), (x0, by), (x0 - depth, by - 8)], shade(skin))
        pen.rect(x0 - depth * .65, y0 + 58, x0 - depth * .2, y0 + 86, skin, 3.4)  # ear
    pen.rect(x0, y0, x1, by, skin)
    face(pen, expr, x0, y0, w, h, skin, view)
    top = lambda lift, inset=0: [(x0 - depth, y0 + 10 - lift), (x0 + inset, y0 - lift), (x1 - inset, y0 - lift)]
    side_hair = lambda to: depth and pen.poly([(x0 - depth, y0 + 8), (x0, y0 - 2), (x0, y0 + to), (x0 - depth, y0 + to + 6)], shade(hc))
    if style in ("short", "bun", "braids", "afro"):
        side_hair(52)
        pen.poly(top(16) + [(x1, y0 + 24), (x0, y0 + 24)], hc)
        if style == "bun":
            pen.rect(x0 - 10, y0 - 56, x0 + 46, y0 - 12, hc)
    elif style == "gele":
        side_hair(30)
        pen.poly([(x0 - depth - 8, y0 - 8), (x1 + 6, y0 - 16), (x1 + 4, y0 + 24), (x0 - depth - 4, y0 + 30)], acc)
        pen.poly([(x0 - 20, y0 - 14), (x0 + 16, y0 - 82), (x1 - 40, y0 - 50), (x1 + 16, y0 - 70), (x1 - 4, y0 - 12)], acc)
        pen.line((x0 + 24, y0 - 20), (x0 + 36, y0 - 62), 4)
    elif style == "cap":
        side_hair(46)
        pen.rect(x0 - depth, y0 - 26, x1, y0 + 22, acc)
        pen.rect(x1 - 24, y0 + 8, x1 + 38, y0 + 24, shade(acc))
    elif style == "fila":
        side_hair(40)
        pen.poly([(x0 - depth, y0 + 20), (x0 - depth + 4, y0 - 30), (x0 + 40, y0 - 50), (x1 - 2, y0 - 34), (x1, y0 + 20)], acc)
        pen.rect(x0 - depth, y0 + 4, x1, y0 + 20, shade(acc))
    elif style == "bald":
        side_hair(58)
    ex = c.get("extras", [])
    if "beard" in ex:
        pen.poly([(x0, by - 34), (x0 + 22, by - 8), (x1 - 4, by - 8), (x1, by - 34), (x1, by + 16), (x0 + 6, by + 16)], hc)
    if "glasses" in ex or "shades" in ex:
        u, v = w / 16, h / 16
        for e in ([9.0] if view == "side" else [2.6, 9.4]):
            box = (x0 + e * u, y0 + 5.2 * v, x0 + (e + 4.4) * u, y0 + 9.4 * v)
            if "shades" in ex:
                pen.rect(*box, (24, 26, 40), 4)
                pen.line((box[0] + 6, box[1] + 8), (box[0] + 16, box[1] + 4), 4, (170, 190, 230))
            else:
                pen.d.rectangle([pen.xy(box[:2]), pen.xy(box[2:])], outline=INK, width=max(1, int(4 * pen.s)))
        pen.line((x0 - depth * .5, y0 + 60), (x0 + 2.6 * w / 16, y0 + 56), 4)

DEFAULT_POSE = {"lean": 0, "head": 0, "arm_b": (-6, 4), "arm_f": (8, 10), "leg_b": (-4, 0), "leg_f": (4, 0),
                "bob": 0, "lift": 0, "sit": 0, "grip": None, "hold": None, "rot": 0, "head_dx": 0}

def draw_sprite(c, pose=None, expr="neutral", view="three_quarter", facing=1, scale=1.0, ss=2, silhouette=False):
    """Returns (RGBA image, (ax, ay)) where the anchor is the feet position inside the image."""
    P = dict(DEFAULT_POSE, **(pose or {}))
    hs, wd = c.get("height", 1.0), c.get("width", 1.0)
    s = scale * ss
    W, H = 900, 820
    img = Image.new("RGBA", (int(W * s), int(H * s)))
    pen = Pen(img, s, W / 2 * s, 690 * s)
    skin, top, bot, shoes = rgb(c["skin"]), rgb(c["top"]), rgb(c["bottom"]), rgb(c["shoes"])
    thigh, shin = 74 * hs, 72 * hs
    hipy = -(thigh + shin + 12) + P["sit"] * 66 * hs + P["bob"] - P["lift"]
    tl = 128 * hs
    lean = math.radians(P["lean"])
    hip = (0.0, hipy)
    neck = (math.sin(lean) * tl, hipy - math.cos(lean) * tl)
    side = view == "side"
    shb = (neck[0] - (10 if side else 58) * wd, neck[1] + 20)
    shf = (neck[0] + (6 if side else 46) * wd, neck[1] + 24)
    def arm(sh, angles, front):
        a, e = angles
        el = seg(sh, a, 62 * hs)
        wr = seg(el, a + e, 56 * hs)
        col = top if front else shade(top, .86)
        sk = skin if front else shade(skin, .86)
        limb(pen, sh, el, 29, col)
        limb(pen, el, wr, 24, col if c.get("long_sleeve") else sk)
        hand(pen, wr, a + e, sk, P["grip"] if front else None)
        return seg(wr, a + e, 20)
    def leg(x, angles, front):
        a, k = angles
        col = bot if front else shade(bot, .86)
        h0 = (x, hipy)
        knee = seg(h0, a, thigh)
        foot = seg(knee, a - k, shin)
        limb(pen, h0, knee, 36, col)
        limb(pen, knee, foot, 31, shade(skin, 1.0 if front else .86) if c.get("skirt") else col)
        pen.poly([(foot[0] - 20, foot[1] - 4), (foot[0] + 34, foot[1] - 4), (foot[0] + 34, foot[1] + 16), (foot[0] - 20, foot[1] + 16)], shoes)
    arm(shb, P["arm_b"], False)
    leg(-(8 if side else 24) * wd, P["leg_b"], False)
    leg((8 if side else 22) * wd, P["leg_f"], True)
    ex_all = c.get("extras", [])
    hw = (34 if side else 56) * wd
    cw = (38 if side else 64) * wd
    torso = [(neck[0] - cw, neck[1]), (neck[0] + cw, neck[1]), (hip[0] + hw, hip[1] + 6), (hip[0] - hw, hip[1] + 6)]
    if c.get("robe"):
        torso = [(neck[0] - cw - 12, neck[1]), (neck[0] + cw + 12, neck[1]), (hip[0] + hw + 34, hip[1] + 76 * hs), (hip[0] - hw - 34, hip[1] + 76 * hs)]
    if "belly" in ex_all:
        torso = [torso[0], torso[1], (torso[2][0] + 34, torso[2][1]), (torso[3][0] - 8, torso[3][1])]
    pen.poly(torso, top)
    pen.poly([torso[0], (torso[0][0] + 28, torso[0][1]), (torso[3][0] + 24, torso[3][1]), torso[3]], shade(top), 0)
    pen.line(torso[0], torso[3], 4.6)
    if c.get("skirt"):
        y = hip[1]
        pen.poly([(-hw, y - 4), (hw, y - 4), (hw + 22, y + 84 * hs), (-hw - 18, y + 84 * hs)], bot)
        pen.poly([(-hw, y - 4), (-hw + 24, y - 4), (-hw + 10, y + 84 * hs), (-hw - 18, y + 84 * hs)], shade(bot), 0)
    elif not c.get("robe"):
        pen.rect(-hw, hip[1] - 14, hw, hip[1] + 8, bot)
    ex = c.get("extras", [])
    acc = rgb(c.get("accent", "#d94f3d"))
    mid = ((neck[0] + hip[0]) / 2, (neck[1] + hip[1]) / 2)
    if "tie" in ex:
        pen.poly([(neck[0] + 4, neck[1] + 4), (neck[0] + 22, neck[1] + 4), (mid[0] + 24, mid[1] + 24), (mid[0] + 13, mid[1] + 38), (mid[0] + 2, mid[1] + 24)], acc, 3.6)
    if "apron" in ex:
        pen.poly([(mid[0] - 34, mid[1] - 4), (mid[0] + 40, mid[1] - 4), (hip[0] + 46, hip[1] + 56), (hip[0] - 36, hip[1] + 56)], acc)
    if "chain" in ex:
        pen.line((neck[0] - 24, neck[1] + 4), (neck[0] + 8, neck[1] + 56), 8, (238, 190, 40))
        pen.line((neck[0] + 36, neck[1] + 4), (neck[0] + 8, neck[1] + 56), 8, (238, 190, 40))
    if "stripes" in ex:
        for k in (-20, 14):
            pen.line((neck[0] + k, neck[1] + 6), (hip[0] + k, hip[1] - 4), 9, acc)
    hpiv = (neck[0] + P["head_dx"], neck[1] - 2)
    head_layer = Image.new("RGBA", img.size)
    head(Pen(head_layer, s, pen.ox, pen.oy), c, hpiv[0], hpiv[1], expr, view, P["head"])
    if P["head"]:
        head_layer = head_layer.rotate(-P["head"], center=pen.xy(hpiv), resample=Image.BICUBIC)
    img.alpha_composite(head_layer)
    pen.d = ImageDraw.Draw(img)
    tip = arm(shf, P["arm_f"], True)
    item = P["hold"]
    if item == "envelope":
        x, y = tip
        pen.rect(x - 14, y - 26, x + 56, y + 18, (170, 122, 70))
        pen.line((x - 14, y - 26), (x + 21, y - 2), 3.5)
        pen.line((x + 56, y - 26), (x + 21, y - 2), 3.5)
    elif item == "phone":
        pen.rect(tip[0] - 6, tip[1] - 34, tip[0] + 22, tip[1] + 12, (40, 44, 60))
    elif item == "bag":
        pen.rect(tip[0] - 30, tip[1], tip[0] + 36, tip[1] + 62, acc)
    if P["rot"]:
        img = img.rotate(-P["rot"], center=pen.xy((0, -20)), resample=Image.BICUBIC)
    if facing < 0:
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    if silhouette:
        black = Image.new("RGBA", img.size, (0, 0, 0, 255))
        black.putalpha(img.getchannel("A"))
        img = black
    img = img.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    return img, (int(W / 2 * scale), int(690 * scale))
