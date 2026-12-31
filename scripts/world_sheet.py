#!/usr/bin/env python3
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw
from bc import world

def main(out="docs/reviews/world.jpg"):
    sheet = Image.new("RGB", (1920, 270 * len(world.LOCATIONS)))
    for i, name in enumerate(world.LOCATIONS):
        for j, tod in enumerate(["morning", "noon", "dusk", "night"]):
            layers, front = world.build(name, tod)
            frame = Image.new("RGBA", (480, 270))
            for img, depth in layers + [(front, 1.25)]:
                frame.alpha_composite(world.view(img, depth, 960, 540, 1.0, (480, 270)))
            ImageDraw.Draw(frame).text((6, 4), name + " " + tod, fill=(255, 255, 255))
            sheet.paste(frame, (j * 480, i * 270))
    sheet.save(out, quality=82)

if __name__ == "__main__":
    main(*sys.argv[1:])
