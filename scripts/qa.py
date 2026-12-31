#!/usr/bin/env python3
"""QA of a finished video: black, frozen picture, loudness, true peak, duration. Writes a report, exit 1 on failure."""
import json, os, re, subprocess, sys

def run(*a):
    return subprocess.run(a, capture_output=True, text=True).stderr

def main(video, expected, report):
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,nb_frames",
                                       "-of", "json", video], capture_output=True, text=True).stdout)
    dur = float(probe["format"]["duration"])
    black = re.findall(r"black_duration:([\d.]+)", run("ffmpeg", "-i", video, "-vf", "blackdetect=d=0.5:pix_th=0.05", "-an", "-f", "null", "-"))
    frozen = [float(x) for x in re.findall(r"freeze_duration: ([\d.]+)", run("ffmpeg", "-i", video, "-vf", "freezedetect=n=-60dB:d=3", "-an", "-f", "null", "-"))]
    e = run("ffmpeg", "-i", video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-")
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    checks = {"duration": abs(dur - expected) < .5, "no_black": not black, "no_long_freeze": not frozen,
              "loudness": -15.5 <= lufs <= -12.5, "true_peak": peak < -1.0}
    out = {"duration": dur, "expected": expected, "black": black, "frozen": frozen, "lufs": lufs, "true_peak": peak,
           "streams": probe["streams"], "checks": checks}
    json.dump(out, open(report, "w"), indent=1)
    print(json.dumps(out))
    return 0 if all(checks.values()) else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], float(sys.argv[2]), sys.argv[3]))
