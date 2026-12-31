"""A film is data: scenes -> beats. timing() turns it into a timeline; Film.frame(t) draws one frame."""
import json, math, os, random
from functools import lru_cache
from PIL import Image, ImageDraw
from . import acting, character, world

GAP, LEAD = 0.32, 0.25

def load(path):
    with open(path) as f:
        return json.load(f)

def fake_voice(text):
    """Timing estimate at 160 words per minute, for tests and previews without TTS."""
    words, t, out = text.split(), 0.0, []
    for w in words:
        d = .16 + .042 * len(w)
        out.append([w, round(t, 3), round(t + d, 3)])
        t += d + (.28 if w[-1] in ".?!" else .14 if w[-1] == "," else .03)
    return {"dur": round(t + .05, 3), "words": out}

def beat_ids(film):
    for si, sc in enumerate(film["scenes"]):
        for bi, b in enumerate(sc["beats"]):
            yield "s%02db%02d" % (si, bi), si, b

def timing(film, voice=None):
    """voice: {beat_id: {dur, words}}. Returns (beats with start/end, scene spans, total)."""
    voice = voice or {}
    t, beats, scenes = 0.0, [], []
    for bid, si, b in beat_ids(film):
        if si == len(scenes):
            scenes.append([t, t])
        v = voice.get(bid) or (fake_voice(b["say"][1]) if "say" in b else None)
        lead = b.get("lead", LEAD)
        dur = lead + (v["dur"] if v else 0) + b.get("hold", GAP if v else 1.2)
        beats.append({"id": bid, "scene": si, "start": t, "end": t + dur, "voice_at": t + lead, "voice": v, "data": b})
        t += dur
        scenes[si][1] = t
    return beats, scenes, t

