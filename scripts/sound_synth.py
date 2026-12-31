#!/usr/bin/env python3
"""Original music bed by additive synthesis, mixed under the voice with ducking, then
two-pass loudness to -14 LUFS / -1.5 dBTP. Usage: sound_synth.py episodes/<id>"""
import json, os, re, subprocess, sys, wave
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RATE = 48000
CHORDS = {"calm": [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)],
          "tense": [(45, 48, 51), (44, 48, 51), (45, 48, 52), (43, 46, 50)],
          "warm": [(48, 52, 55), (53, 57, 60), (55, 59, 62), (48, 52, 55)]}
MOODS = {"B1": "tense", "B2": "calm", "B3": "calm", "B4": "calm", "B5": "tense", "B6": "tense", "B7": "warm", "B8": "warm"}


def pad(notes, secs, seed):
    t = np.arange(int(secs * RATE)) / RATE
    rng = np.random.default_rng(seed)
    out = np.zeros_like(t)
    for n in notes:
        f = 440 * 2 ** ((n - 69) / 12)
        for k, amp in ((1, 1.0), (2, 0.25), (3, 0.1)):
            out += amp * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6.3))
    env = np.minimum(1, np.minimum(t / 1.2, (secs - t) / 1.2)).clip(0)
    return out * env / (len(notes) * 1.35)


def bed(lines, total, bar=4.0):
    out = np.zeros(int(total * RATE) + 1)
    starts = {}
    for ln in lines:
        starts.setdefault(ln["beat"].split()[0], ln["start"])
    marks = sorted(starts.items(), key=lambda kv: kv[1])
    for i, (beat, start) in enumerate(marks):
        end = marks[i + 1][1] if i + 1 < len(marks) else total
        chords, t, k = CHORDS[MOODS.get(beat, "calm")], start if i else 0.0, 0
        while t < end - 0.05:
            seg = pad(chords[k % 4], min(bar, end - t), k)
            a = int(t * RATE)
            out[a:a + len(seg)] += seg[:len(out) - a]
            t, k = t + bar, k + 1
    return out * 0.5


def write(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def mix(voice, music, out):
    graph = ("[0:a]asplit=2[v][key];[1:a]volume=0.25[m];[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[d];"
             "[v][d]amix=inputs=2:duration=longest:normalize=0")
    target = "loudnorm=I=-14:TP=-1.5:LRA=11"
    args = ["ffmpeg", "-y", "-hide_banner", "-i", voice, "-i", music, "-filter_complex"]
    r = subprocess.run(args + [f"{graph},{target}:print_format=json", "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = json.loads(re.findall(r"\{[^{}]+\}", r.stderr)[-1])
    second = (f"{graph},{target}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true[o]")
    subprocess.run(args + [second, "-map", "[o]", "-ar", str(RATE), out], capture_output=True, check=True)
    trim(out)


def trim(path, goal=-14.0):
    """The true-peak ceiling can leave loudnorm short of the goal: add gain into a limiter and re-measure."""
    from qa import check
    gain, src = 0.0, path + ".src.wav"
    os.replace(path, src)
    for _ in range(4):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af",
                        f"volume={gain}dB,alimiter=limit=0.71:level=false", "-ar", str(RATE), path], check=True)
        error = goal - check(path)[0]["lufs"]
        if abs(error) <= 0.3:
            break
        gain += error
    os.remove(src)


if __name__ == "__main__":
    build = os.path.join(sys.argv[1], "build")
    lines = json.load(open(os.path.join(build, "lines.json")))
    write(os.path.join(build, "music.wav"), bed(lines, lines[-1]["end"] + 1.0))
    mix(os.path.join(build, "voice.wav"), os.path.join(build, "music.wav"), os.path.join(build, "mix.wav"))
    print("mix written")
