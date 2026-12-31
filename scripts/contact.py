#!/usr/bin/env python3
"""Contact sheet of a finished video: one frame at the middle of every beat."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image, ImageDraw
from bc import film as F

def main(ep, video, out):
    data = F.load(os.path.join(ep, "film.json"))
    beats = F.timing(data, json.load(open(os.path.join(ep, "build", "voice.json"))))[0]
    sheet = Image.new("RGB", (480 * 4, 270 * ((len(beats) + 3) // 4)))
    d = tempfile.mkdtemp()
    for i, b in enumerate(beats):
        p = os.path.join(d, "%d.jpg" % i)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "%.3f" % (b["start"] + (b["end"] - b["start"]) * .55), "-i", video,
                        "-frames:v", "1", "-vf", "scale=480:270", p], check=True)
        im = Image.open(p)
        ImageDraw.Draw(im).text((4, 4), "%s %.0fs" % (b["id"], b["start"]), fill="white")
        sheet.paste(im, ((i % 4) * 480, (i // 4) * 270))
    sheet.save(out, quality=82)

if __name__ == "__main__":
    main(*sys.argv[1:])
