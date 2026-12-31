"""Blockton: an original block-built town. Every location is four or more parallax layers.
Coordinates match the character plane (ground line y=900). Textures are generated from a fixed palette."""
import random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageChops
from .character import INK, shade, rgb

K = 1.5                     # layer pixels per logical unit
X0, Y0, W, H = -480, -270, 2880, 1620
GROUND = 900
TODS = {"morning": ((255, 232, 205), ("#9fd3e8", "#ffe3bd")), "noon": ((255, 255, 255), ("#6fbdea", "#cfeaf5")),
        "dusk": ((255, 178, 140), ("#4f4a86", "#f7a35c")), "night": ((92, 104, 168), ("#101634", "#2b355f"))}

class Layer:
    def __init__(self, seed=0):
        self.img = Image.new("RGBA", (int(W * K), int(H * K)))
        self.d = ImageDraw.Draw(self.img)
        self.r = random.Random(seed)
        self.lights = []  # rectangles that glow at night

    def pt(self, x, y):
        return ((x - X0) * K, (y - Y0) * K)

    def poly(self, pts, fill, ink=3.5):
        q = [self.pt(*p) for p in pts]
        self.d.polygon(q, fill=fill)
        if ink:
            self.d.line(q + q[:2], fill=INK, width=int(ink * K), joint="curve")

    def rect(self, x, y, w, h, fill, ink=3.5):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], fill, ink)

    def box(self, x, y, w, h, fill, depth=26, ink=3.5):
        """A block: front face, darker side face, lighter top face."""
        light = tuple(min(255, int(c * 1.16)) for c in fill)
        self.poly([(x, y), (x + depth, y - depth * .6), (x + w + depth, y - depth * .6), (x + w, y)], light, ink)
        self.poly([(x + w, y), (x + w + depth, y - depth * .6), (x + w + depth, y + h - depth * .6), (x + w, y + h)], shade(fill), ink)
        self.rect(x, y, w, h, fill, ink)

    def tiles(self, x, y, w, h, base, size=32, var=12, kind="noise"):
        """Pixel block texture."""
        base = rgb(base)
        row = 0
        yy = y
        while yy < y + h:
            off = size if (kind == "brick" and row % 2) else 0
            xx = x - off
            sw = size * 2 if kind == "brick" else size
            while xx < x + w:
                v = self.r.randint(-var, var)
                c = tuple(max(0, min(255, b + v)) for b in base)
                x1, y1 = max(xx, x), yy
                x2, y2 = min(xx + sw, x + w), min(yy + size, y + h)
                if x2 > x1:
                    self.d.rectangle([self.pt(x1, y1), self.pt(x2, y2)], fill=c)
                    if kind in ("brick", "plank"):
                        self.d.rectangle([self.pt(x1, y1), self.pt(x2, y2)], outline=shade(base, .8), width=int(2 * K))
                xx += sw
            yy += size
            row += 1
        if kind == "tin":
            for xx in range(int(x), int(x + w), 24):
                self.d.line([self.pt(xx, y), self.pt(xx, y + h)], fill=shade(base, .75), width=int(5 * K))

    def window(self, x, y, w=90, h=100):
        self.box(x, y, w, h, (120, 180, 205), 10)
        self.d.line([self.pt(x + w / 2, y), self.pt(x + w / 2, y + h)], fill=INK, width=int(4 * K))
        self.d.line([self.pt(x, y + h / 2), self.pt(x + w, y + h / 2)], fill=INK, width=int(4 * K))
        self.lights.append((x + 4, y + 4, w - 8, h - 8))

    def house(self, x, base, w, h, wall, roof="#8f9aa6", door=True):
        self.tiles(x, base - h, w, h, wall, 30, 9, "brick")
        self.rect(x, base - h, w, h, None, 4) if False else self.d.rectangle([self.pt(x, base - h), self.pt(x + w, base)], outline=INK, width=int(4 * K))
        self.tiles(x - 24, base - h - 70, w + 48, 74, roof, 40, 8, "tin")
        self.d.rectangle([self.pt(x - 24, base - h - 70), self.pt(x + w + 24, base - h + 4)], outline=INK, width=int(4 * K))
        for k in range(int(w // 200)):
            self.window(x + 40 + k * 200, base - h + 60)
        if door:
            self.box(x + w - 130, base - 190, 84, 190, (124, 78, 46), 10)

    def tree(self, x, base):
        self.box(x, base - 170, 38, 170, (110, 74, 46), 12)
        for dx, dy, s in ((-70, -270, 110), (20, -300, 120), (-25, -370, 100)):
            self.box(x + dx, base + dy, s, s, (62 + self.r.randint(-8, 14), 130 + self.r.randint(-10, 16), 66), 24)

    def stall(self, x, base, cloth, goods):
        for px in (x, x + 230):
            self.box(px, base - 300, 14, 300, (120, 84, 52), 8)
        for i in range(6):
            col = rgb(cloth) if i % 2 == 0 else (240, 232, 214)
            self.poly([(x - 20 + i * 45, base - 340), (x + 25 + i * 45, base - 340), (x + 15 + i * 45, base - 272), (x - 30 + i * 45, base - 272)], col)
        self.box(x - 10, base - 110, 262, 110, (150, 106, 64), 22)
        for i in range(7):
            col = rgb(goods[i % len(goods)])
            self.box(x + 4 + i * 35, base - 146 - (i % 2) * 6, 28, 30 + (i % 2) * 6, col, 9)

    def car(self, x, base, color):
        self.box(x, base - 110, 300, 76, color, 30)
        self.box(x + 60, base - 176, 170, 66, color, 30)
        self.rect(x + 74, base - 164, 64, 46, (150, 205, 225)); self.rect(x + 150, base - 164, 66, 46, (150, 205, 225))
        for wx in (x + 34, x + 208):
            self.box(wx, base - 56, 56, 56, (40, 38, 46), 14)
            self.rect(wx + 17, base - 39, 22, 22, (180, 180, 190))

    def keke(self, x, base):
        yellow = (236, 184, 40)
        self.box(x, base - 120, 210, 84, yellow, 28)
        self.box(x, base - 232, 196, 26, (52, 72, 60), 28)
        for px in (x + 6, x + 110, x + 182):
            self.box(px, base - 208, 14, 90, yellow, 8)
        self.rect(x + 122, base - 198, 56, 70, (160, 212, 230))
        for wx in (x + 18, x + 146):
            self.box(wx, base - 52, 52, 52, (40, 38, 46), 12)
            self.rect(wx + 16, base - 36, 20, 20, (180, 180, 190))

def sky(tod):
    top, bottom = (rgb(c) for c in TODS[tod][1])
    g = Image.new("RGB", (1, 108))
    for y in range(108):
        t = y / 107
        g.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(top, bottom)))
    img = g.resize((int(W * K), int(H * K)), Image.BILINEAR).convert("RGBA")
    d = ImageDraw.Draw(img)
    r = random.Random(5)
    if tod == "night":
        for _ in range(140):
            x, y = r.randrange(int(W * K)), r.randrange(int(H * K * .5))
            d.rectangle([x, y, x + 5, y + 5], fill=(230, 230, 255, 255))
    else:
        for _ in range(9):
            x, y = r.randrange(int(W * K)), r.randrange(int(200 * K), int(560 * K))
            for dx, dy, w in ((0, 0, 260), (60, -44, 130)):
                d.rectangle([x + dx, y + dy, x + dx + w, y + dy + 56], fill=(255, 250, 240, 215))
    sx, sy = {"morning": (300, 160), "noon": (1400, 40), "dusk": (1500, 420), "night": (1450, 80)}[tod]
    col = (240, 240, 215, 255) if tod == "night" else (255, 224, 120, 255)
    d.rectangle([(sx - X0) * K, (sy - Y0) * K, (sx - X0 + 130) * K, (sy - Y0 + 130) * K], fill=col)
    return img

