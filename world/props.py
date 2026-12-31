#!/usr/bin/env python3
"""Sets, vehicle and props for keke-envelope in soft ink style. Original drawings.
Sets are 1920x1080 (the floor line is y=860); props are 640x640 RGBA. `<name>__front` is the layer
drawn in front of the characters. Usage: props.py OUT_DIR [--sheet sheet.jpg]"""
import math, os, random, sys, zlib
from PIL import Image, ImageDraw, ImageFont

INK = (28, 22, 24)
SKY = {"morning": ((247, 226, 188), (253, 243, 222)), "dawn": ((244, 190, 140), (250, 225, 180)),
       "noon": ((168, 210, 232), (232, 242, 240)), "late": ((240, 180, 110), (250, 221, 160)),
       "dusk": ((122, 92, 140), (236, 150, 108)), "night": ((24, 30, 62), (58, 66, 104))}


class C:
    def __init__(self, name, w, h, k=2):
        self.k, self.w, self.h = k, w, h
        self.im = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.rng = random.Random(zlib.crc32(name.encode()))

    def line(self, pts, w=5, c=INK):
        ph, out = self.rng.uniform(0, 6), []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 6))
            out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        out.append(pts[-1])
        q = [((x + 1.2 * math.sin(i * .35 + ph)) * self.k, (y + 1.2 * math.cos(i * .27 + ph)) * self.k)
             for i, (x, y) in enumerate(out)]
        self.d.line(q, fill=c, width=int(w * self.k), joint="curve")
        for x, y in (q[0], q[-1]):
            r = w * self.k / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=c)

    def poly(self, pts, fill, w=5):
        self.d.polygon([(x * self.k, y * self.k) for x, y in pts], fill=fill)
        if w:
            self.line(list(pts) + [pts[0]], w)

    def rect(self, x0, y0, x1, y1, fill, w=5):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill, w)

    def oval(self, x, y, rx, ry, fill, w=5):
        self.poly([(x + rx * math.cos(a), y + ry * math.sin(a)) for a in (i / 48 * math.tau for i in range(48))], fill, w)

    def sky(self, when):
        top, bot = SKY[when]
        for y in range(self.h):
            t = y / self.h
            self.d.rectangle([0, y * self.k, self.w * self.k, (y + 1) * self.k],
                             fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)) + (255,))

    def done(self):
        return self.im.resize((self.w, self.h), Image.LANCZOS)


def town(c, when, base=700):
    shade = (96, 90, 122) if when in ("dusk", "night") else (206, 172, 146)
    for i in range(13):
        x, hh = i * 160 - 40 + c.rng.randint(-20, 20), c.rng.randint(110, 230)
        c.poly([(x, base), (x, base - hh), (x + 70, base - hh - 50), (x + 140, base - hh), (x + 140, base)], shade, 0)
        if when in ("dusk", "night") and i % 2:
            c.rect(x + 45, base - hh + 40, x + 80, base - hh + 80, (250, 208, 110), 0)


def ground(c, col, y=760):
    c.rect(-10, y, 1930, 1090, col, 0)
    c.line([(0, y), (1920, y)], 4)


def house(c, x, wall, roof, lit=False):
    c.rect(x, 380, x + 560, 800, wall)
    c.poly([(x - 40, 390), (x + 280, 230), (x + 600, 390)], roof)
    c.rect(x + 230, 560, x + 340, 800, (122, 84, 62))
    for wx in (x + 60, x + 400):
        c.rect(wx, 480, wx + 110, 590, (252, 210, 112) if lit else (150, 190, 200))
        c.line([(wx + 55, 480), (wx + 55, 590)], 4)


def outdoor(name, when):
    c = C(name, 1920, 1080)
    c.sky(when)
    dark = when in ("dusk", "night")
    c.oval(1600, 210 if when != "dusk" else 430, 70, 70, (238, 236, 214) if when == "night" else (255, 214, 130), 0)
    town(c, when)
    earth = (92, 70, 82) if dark else (219, 164, 112)
    ground(c, earth)
    if name == "bg_compound":
        house(c, 90, (236, 208, 166), (164, 86, 64))
        c.line([(760, 420), (1300, 450), (1820, 410)], 3)
        for i, col in enumerate([(206, 84, 70), (240, 200, 90), (84, 130, 160)]):
            c.poly([(900 + i * 240, 440), (1010 + i * 240, 446), (990 + i * 240, 580), (915 + i * 240, 570)], col)
    elif name.startswith("bg_gate"):
        house(c, 40, (146, 126, 140) if dark else (236, 208, 166), (112, 66, 70), lit=dark)
        for x in (760, 1180):
            c.rect(x, 470, x + 70, 820, (130, 112, 120))
        for i in range(8):
            c.line([(850 + i * 42, 540), (850 + i * 42, 800)], 8)
        c.line([(830, 570), (1180, 570)], 8)
        c.rect(690, 800, 880, 850, (166, 142, 140))
    elif name == "bg_market":
        for i, col in enumerate([(206, 84, 70), (76, 140, 108), (240, 190, 80)]):
            x = 100 + i * 620
            c.line([(x, 360), (x, 840)], 10)
            c.line([(x + 480, 360), (x + 480, 840)], 10)
            c.poly([(x - 50, 390), (x + 40, 280), (x + 440, 280), (x + 530, 390)], col)
            c.rect(x, 660, x + 480, 720, (170, 120, 80))
            for j in range(9):
                c.oval(x + 50 + j * 47, 634 + (j % 2) * 6, 26, 24, (214, 66, 52), 3)
    else:  # street and bus stop
        c.rect(-10, 830, 1930, 990, (104, 96, 104))
        for x in range(40, 1920, 260):
            c.rect(x, 900, x + 120, 916, (240, 232, 200), 0)
        if name == "bg_busstop":
            c.line([(260, 420), (260, 830)], 12)
            c.line([(760, 420), (760, 830)], 12)
            c.rect(200, 360, 830, 430, (76, 120, 150))
            c.rect(300, 720, 720, 750, (170, 120, 80))
        else:
            house(c, 1200, (214, 186, 160), (100, 110, 130))
            c.line([(330, 160), (330, 830)], 14)
    return c.done()


