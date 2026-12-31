#!/usr/bin/env python3
"""P1 feasibility: run CCS doctor, render a ~4 s film at two sizes, check slicing and --jobs.
Writes reports/speedtest.md. No package file names or contents are written."""
import glob, json, os, platform, re, shutil, subprocess, sys, time

OUT = "reports/speedtest.md"
lines = []


def log(s):
    print(s, flush=True)
    lines.append(s)


def run(cmd, cwd, timeout=2400):
    t = time.time()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    errs = [l for l in (r.stdout + r.stderr).splitlines() if re.search(r"error|fail|not found|missing|usage", l, re.I)]
    return r.returncode, time.time() - t, "\n".join(errs[-6:])[:700]


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_frames,width,height,r_frame_rate", "-of", "json", path],
                       capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"][0]
    num, den = map(int, s["r_frame_rate"].split("/"))
    frames = int(s["nb_read_frames"])
    return frames, s["width"], s["height"], frames * den / num


def psnr(a, b):
    r = subprocess.run(["ffmpeg", "-i", a, "-i", b, "-lavfi", "psnr", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"min:([\d.]+|inf)", r.stderr)
    return m[-1] if m else "?"


def find_root():
    hits = glob.glob("/tmp/ccs/**/tools/studio.mjs", recursive=True)
    if not hits:
        sys.exit("studio.mjs not found")
    return os.path.dirname(os.path.dirname(min(hits, key=len)))


def film_dir(root):
    """The package's example film if there is one near 4 s, else a fresh scaffold."""
    found = []
    for p in glob.glob(root + "/**/film.json", recursive=True):
        d = os.path.dirname(p)
        if os.path.exists(os.path.join(d, "film.js")):
            try:
                cfg = json.load(open(p))
            except ValueError:
                continue
            dur = cfg.get("duration") or cfg.get("dur") or cfg.get("length")
            found.append((abs(float(dur or 99) - 4), "template" in d.lower(), d, dur))
    if found:
        found.sort()
        log(f"- film used: a packaged film (declared duration {found[0][3]} s, {len(found)} candidates)")
        return os.path.relpath(found[0][2], root)
    code, _, err = run(["node", "tools/studio.mjs", "new", "speed"], root)
    log(f"- film used: `new` scaffold (exit {code}) {err}")
    hits = glob.glob(root + "/**/speed/film.js", recursive=True)
    return os.path.relpath(os.path.dirname(hits[0]), root)


def set_size(root, film, w, h, fps):
    p = os.path.join(root, film, "film.json")
    cfg = json.load(open(p))
    cfg.update(w=w, h=h, fps=fps)
    json.dump(cfg, open(p, "w"))


def render(root, film, out, *extra):
    code, secs, err = run(["node", "tools/studio.mjs", "render", film, out, *extra], root)
    if code or not os.path.exists(out):
        log(f"  - FAILED exit {code}: {err}")
        return None
    return secs


def main():
    root = find_root()
    node = subprocess.run(["node", "-v"], capture_output=True, text=True).stdout.strip()
    log("# Speed test (GitHub-hosted runner)")
    log(f"\n- {platform.platform()}, {os.cpu_count()} CPU, node {node}")
    code, _, err = run(["node", "tools/studio.mjs", "doctor"], root)
    log(f"- doctor exit {code} {err if code else ''}")
    film = film_dir(root)
    code, _, err = run(["node", "tools/studio.mjs", "gate", film], root)
    log(f"- gate exit {code}")
    rates, ok = {}, False
    for w, h in ((960, 540), (1920, 1080)):
        set_size(root, film, w, h, 30)
        out = f"/tmp/full_{h}.mp4"
        secs = render(root, film, out)
        if secs is None:
            continue
        frames, gw, gh, dur = probe(out)
        rates[h] = secs / dur
        ok = True
        log(f"- {gw}x{gh}@30: {frames} frames, {dur:.2f} s film in {secs:.0f} s = {secs / dur:.1f} s per film second")
    if ok:
        set_size(root, film, 960, 540, 30)
        full = "/tmp/full_540.mp4"
        frames, _, _, dur = probe(full)
        mid = round(frames / 2) / 30
        a, b = "/tmp/a.mp4", "/tmp/b.mp4"
        if render(root, film, a, "--from", "0", "--to", str(mid)) and render(root, film, b, "--from", str(mid), "--to", str(dur)):
            open("/tmp/list.txt", "w").write(f"file '{a}'\nfile '{b}'\n")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "/tmp/list.txt",
                            "-c", "copy", "/tmp/joined.mp4"], check=True)
            jf = probe("/tmp/joined.mp4")[0]
            log(f"- slicing: {probe(a)[0]} + {probe(b)[0]} frames joined = {jf}, full = {frames}, "
                f"worst-frame PSNR joined vs full = {psnr('/tmp/joined.mp4', full)} dB")
        for j in (2, 4):
            secs = render(root, film, f"/tmp/j{j}.mp4", "--jobs", str(j))
            if secs:
                log(f"- --jobs {j} at 540p30: {secs / dur:.1f} s per film second")
    if 1080 in rates:
        total = rates[1080] * 600
        log(f"\n10-minute film at 1080p30 on one job: {total / 3600:.1f} h. "
            f"In 20 parallel slices: about {total / 20 / 60:.0f} min plus setup.")
    os.makedirs("reports", exist_ok=True)
    open(OUT, "w").write("\n".join(lines) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