def skyline(seed, base, colors, lo, hi):
    L = Layer(seed)
    x = X0
    while x < X0 + W:
        w, h = L.r.randint(150, 300), L.r.randint(lo, hi)
        col = rgb(L.r.choice(colors))
        L.box(x, base - h, w, h + 100, col, 24, 2.5)
        for wy in range(int(base - h + 40), int(base - 40), 90):
            for wx in range(int(x + 30), int(x + w - 50), 80):
                L.rect(wx, wy, 36, 44, shade(col, .7), 0)
                if L.r.random() < .4:
                    L.lights.append((wx, wy, 36, 44))
        x += w + L.r.randint(20, 90)
    return L

def ground(seed, kind):
    L = Layer(seed)
    if kind == "road":
        L.tiles(X0, 800, W, 160, "#b9ab8e", 40, 8)
        L.box(X0 - 40, 955, W + 80, 26, (196, 190, 176), 18)
        L.tiles(X0, 981, W, Y0 + H - 981, "#55535a", 48, 6)
        for x in range(X0, X0 + W, 240):
            L.rect(x, 1110, 120, 22, (236, 220, 160), 0)
    elif kind == "dirt":
        L.tiles(X0, 820, W, Y0 + H - 820, "#b9804f", 44, 11)
    elif kind == "grass":
        L.tiles(X0, 820, W, 70, "#6a9c4a", 36, 14)
        L.tiles(X0, 890, W, Y0 + H - 890, "#c0915f", 44, 10)
    elif kind == "floor":
        L.tiles(X0, 850, W, Y0 + H - 850, "#9a6a45", 70, 9, "plank")
    return L

