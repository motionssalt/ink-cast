#!/usr/bin/env python3
"""Mix voice, synthesized music beds and synthesized contact sounds -> build/mix.wav at -14 LUFS."""
import json, math, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from bc import film as F, acting

SR = 48000
rng = np.random.default_rng(7)

def env(n, attack=.005, decay=.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / attack) * np.exp(-t / decay)

def tone(f, dur, decay, attack=.005):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, attack, decay)

def noise(dur, decay, smooth=1, attack=.002):
    n = int(dur * SR)
    x = rng.standard_normal(n + smooth)
    x = np.convolve(x, np.ones(smooth) / smooth, "valid")[:n]
    return x * env(n, attack, decay)

def sfx(name):
    if name == "step":
        return noise(.09, .02, 24) * .5
    if name == "thud":
        out = tone(75, .5, .12) * .8
        hit = noise(.2, .03, 60) * .9
        out[:len(hit)] += hit
        return out
    if name == "knock":
        k = tone(190, .12, .03)
        hit = noise(.05, .01, 8) * .4
        k[:len(hit)] += hit
        out = np.zeros(int(.75 * SR))
        for at in (0, .22, .44):
            i = int(at * SR); out[i:i + len(k)] += k * .7
        return out
    if name == "paper":
        return noise(.35, .12, 3, .05) * .12
    if name == "sting":  # one big hit per scene
        out = sum(tone(f, 1.6, .5) for f in (110, 116.5, 220)) * .22
        hit = noise(.3, .05, 30) * .5
        out[:len(hit)] += hit
        return out
    if name == "chime":
        out = np.zeros(int(1.6 * SR))
        for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
            s = tone(f, 1.2, .4) * .22; a = int(i * .09 * SR); out[a:a + len(s)] += s
        return out
    if name == "car":
        n = int(2.0 * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * 62 * t) + noise(2.0, 9, 40) * 3) * np.sin(np.pi * t / 2.0) ** 2 * .14
    if name == "horn":
        return (tone(392, .4, 2) + tone(494, .4, 2)) * .14
    if name == "crowd":
        return noise(3.0, 9, 12, .5) * (1 + .5 * np.sin(np.arange(int(3 * SR)) / SR * 13)) * .06
    raise ValueError("unknown sfx " + name)

# chord roots (Hz) and pulse rate for each mood
MOODS = {"warm": ([261.6, 220.0, 174.6, 196.0], 2.0, [1, 1.26, 1.5]), "tense": ([110.0, 116.5, 110.0, 103.8], 3.2, [1, 1.189, 1.5]),
         "sad": ([220.0, 174.6, 146.8, 164.8], 1.0, [1, 1.189, 1.5]), "hope": ([196.0, 261.6, 293.7, 261.6], 2.4, [1, 1.26, 1.5])}

def music(mood, dur):
    roots, pulse, chord = MOODS[mood]
    n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    bar = 4.0
    for i in range(int(dur / bar) + 1):
        a, b = int(i * bar * SR), min(n, int((i + 1) * bar * SR))
        if a >= n:
            break
        tt = t[a:b] - i * bar
        root = roots[i % len(roots)]
        swell = np.minimum(1, tt / .6) * np.minimum(1, (bar - tt) / .6)
        for r in chord:
            out[a:b] += np.sin(2 * np.pi * root * r * tt) * swell * .11
        for k in range(int(bar * pulse)):
            s = a + int(k / pulse * SR)
            note = tone(root * 2 * chord[(k * 2) % 3], .35, .1) * .13
            e = min(n, s + len(note))
            if e > s:
                out[s:e] += note[:e - s]
    fade = np.minimum(1, t / 1.0) * np.minimum(1, (dur - t) / 1.0)
    return out * np.clip(fade, 0, 1)

def place(bus, x, at, gain=1.0):
    i = int(at * SR)
    if i < len(bus):
        x = x[:len(bus) - i]
        bus[i:i + len(x)] += x * gain

def read_wav(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768

def write_wav(p, x):
    with wave.open(p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

def events(data, beats):
    """(time, sfx name, gain): explicit cues plus footsteps derived from the walk cycles."""
    out, pos = [], {}
    for b in beats:
        si = b["scene"]
        for a in data["scenes"][si]["actors"]:
            pos.setdefault((si, a["id"]), a["x"])
        for name, at in b["data"].get("sfx", []):
            out.append((b["start"] + at, name, 1.0))
        for a in b["data"].get("do", []):
            key = (si, a["who"])
            if a["action"] in acting.MOVES:
                run = a["action"] != "walk"
                speed, stride = (520, acting.STRIDE * 1.55) if run else (230, acting.STRIDE)
                dist = abs(a["to"] - pos[key])
                for k in range(int(dist / stride)):
                    out.append((b["start"] + a.get("at", 0) + (k + .5) * stride / speed, "step", .5))
                pos[key] = a["to"]
            elif a["action"] == "fall":
                out.append((b["start"] + a.get("at", 0) + .6, "thud", 1.0))
    return out

def mix(ep):
    data = F.load(os.path.join(ep, "film.json"))
    build = os.path.join(ep, "build")
    voice = json.load(open(os.path.join(build, "voice.json")))
    beats, scenes, total = F.timing(data, voice)
    n = int(round(total * SR))
    vbus, mbus, fx = np.zeros(n), np.zeros(n), np.zeros(n)
    for b in beats:
        if "say" in b["data"]:
            x = read_wav(os.path.join(build, "lines", b["id"] + ".wav"))[:int(b["voice"]["dur"] * SR)]
            rms = math.sqrt(float(np.mean(x ** 2))) or 1
            place(vbus, x, b["voice_at"], min(4.0, .11 / rms))
    for (a, z), sc in zip(scenes, data["scenes"]):
        if sc.get("music"):
            place(mbus, music(sc["music"], z - a), a)
    for at, name, gain in events(data, beats):
        place(fx, sfx(name), max(0, at), gain * .55)
    # duck music under voice
    win = int(.25 * SR)
    level = np.convolve((np.abs(vbus) > .02).astype(float), np.ones(win) / win, "same")
    mbus *= .42 * (1 - .65 * np.clip(level * 1.5, 0, 1))
    raw = os.path.join(build, "raw.wav")
    write_wav(raw, vbus + mbus + fx)
    write_wav(os.path.join(build, "voice.wav"), vbus)
    return raw, os.path.join(build, "mix.wav")

def loudnorm(src, dst):
    base = "loudnorm=I=-14:TP=-1.5:LRA=11"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", base + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    af = base + ":measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true" % (
        m["input_i"], m["input_tp"], m["input_lra"], m["input_thresh"], m["target_offset"])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", af, "-ar", str(SR), dst], check=True)

if __name__ == "__main__":
    loudnorm(*mix(sys.argv[1]))
