#!/usr/bin/env python3
"""Edge TTS per character. Usage: voice.py episodes/<id>
Writes build/voice.wav, build/lines.json and build/transcript.json (word times)."""
import asyncio, json, os, re, subprocess, sys, wave

RATE = 48000
PAUSE_SAME, PAUSE_CHANGE, PAUSE_BEAT = 0.22, 0.38, 0.9


def parse(text):
    lines, beat = [], None
    for raw in text.splitlines():
        s = raw.strip()
        if s.startswith("["):
            beat = s.strip("[]")
        elif m := re.match(r"([A-Z][A-Z ]*):\s*(.+)", s):
            lines.append({"beat": beat, "who": m.group(1), "text": m.group(2)})
    return lines


async def speak(line, cast, mp3):
    import edge_tts
    c = cast[line["who"]]
    words = []
    for attempt in range(4):
        try:
            com = edge_tts.Communicate(line["text"], c["voice"], rate=c["rate"], pitch=c["pitch"], boundary="WordBoundary")
            words = []
            with open(mp3, "wb") as f:
                async for ch in com.stream():
                    if ch["type"] == "audio":
                        f.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        words.append({"word": ch["text"], "start": ch["offset"] / 1e7, "end": (ch["offset"] + ch["duration"]) / 1e7})
            return words
        except Exception:
            if attempt == 3:
                raise
            await asyncio.sleep(5 * (attempt + 1))


async def main(ep):
    cast = json.load(open(os.path.join(ep, "voices.json")))
    lines = parse(open(os.path.join(ep, "plan", "script.md")).read())
    build = os.path.join(ep, "build")
    os.makedirs(build, exist_ok=True)
    pcm, t, words, prev = bytearray(), 0.0, [], None
    for i, ln in enumerate(lines):
        if prev:
            gap = PAUSE_BEAT if ln["beat"] != prev["beat"] else PAUSE_CHANGE if ln["who"] != prev["who"] else PAUSE_SAME
            pcm += bytes(int(gap * RATE) * 2)
            t = len(pcm) / 2 / RATE
        mp3 = os.path.join(build, f"l{i:03}.mp3")
        got = await speak(ln, cast, mp3)
        if not got:
            sys.exit(f"no word timings for line {i}")
        data = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", str(RATE), "-"],
                              capture_output=True, check=True).stdout
        pcm += data
        ln.update(start=round(t, 3), end=round(len(pcm) / 2 / RATE, 3))
        words += [{"word": w["word"], "start": round(t + w["start"], 3), "end": round(t + w["end"], 3), "speaker": ln["who"]} for w in got]
        t, prev = ln["end"], ln
        os.remove(mp3)
    with wave.open(os.path.join(build, "voice.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE), w.writeframes(bytes(pcm))
    json.dump(lines, open(os.path.join(build, "lines.json"), "w"), indent=1)
    json.dump({"segments": [{"words": words}]}, open(os.path.join(build, "transcript.json"), "w"), indent=1)
    print(f"{len(lines)} lines, {len(words)} words, {t:.1f} s, {len(words) / t * 60:.0f} wpm including pauses")


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1]))