def room(seed, wall, trim):
    L = Layer(seed)
    L.tiles(X0, Y0, W, 850 - Y0, wall, 90, 3)
    L.box(X0 - 30, 815, W + 60, 36, rgb(trim), 12)
    return L

def place(name):
    """Return (layers back to front as (Layer, depth), front layer)."""
    front = Layer(99)
    if name in ("market", "market_far"):
        far = skyline(2, 700, ["#c9a58a", "#a9b6b0", "#d8bd8c"], 120, 280)
        mid = Layer(3)
        for i, cloth in enumerate(["#c43f76", "#2f7dc0", "#3d9b68", "#e8762c", "#8e4fb0", "#d94f3d", "#1f8f95", "#2f7dc0"]):
            mid.stall(-420 + i * 340, 830, cloth, ["#d94f3d", "#e9b535", "#3d9b68"] if i % 2 else ["#e8762c", "#8e4fb0", "#f0e6d2"])
        g = ground(4, "dirt")
        front.box(-420, 1080, 200, 160, (176, 128, 70), 34); front.box(2120, 1060, 230, 190, (150, 106, 64), 34)
        for i in range(5):
            front.box(2130 + i * 40, 1030, 34, 34, (220, 80, 60), 9)
        return [(far, .35), (mid, .75), (g, 1)], front
    if name in ("street", "bus_stop", "junction"):
        far = skyline(7, 690, ["#b7a4b9", "#a9b6b0", "#d8bd8c"], 160, 360)
        mid = Layer(8)
        walls = ["#c9724a", "#d8b26a", "#7fa7a0", "#b96b6b", "#cfc3a6"]
        x, i = -440, 0
        while x < 2300:
            if name == "junction" and 700 < x < 1150:
                mid.tiles(x, 700, 420, 140, "#6a686e", 40, 5); x += 440; continue
            mid.house(x, 820, 420, 300 + (i % 3) * 50, walls[i % 5]); x += 520; i += 1
        mid.tree(420, 830); mid.tree(1600, 830)
        if name == "bus_stop":
            mid.box(1100, 480, 420, 34, (47, 125, 192), 34)
            for px in (1110, 1500):
                mid.box(px, 514, 18, 340, (150, 154, 165), 10)
            mid.box(1180, 750, 280, 30, (160, 112, 70), 20)
        g = ground(9, "road")
        g.keke(-200, 1040)
        g.car(1900, 1070, (200, 66, 56))
        if name == "bus_stop":
            g.keke(330, 900)
        front.box(-380, 700, 30, 560, (90, 90, 104), 14); front.box(-440, 660, 150, 44, (90, 90, 104), 14)
        front.lights.append((-430, 668, 130, 30))
        return [(far, .35), (mid, .75), (g, 1)], front
    if name in ("compound", "school"):
        far = skyline(11, 640, ["#b7a4b9", "#a9b6b0"], 100, 260)
        mid = Layer(12)
        if name == "compound":
            mid.tiles(X0, 560, W, 270, "#c9a27a", 34, 10, "brick")
            mid.box(X0, 540, W, 26, (150, 100, 76), 16)
            mid.house(-300, 830, 640, 420, "#cfc3a6", "#b5563f")
            mid.box(1240, 500, 380, 330, (52, 96, 92), 20)
            for x in range(1270, 1610, 48):
                mid.rect(x, 520, 14, 290, (32, 62, 62), 2)
            mid.box(1200, 470, 44, 360, (170, 120, 90), 16); mid.box(1630, 470, 44, 360, (170, 120, 90), 16)
            mid.tree(850, 830)
        else:
            mid.house(300, 830, 1100, 400, "#e0cfa0", "#3f6c9e", False)
            mid.box(760, 250, 190, 180, (224, 207, 160), 26)
            mid.poly([(740, 250), (855, 140), (990, 250)], (63, 108, 158))
            mid.box(800, 620, 120, 210, (124, 78, 46), 10)
            mid.box(1700, 330, 14, 500, (170, 170, 180), 8); mid.rect(1714, 340, 150, 90, (61, 155, 104))
            mid.tree(-200, 830); mid.tree(1960, 830)
        g = ground(13, "grass")
        front.box(-430, 1090, 260, 130, (90, 140, 70), 30); front.box(2100, 1100, 280, 140, (90, 140, 70), 30)
        return [(far, .35), (mid, .75), (g, 1)], front
    if name in ("living_room", "kitchen"):
        wall = room(14, "#d9b98c" if name == "living_room" else "#a9cbbd", "#8a5a3a")
        mid = Layer(15)
        mid.window(1220, 300, 260, 250)
        if name == "living_room":
            mid.box(250, 660, 520, 120, (143, 62, 82), 36); mid.box(250, 540, 520, 130, (160, 74, 94), 24)
            mid.box(230, 620, 60, 180, (128, 52, 72), 30); mid.box(770, 620, 60, 180, (128, 52, 72), 30)
            for px in (270, 760):
                mid.box(px, 800, 30, 40, (80, 50, 36), 10)
            mid.box(1650, 600, 300, 230, (130, 88, 58), 30); mid.box(1690, 450, 220, 140, (40, 42, 56), 20)
            mid.rect(520, 270, 190, 150, (124, 78, 46)); mid.rect(540, 290, 150, 110, (240, 220, 180))
        else:
            for x in (-100, 130, 360):
                mid.box(x, 640, 220, 200, (150, 106, 64), 26)
                mid.rect(x + 96, 670, 30, 12, (80, 60, 40))
            mid.box(150, 570, 100, 66, (90, 96, 112), 18); mid.box(390, 590, 70, 46, (200, 66, 56), 14)
            mid.box(-100, 330, 650, 40, (130, 88, 58), 20)
            for i in range(8):
                mid.box(-60 + i * 74, 274, 46, 56, rgb(["#e9b535", "#d94f3d", "#f0e6d2", "#3d9b68"][i % 4]), 10)
            mid.box(1720, 420, 230, 420, (226, 230, 236), 30)
        g = ground(16, "floor")
        front.box(-440, 1020, 300, 250, (100, 66, 46), 36)
        return [(wall, .6), (mid, .85), (g, 1)], front
    raise ValueError("unknown location " + name)