class Film:
    def __init__(self, film, voice=None, width=1920, height=1080):
        self.f, self.size = film, (width, height)
        self.beats, self.scenes, self.total = timing(film, voice)
        self.cast = {}
        for sc in film["scenes"]:
            for a in sc["actors"]:
                cid = a["id"]
                self.cast[cid] = character.crowd(a["seed"]) if "seed" in a else character.load(a.get("as", cid))

    def beat_at(self, t):
        for b in self.beats:
            if t < b["end"]:
                return b
        return self.beats[-1]

    def actor_state(self, si, actor, t):
        """Position, facing, expression, held item: replayed from the scene start so any frame is independent."""
        st = {"x": actor["x"], "face": actor.get("face", 1), "expr": actor.get("expr", "neutral"),
              "hidden": actor.get("hidden", False), "hold": actor.get("hold")}
        moving, actions, speaking = None, [], None
        for b in self.beats:
            if b["scene"] != si or b["start"] > t:
                continue
            d = b["data"]
            who = actor["id"]
            if who in d.get("expr", {}):
                st["expr"] = d["expr"][who]
            if who in d.get("turn", {}):
                st["face"] = d["turn"][who]
            for a in d.get("do", []):
                if a["who"] != who:
                    continue
                start = b["start"] + a.get("at", 0)
                if start > t:
                    continue
                name = a["action"]
                if name in acting.MOVES:
                    st["hidden"] = False
                    speed = 230 if name == "walk" else 520
                    x0, x1 = st["x"], a["to"]
                    dist = min(abs(x1 - x0), (t - start) * speed)
                    st["x"] = x0 + math.copysign(dist, x1 - x0)
                    st["face"] = 1 if x1 > x0 else -1
                    moving = (name != "walk", dist) if dist < abs(x1 - x0) else None
                    if dist >= abs(x1 - x0):
                        st["face"] = a.get("then", st["face"])
                elif name == "appear":
                    st["hidden"] = False
                elif name == "drop":
                    st["hold"] = None
                elif name == "take":
                    st["hold"] = a.get("item", "envelope")
                else:
                    default = 1e9 if name in ("sit", "fall", "hold") else b["end"] - start
                    actions.append((name, t - start, a.get("dur", default), a))
                    if name == "give" and t - start > a.get("dur", default) * .6:
                        st["hold"] = None
            if "say" in d and d["say"][0] == who and b["start"] <= t < b["end"]:
                speaking = b
        return st, moving, actions, speaking

    def mouth(self, beat, t):
        u = t - beat["voice_at"]
        for w, a, b in beat["voice"]["words"]:
            if a <= u < b:
                return ("talk_a", "talk_o")[int((u - a) / .11) % 2] if u - a < b - a - .02 else None
        return None

    def pose(self, si, actor, t, index):
        st, moving, actions, speaking = self.actor_state(si, actor, t)
        P = dict(character.DEFAULT_POSE, hold=st["hold"])
        acting.idle(P, t, index * 1.1)
        if moving:
            acting.gait(P, moving[1], moving[0])
        if st["hold"] and not moving:
            P["arm_f"] = (40, 50)
        expr = st["expr"]
        if speaking:
            if not actions and not moving and not st["hold"]:
                acting.act("explain", P, t - speaking["start"], speaking["end"] - speaking["start"], {})
            m = self.mouth(speaking, t)
            if m:
                expr = m if expr in ("neutral", "smile") or int(t * 9) % 2 else expr
        for name, u, d, a in actions:
            if u <= d:
                acting.act(name, P, u, d, a)
        if expr not in ("talk_a", "talk_o") and (t + index * 1.7) % 3.7 < .12:
            expr = "blink"
        return st, P, expr

    def camera(self, beat, t):
        sc = self.f["scenes"][beat["scene"]]
        shot = beat["data"].get("shot", {})
        on = shot.get("on", 960)
        z = shot.get("zoom", 1.15)
        si = beat["scene"]
        def x_of(target, when):
            if isinstance(target, str):
                i, a = next((i, a) for i, a in enumerate(sc["actors"]) if a["id"] == target)
                return self.actor_state(si, a, when)[0]["x"]
            return target
        follow = shot.get("follow", False)
        cx = x_of(on, t if follow else beat["start"])
        cy = shot.get("y", 900 - 370 / z - 110 * max(0, z - 1.3))
        u = (t - beat["start"]) / (beat["end"] - beat["start"])
        move = shot.get("move", "drift")
        if move == "push":
            z *= 1 + .14 * acting.ease(u)
        elif move == "pull":
            z *= 1.16 - .16 * acting.ease(u)
        elif move == "drift":
            z *= 1 + .03 * u
        elif move == "pan":
            cx += (x_of(shot["to"], beat["start"]) - cx) * acting.ease(u)
        if shot.get("shake"):
            k = max(0, 1 - (t - beat["start"]) / .45)
            cx += math.sin(t * 90) * 14 * k; cy += math.cos(t * 71) * 10 * k
        return cx, cy, z

    def frame(self, t):
        beat = self.beat_at(t)
        si = beat["scene"]
        sc = self.f["scenes"][si]
        layers, front = world.build(sc["location"], sc.get("tod", "noon"))
        cx, cy, z = self.camera(beat, t)
        size = self.size
        unit = size[0] / 1920
        img = Image.new("RGBA", size, (0, 0, 0, 255))
        for layer, depth in layers:
            img.alpha_composite(world.view(layer, depth, cx, cy, z, size))
        def screen(x, y):
            return ((x - cx) * z + 960) * unit, ((y - cy) * z + 540) * unit
        shadow = Image.new("RGBA", size)
        sd = ImageDraw.Draw(shadow)
        drawn = []
        for i, a in enumerate(sc["actors"]):
            st, P, expr = self.pose(si, a, t, i)
            if st["hidden"]:
                continue
            x, y = screen(st["x"], a.get("y", 900))
            if not -500 * z * unit < x < size[0] + 500 * z * unit:
                continue
            h = self.cast[a["id"]].get("height", 1)
            rx, ry = 80 * z * unit * h, 16 * z * unit
            sd.ellipse([x - rx, y - ry + 12 * z * unit, x + rx, y + ry + 12 * z * unit], fill=(20, 10, 40, 70))
            drawn.append((a.get("y", 900), x, y, a, st, P, expr))
        img.alpha_composite(shadow)
        for _, x, y, a, st, P, expr in sorted(drawn, key=lambda e: e[0]):
            sprite, (ax, ay) = character.draw_sprite(self.cast[a["id"]], P, expr, a.get("view", "three_quarter"),
                                                     st["face"], scale=z * unit, ss=1.5 if z < 1.8 else 1.25)
            ox, oy = int(x - ax), int(y - ay)
            box = sprite.getbbox()
            if not box:
                continue
            l, tp = max(box[0], -ox), max(box[1], -oy)
            r, bt = min(box[2], size[0] - ox), min(box[3], size[1] - oy)
            if r > l and bt > tp:
                img.alpha_composite(sprite, (ox + l, oy + tp), (l, tp, r, bt))
        img.alpha_composite(world.view(front, 1.25, cx, cy, z, size))
        if sc.get("weather") == "rain":
            self.rain(img, t)
        self.overlay(img, beat, t)
        return img.convert("RGB")

    def rain(self, img, t):
        d = ImageDraw.Draw(img, "RGBA")
        r = random.Random(3)
        w, h = img.size
        for _ in range(230):
            x, y, v = r.random() * w * 1.2, r.random() * h, r.uniform(1.3, 1.9)
            yy = (y + t * h * v) % (h + 60) - 60
            xx = x - yy * .18
            k = w / 1920
            d.line([(xx, yy), (xx - 7 * k, yy + 40 * k)], fill=(205, 220, 255, 95), width=max(1, round(2 * k)))

    def overlay(self, img, beat, t):
        """Fade at scene changes, and the optional title card text of a beat."""
        si = beat["scene"]
        a, b = self.scenes[si]
        k = 1.0
        if t - a < .25 and si:
            k = (t - a) / .25
        if b - t < .25:
            k = min(k, (b - t) / .25)
        text = beat["data"].get("title")
        if text:
            from PIL import ImageFont
            d = ImageDraw.Draw(img)
            f = ImageFont.load_default(size=int(img.size[0] / 17))
            tw = d.textlength(text, font=f)
            x, y = (img.size[0] - tw) / 2, img.size[1] * .1
            d.text((x, y), text, font=f, fill=(255, 244, 214, 255), stroke_width=int(img.size[0] / 210), stroke_fill=character.INK)
        if k < 1:
            img.paste(Image.blend(Image.new("RGBA", img.size, (12, 8, 18, 255)), img, max(0, k)), (0, 0))
