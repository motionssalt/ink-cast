"""python -m bc.render episodes/<id> [--slice i/n] [--fps 30] [--size 1920x1080] [--out file.mp4]
   python -m bc.render episodes/<id> --stills 1.0,5.5 --out dir"""
import argparse, json, os, subprocess, sys
from multiprocessing import Pool
from . import film as F

def load_film(ep, size):
    data = F.load(os.path.join(ep, "film.json"))
    vp = os.path.join(ep, "build", "voice.json")
    voice = json.load(open(vp)) if os.path.exists(vp) else None
    return F.Film(data, voice, *size)

_film = None

def _init(ep, size):
    global _film
    _film = load_film(ep, size)

def _frame(t):
    return _film.frame(t).tobytes()

def frame_range(total, fps, i, n):
    N = int(round(total * fps))
    return N * i // n, N * (i + 1) // n

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("episode"); ap.add_argument("--slice", default="0/1"); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--size", default="1920x1080"); ap.add_argument("--out", default="out.mp4")
    ap.add_argument("--stills"); ap.add_argument("--jobs", type=int, default=os.cpu_count())
    a = ap.parse_args(argv)
    size = tuple(int(x) for x in a.size.split("x"))
    film = load_film(a.episode, size)
    if a.stills:
        os.makedirs(a.out, exist_ok=True)
        for s in a.stills.split(","):
            film.frame(float(s)).save(os.path.join(a.out, "t%07.2f.jpg" % float(s)), quality=85)
        return
    i, n = (int(x) for x in a.slice.split("/"))
    lo, hi = frame_range(film.total, a.fps, i, n)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", a.size, "-r", str(a.fps),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    with Pool(a.jobs, _init, (a.episode, size)) as pool:
        for buf in pool.imap(_frame, (k / a.fps for k in range(lo, hi)), chunksize=4):
            ff.stdin.write(buf)
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    print("rendered frames %d..%d of %.1fs" % (lo, hi, film.total))

if __name__ == "__main__":
    main()
