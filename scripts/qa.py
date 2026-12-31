#!/usr/bin/env python3
"""Loudness, peak and (for video) black, freeze and duration checks.
Usage: qa.py FILE [--seconds N]"""
import argparse, json, re, subprocess, sys


def ff(path, *args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, *args, "-f", "null", "-"],
                          capture_output=True, text=True, check=True).stderr


def check(path, seconds=None):
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", path],
                                     capture_output=True, text=True, check=True).stdout)
    kinds = {s["codec_type"] for s in info["streams"]}
    report = {"duration": float(info["format"]["duration"])}
    problems = []
    if "audio" in kinds:
        log = ff(path, "-vn", "-af", "ebur128=peak=true")
        summary = log[log.rfind("Summary:"):]
        report["lufs"] = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summary).group(1))
        report["true_peak"] = float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summary).group(1))
        if abs(report["lufs"] + 14) > 1.0:
            problems.append(f"loudness {report['lufs']} LUFS is not -14 +/- 1")
        if report["true_peak"] > -1.0:
            problems.append(f"true peak {report['true_peak']} dBTP is above -1")
    else:
        problems.append("no audio stream")
    if "video" in kinds:
        log = ff(path, "-an", "-vf", "blackdetect=d=0.5:pix_th=0.1,freezedetect=n=-60dB:d=3")
        report["black"] = len(re.findall(r"black_start", log))
        report["freeze"] = len(re.findall(r"freeze_start", log))
        problems += [f"{report[k]} {k} span(s)" for k in ("black", "freeze") if report[k]]
    if seconds and abs(report["duration"] - seconds) > 0.5:
        problems.append(f"duration {report['duration']:.1f} s, expected {seconds:.1f}")
    return report, problems


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--seconds", type=float)
    a = ap.parse_args()
    report, problems = check(a.file, a.seconds)
    print(json.dumps(dict(report, problems=problems)))
    sys.exit(1 if problems else 0)