def living():
    c = C("bg_living", 1920, 1080)
    c.rect(-10, -10, 1930, 790, (228, 196, 156), 0)
    ground(c, (150, 104, 80))
    c.rect(180, 190, 560, 500, (176, 210, 214), 8)
    c.line([(370, 190), (370, 500)], 6)
    c.poly([(150, 160), (250, 170), (220, 540), (140, 560)], (186, 88, 72))
    c.rect(1290, 250, 1520, 420, (246, 232, 204))
    c.rect(1060, 540, 1600, 700, (92, 128, 110))
    c.rect(1030, 660, 1630, 800, (110, 148, 126))
    c.rect(700, 640, 860, 690, (164, 112, 74))
    for x in (715, 845):
        c.line([(x, 690), (x, 860)], 12)
    c.line([(700, 640), (700, 460)], 14)
    return c.done()


def veh_keke():
    c = C("veh_keke", 900, 700)
    yellow = (244, 188, 46)
    c.poly([(80, 500), (90, 180), (170, 90), (600, 80), (730, 190), (840, 420), (830, 520)], yellow, 8)
    c.poly([(170, 150), (380, 140), (380, 480), (150, 480)], (74, 58, 62))
    c.poly([(430, 160), (590, 160), (680, 290), (430, 300)], (174, 208, 214))
    c.line([(90, 410), (380, 400)], 8)
    c.rect(400, 330, 640, 390, (60, 50, 54))
    c.oval(815, 440, 24, 30, (255, 236, 170))
    for x, r in ((210, 98), (740, 86)):
        c.oval(x, 560, r, r, (46, 40, 44), 8)
        c.oval(x, 560, r * .42, r * .42, (170, 164, 160), 5)
    c.line([(690, 540), (735, 470)], 12)
    return c.done()


def interior(name, seat):
    """seat: tight | loose | up. Seen from the open side: front seat left, passenger bench right."""
    c = C(name, 1920, 1080)
    c.rect(-10, -10, 1930, 1090, (84, 60, 70), 0)
    c.rect(120, 110, 1800, 640, (108, 80, 84))
    c.rect(1230, 190, 1660, 430, (176, 122, 132))
    c.rect(-10, 860, 1930, 1090, (66, 54, 60))
    for x in range(160, 1800, 130):
        c.line([(x, 880), (x + 70, 1060)], 3, (108, 92, 96))
    c.rect(170, 500, 620, 650, (60, 46, 52))  # front seat, gap below
    c.rect(520, 290, 640, 520, (60, 46, 52))
    for x in (210, 570):
        c.line([(x, 650), (x, 860)], 16)
    c.rect(380, 620, 540, 760, (96, 72, 66))  # side pocket
    c.line([(392, 648), (528, 640)], 4)
    c.rect(1000, 460, 1760, 700, (112, 50, 54))  # backrest
    for x in (1190, 1380, 1570):
        c.line([(x, 480), (x, 680)], 4)
    c.rect(1000, 720, 1760, 860, (52, 40, 46))  # bench box
    if seat == "tight":
        c.rect(970, 680, 1790, 750, (138, 62, 62))
    elif seat == "loose":
        c.rect(1000, 712, 1760, 724, (16, 12, 14), 0)
        c.poly([(968, 686), (1786, 648), (1792, 718), (974, 756)], (138, 62, 62))
    else:
        c.rect(1010, 705, 1750, 790, (16, 12, 14))
        c.poly([(970, 640), (1770, 470), (1795, 540), (995, 712)], (138, 62, 62))
    c.line([(1880, 0), (1760, 200)], 8)
    c.oval(940, 150, 44, 34, (255, 214, 120))  # lamp
    return c.done()


