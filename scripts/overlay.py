#!/usr/bin/env python3
"""Build-time overlay. Works only on a throwaway copy of the package outside the repo.
  overlay.py prepare <pkg_dir> <work_dir>      copy the package, put our faces in, widen the face lists
  overlay.py cast <work_dir> <film_dir> id...  paint our recipes into <film_dir>/cast and tint the skin
"""
import json, os, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "castgen"))
EXTRA = ["sad", "sleepy", "smirk", "blink", "worry", "laugh", "joy", "crying", "concerned", "annoyed",
         "suspicious", "nervous", "content", "startled", "horrified", "smug"]
ENGINE = ["smile", "talk", "mad", "shock", "panic", "dead"]


def patch(path, old, new):
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        sys.exit("overlay patch no longer matches: " + path.name)
    path.write_text(text.replace(old, new), encoding="utf-8")


def install_hand_palette(rig_path, recipes):
    """Keep the original hand silhouette and add a skin-colored inset."""
    colors = {p.stem: json.loads(p.read_text())["skin"] for p in sorted(recipes.glob("*.json"))}
    if not colors or any(not re.fullmatch(r"#[0-9a-fA-F]{6}", color) for color in colors.values()):
        raise ValueError("Hand palette requires valid six-digit skin colors")
    # Only the arm tip has this radius; fail closed if upstream changes it.
    text = rig_path.read_text(encoding="utf-8")
    tip = re.compile(r"(?P<ctx>\w+)\.arc\((?P<x>\w+\[0\]),(?P<y>\w+\[1\]),11\.5,0,7\);(?P=ctx)\.fill\(\)")
    def inset(match):
        c, x, y = (match.group(key) for key in ("ctx", "x", "y"))
        return (match[0] + f";if(Object.hasOwn(INKCAST_HAND_COLORS,P.c)){{{c}.fillStyle=INKCAST_HAND_COLORS[P.c];"
                f"{c}.beginPath();{c}.arc({x},{y},8.25,0,2*Math.PI);{c}.fill();}}")
    result, count = tip.subn(inset, text)
    if count != 1:
        raise ValueError("Hand inset anchor does not uniquely match the rig")
    rig_path.write_text("const INKCAST_HAND_COLORS=" + json.dumps(colors) + ";\n" + result, encoding="utf-8")


def prepare(pkg, work):
    work = pathlib.Path(work)
    if work.resolve().is_relative_to(ROOT):
        sys.exit("work dir must be outside the repo")
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(pkg, work, ignore=shutil.ignore_patterns("__pycache__"))
    import faces
    out = work / "painter" / "faces"
    out.mkdir(exist_ok=True)
    for name in ENGINE + EXTRA:
        faces.face(name, {**faces.DEFAULT, "line": 21, "brow_w": 32}).save(out / (name + ".png"))
    patch(work / "painter" / "draw.py", 'FACES = ["smile", "panic", "dead", "shock", "mad", "talk"]',
          "FACES = " + json.dumps(ENGINE + EXTRA))
    patch(work / "engine" / "index.html", "PARTS=['t','h','smile','talk','mad','shock','panic','dead']",
          "PARTS=" + json.dumps(["t", "h"] + ENGINE + EXTRA))
    install_hand_palette(work / "engine" / "rig.js", ROOT / "cast")


def cast(work, film, ids):
    work, film = pathlib.Path(work), pathlib.Path(film)
    from PIL import Image
    import tint
    recipes = {}
    for cid in ids:
        recipes[cid] = json.loads((ROOT / "cast" / (cid + ".json")).read_text())
    skins = {cid: r.pop("skin") for cid, r in recipes.items()}
    for r in recipes.values():
        r.pop("face_set", None)
    film.mkdir(parents=True, exist_ok=True)
    people = film / "people.json"
    people.write_text(json.dumps(recipes))
    subprocess.run([sys.executable, str(work / "painter" / "draw.py"), str(film), str(people)], check=True)
    for cid, skin in skins.items():
        for view in ("34", "side"):
            path = film / "cast" / cid / (view + "_h.webp")
            im = Image.open(path)
            exif = im.getexif().tobytes()  # keeps the package's edition mark
            tint.tint(im, skin).save(path, "WEBP", quality=92, exif=exif)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(sys.argv[2], sys.argv[3])
    else:
        cast(sys.argv[2], sys.argv[3], sys.argv[4:])