LOCATIONS = ["market", "street", "junction", "bus_stop", "compound", "school", "living_room", "kitchen"]

@lru_cache(maxsize=3)
def build(name, tod="noon"):
    """[(image, depth)] back to front, plus the foreground image (depth 1.25)."""
    layers, front = place(name)
    inside = name in ("living_room", "kitchen")
    tint = TODS[tod][0]
    if inside and tod == "night":
        tint = (205, 172, 140)  # lamp light
    out = [] if inside else [(sky(tod), .1)]
    for L, depth in layers + [(front, 1.25)]:
        img = L.img
        if tint != (255, 255, 255):
            a = img.getchannel("A")
            img = ImageChops.multiply(img.convert("RGB"), Image.new("RGB", img.size, tint)).convert("RGBA")
            img.putalpha(a)
        if tod in ("night", "dusk") and not inside:
            d = ImageDraw.Draw(img)
            for x, y, w, h in L.lights:
                d.rectangle([L.pt(x, y), L.pt(x + w, y + h)], fill=(255, 214, 120, 255), outline=INK, width=4)
        elif tod == "night" and inside:
            d = ImageDraw.Draw(img)
            for x, y, w, h in L.lights:
                d.rectangle([L.pt(x, y), L.pt(x + w, y + h)], fill=(28, 36, 76, 255), outline=INK, width=4)
        out.append((img, depth))
    return out[:-1], out[-1][0]

def view(img, depth, cx, cy, z, size):
    """Crop one layer as the camera (centre cx, cy, zoom z) sees it."""
    zd = 1 + (z - 1) * depth
    x, y = 960 + (cx - 960) * depth, 540 + (cy - 540) * depth
    hw, hh = 960 / zd, 540 / zd
    x = max(X0 + hw, min(X0 + W - hw, x)); y = max(Y0 + hh, min(Y0 + H - hh, y))
    box = tuple(v * K for v in (x - hw - X0, y - hh - Y0, x + hw - X0, y + hh - Y0))
    return img.resize(size, Image.BILINEAR, box=box)
