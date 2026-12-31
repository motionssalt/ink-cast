#!/usr/bin/env python3
"""Record every line with Edge TTS. Writes build/lines/*.wav, build/voice.json and build/lines.json.
--fake writes placeholder tones with estimated timings (offline tests)."""
import asyncio, json, os, subprocess, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from bc import film as F

async def tts(text, v, path):
    import edge_tts
    words = []
    com = edge_tts.Communicate(text, v["voice"], rate=v.get("rate", "+0%"), pitch=v.get("pitch", "+0Hz"), boundary="WordBoundary")
    with open(path, "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                a = ch["offset"] / 1e7
                words.append([ch["text"], round(a, 3), round(a + ch["duration"] / 1e7, 3)])
    return words

def to_wav(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ar", "48000", "-ac", "1", dst], check=True)

def duration(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()

def main(ep, fake=False):
    data = F.load(os.path.join(ep, "film.json"))
    out = os.path.join(ep, "build", "lines")
    os.makedirs(out, exist_ok=True)
    voice, lines = {}, []
    for bid, _, b in F.beat_ids(data):
        if "say" not in b:
            continue
        who, text = b["say"]
        wav = os.path.join(out, bid + ".wav")
        if fake:
            est = F.fake_voice(text)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=220:r=48000:d=%.3f" % est["dur"],
                            "-af", "volume=0.3", "-ac", "1", wav], check=True)
            words = est["words"]
        else:
            mp3 = wav[:-4] + ".mp3"
            for attempt in range(4):
                try:
                    words = asyncio.run(tts(text, data["voices"][who], mp3))
                    assert words and os.path.getsize(mp3) > 1000
                    break
                except Exception as e:
                    if attempt == 3:
                        raise
                    print("retry", bid, type(e).__name__)
                    asyncio.run(asyncio.sleep(5 * (attempt + 1)))
            to_wav(mp3, wav)
        # trim the service's trailing silence using the last word boundary
        dur = min(duration(wav), words[-1][2] + .25)
        voice[bid] = {"dur": round(dur, 3), "words": words}
    beats, _, total = F.timing(data, voice)
    for b in beats:
        if b["voice"] and "say" in b["data"]:
            lines.append({"beat": b["id"], "character": b["data"]["say"][0], "text": b["data"]["say"][1],
                          "start": round(b["voice_at"], 3), "end": round(b["voice_at"] + b["voice"]["dur"], 3)})
    json.dump(voice, open(os.path.join(ep, "build", "voice.json"), "w"))
    json.dump(lines, open(os.path.join(ep, "build", "lines.json"), "w"), indent=1)
    print("voiced %d lines, film length %.1fs" % (len(voice), total))

if __name__ == "__main__":
    main(sys.argv[1], "--fake" in sys.argv)
