#!/usr/bin/env python3
"""Review sheets: cast line-up, silhouettes, expressions, views."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image
from bc.character import *

def put(sheet, c, x, y, scale, **k):
    im, (ax, ay) = draw_sprite(c, scale=scale, **k)
    sheet.alpha_composite(im, (int(x - ax), int(y - ay))) if x - ax >= 0 and y - ay >= 0 else sheet.paste(im, (int(x - ax), int(y - ay)), im)

def main(out="docs/reviews"):
    ids = ["mama", "adaeze", "tunde", "baba", "kola", "bisi", "emeka", "zainab"]
    cs = [load(i) for i in ids]
    s = Image.new("RGBA", (1920, 1400), (216, 208, 196, 255))
    for i, c in enumerate(cs):
        put(s, c, 130 + i * 237, 430, .8)
        put(s, c, 130 + i * 237, 830, .8, silhouette=True)
    for i in range(8):
        put(s, crowd(i + 3), 130 + i * 237, 1280, .8, view=VIEWS[i % 3])
    s.convert("RGB").save(out + "/cast.jpg", quality=85)
    s = Image.new("RGBA", (1800, 1100), (216, 208, 196, 255))
    for i, e in enumerate(EXPRESSIONS):
        put(s, cs[0], 180 + (i % 5) * 360, 480 + (i // 5) * 500, 1.0, expr=e)
    put(s, cs[2], 180 + 4 * 360, 980, 1.0, view="side", pose={"arm_f": (95, 0), "grip": "point"})
    s.convert("RGB").save(out + "/expressions.jpg", quality=85)

if __name__ == "__main__":
    main(*sys.argv[1:])