def interior_front(name):
    c = C(name, 1920, 1080)
    yellow = (222, 164, 40)
    c.poly([(-10, -10), (1930, -10), (1930, 70), (1700, 110), (200, 100), (-10, 70)], yellow, 8)
    for x0 in (-10, 1836):
        c.rect(x0, 60, x0 + 94, 1090, yellow, 8)
    c.rect(-10, 990, 1930, 1090, (188, 136, 36), 8)
    return c.done()


def prop(name):
    c = C(name, 640, 640)
    brown, paper = (176, 122, 70), (248, 242, 224)
    env = lambda x, y, s: (c.rect(x, y, x + 320 * s, y + 200 * s, brown, 7),
                           c.line([(x, y), (x + 160 * s, y + 105 * s), (x + 320 * s, y)], 6))
    if name == "prop_bag_open":
        c.line([(190, 250), (220, 80), (420, 80), (450, 250)], 18)
        c.poly([(130, 240), (510, 240), (570, 560), (70, 560)], (130, 74, 96), 9)
        c.oval(320, 242, 190, 62, (50, 30, 42), 9)
    elif name == "prop_basket":
        c.line([(150, 320), (220, 160), (420, 160), (490, 320)], 16)
        c.poly([(90, 310), (550, 310), (480, 540), (160, 540)], (190, 140, 82), 9)
        for y in (370, 430, 490):
            c.line([(120 + (y - 310) * .28, y), (520 - (y - 310) * .28, y)], 5)
        for x in range(170, 500, 80):
            c.oval(x, 300, 44, 40, (214, 66, 52), 6)
    elif name == "prop_coins":
        for x, y in ((250, 380), (360, 410), (310, 300)):
            c.oval(x, y, 70, 62, (232, 188, 66), 8)
            c.oval(x, y, 42, 36, (246, 212, 110), 4)
    elif name in ("prop_envelope", "prop_envelope_memory"):
        env(160, 220, 1)
        if name.endswith("memory"):
            c.im.putalpha(c.im.getchannel("A").point(lambda a: a * 2 // 5))
    elif name == "prop_envelope_open":
        for i in range(4):
            c.rect(200 + i * 24, 130 + i * 18, 440 + i * 24, 320, (150, 188, 130), 5)
        env(160, 250, 1)
        c.poly([(160, 250), (320, 110), (330, 130), (190, 260)], (196, 142, 88), 5)
    elif name == "prop_envelope_wedged":
        env(170, 260, 1)
        c.oval(230, 420, 62, 34, (112, 82, 52), 0)
        c.rect(60, 330, 580, 560, (52, 40, 46), 8)
    elif name == "prop_receipt":
        c.poly([(220, 120), (430, 140), (405, 520), (195, 500)], paper, 7)
        for y in range(190, 450, 45):
            c.line([(240, y), (370 + c.rng.randint(-30, 20), y + 6)], 5)
    elif name == "prop_thread":
        c.line([(250, 130), (300, 220), (260, 330), (350, 420), (320, 540)], 14, (206, 62, 92))
        c.line([(278, 180), (290, 260), (275, 320)], 8, (242, 186, 60))
    else:
        raise ValueError(name)
    return c.done()


ASSETS = {
    "bg_compound": lambda: outdoor("bg_compound", "morning"), "bg_market": lambda: outdoor("bg_market", "dawn"),
    "bg_living": living, "bg_busstop": lambda: outdoor("bg_busstop", "noon"),
    "bg_street": lambda: outdoor("bg_street", "late"), "bg_gate": lambda: outdoor("bg_gate", "dusk"),
    "bg_gate_night": lambda: outdoor("bg_gate_night", "night"), "veh_keke": veh_keke,
    "int_keke": lambda: interior("int_keke", "tight"),
    "int_keke_seat_loose": lambda: interior("int_keke_seat_loose", "loose"),
    "int_keke_seat_up": lambda: interior("int_keke_seat_up", "up"),
}
ASSETS.update({n: (lambda n=n: prop(n)) for n in (
    "prop_bag_open prop_basket prop_coins prop_envelope prop_envelope_memory prop_envelope_open "
    "prop_envelope_wedged prop_receipt prop_thread").split()})


def render(out, sheet=None):
    os.makedirs(out, exist_ok=True)
    made = {}
    for name, fn in ASSETS.items():
        made[name] = fn()
        if name.startswith("int_"):
            made[name + "__front"] = interior_front(name)
    for name, im in made.items():
        im.save(os.path.join(out, name + ".png"))
    if sheet:
        names = [n for n in made if not n.endswith("__front")]
        s = Image.new("RGB", (4 * 480, math.ceil(len(names) / 4) * 300), (245, 236, 218))
        d = ImageDraw.Draw(s)
        for i, n in enumerate(names):
            im = made[n].copy()
            if n + "__front" in made:
                im.alpha_composite(made[n + "__front"])
            im.thumbnail((470, 265))
            x, y = i % 4 * 480, i // 4 * 300
            s.paste(im, (x + (480 - im.width) // 2, y + 5), im)
            d.text((x + 240, y + 285), n, fill=(40, 30, 30), font=ImageFont.load_default(size=22), anchor="mm")
        s.save(sheet, quality=85)
    return made


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[3] if "--sheet" in sys.argv else None)
