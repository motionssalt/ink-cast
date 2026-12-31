#!/usr/bin/env python3
"""Stage 1 and 2 gates. Usage: plan_audit.py episodes/<id> [--assets-closed]

shots.md format, one block per shot:
  ## S01 | 4.0s
  - size: / camera: / reason: / location: / time: / characters: / assets: a, b / hook: (first shot)
  | t | body | face | hands | voice | sound | camera |     t = seconds from shot start
Write 'none' when nothing applies; blank cells fail."""
import os, re, sys

COLUMNS = ["t", "body", "face", "hands", "voice", "sound", "camera"]
FIELDS = ["size", "camera", "reason", "location", "time", "characters", "assets"]
FILES = ["premise.md", "script.md", "beats.md", "shots.md", "assets.md", "acting.md", "sound.md", "risk.md"]
MAX_ROW_GAP, MAX_UNCHANGED = 0.6, 3.0
STILL = {"static", "locked", "none", "hold"}


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_shots(text):
    shots = []
    for block in re.split(r"(?m)^## ", text)[1:]:
        head, *body = block.splitlines()
        m = re.match(r"(\S+)\s*\|\s*([\d.]+)\s*s", head)
        shot = {"id": m.group(1) if m else head.strip(), "dur": float(m.group(2)) if m else None,
                "fields": {}, "rows": [], "header": None}
        for line in body:
            f = re.match(r"-\s*(\w+)\s*:\s*(.*)", line)
            if f:
                shot["fields"][f.group(1).lower()] = f.group(2).strip()
            elif line.lstrip().startswith("|"):
                c = cells(line)
                if set("".join(c)) <= set("-: "):
                    continue
                if shot["header"] is None:
                    shot["header"] = [x.lower() for x in c]
                else:
                    shot["rows"].append(c)
        shots.append(shot)
    return shots


def parse_manifest(text):
    out = {}
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            c = cells(line)
            if len(c) >= 5 and c[0].lower() != "id" and not set("".join(c)) <= set("-: "):
                out[c[0]] = {"type": c[1], "status": c[2].lower(), "shots": re.findall(r"[\w-]+", c[3]), "path": c[4]}
    return out


def audit(shots_text, manifest_text):
    errors, shots, manifest = [], parse_shots(shots_text), parse_manifest(manifest_text)
    if not shots:
        return ["shots.md has no shots"]
    if shots[0]["fields"].get("hook", "").lower() in ("", "none"):
        errors.append(f"{shots[0]['id']}: no hook in the first 2 seconds")
    last_key, since, clock = None, 0.0, 0.0
    for s in shots:
        sid, fields = s["id"], s["fields"]
        if s["dur"] is None:
            errors.append(f"{sid}: heading needs '| <seconds>s'")
            continue
        errors += [f"{sid}: field '{k}' is missing or empty" for k in FIELDS if not fields.get(k) and k != "reason"]
        move = fields.get("camera", "").lower()
        if move and move not in STILL and fields.get("reason", "").lower() in ("", "none"):
            errors.append(f"{sid}: camera move '{move}' has no stated reason")
        for name in filter(None, (a.strip() for a in fields.get("assets", "").split(","))):
            if name == "none":
                continue
            if name not in manifest:
                errors.append(f"{sid}: asset '{name}' is not in assets.md")
            elif sid not in manifest[name]["shots"]:
                errors.append(f"{sid}: assets.md does not list this shot for '{name}'")
        if not s["rows"]:
            errors.append(f"{sid}: no micro-beat table")
        elif s["header"] != COLUMNS:
            errors.append(f"{sid}: table columns must be {' | '.join(COLUMNS)}")
        else:
            times = []
            for i, row in enumerate(s["rows"]):
                if len(row) != len(COLUMNS) or not all(row):
                    errors.append(f"{sid} row {i + 1}: empty or missing field")
                    continue
                try:
                    t = float(row[0])
                except ValueError:
                    errors.append(f"{sid} row {i + 1}: bad time '{row[0]}'")
                    continue
                times.append(t)
                key = tuple(row[j].lower() for j in (1, 2, 3, 6))
                if key != last_key:
                    last_key, since = key, clock + t
                elif clock + t - since > MAX_UNCHANGED:
                    errors.append(f"{sid} row {i + 1}: picture unchanged for more than {MAX_UNCHANGED} s")
                    since = clock + t
            edges = [0.0] + times + [s["dur"]]
            if times != sorted(times) or max(b - a for a, b in zip(edges, edges[1:])) > MAX_ROW_GAP + 1e-6:
                errors.append(f"{sid}: rows must run in order at most {MAX_ROW_GAP} s apart and cover the shot")
        clock += s["dur"]
    return errors


def missing_assets(manifest_text):
    return sorted(k for k, v in parse_manifest(manifest_text).items()
                  if v["status"] not in ("exists", "created") or v["path"] in ("", "-", "none"))


def main():
    plan = os.path.join(sys.argv[1], "plan")
    errors = [f"missing or empty plan/{f}" for f in FILES
              if not os.path.exists(os.path.join(plan, f)) or not open(os.path.join(plan, f)).read().strip()]
    if not errors:
        shots, manifest = (open(os.path.join(plan, f)).read() for f in ("shots.md", "assets.md"))
        errors = audit(shots, manifest)
        if "--assets-closed" in sys.argv:
            errors += [f"asset '{a}' is still missing" for a in missing_assets(manifest)]
    print("\n".join(errors) or "plan audit: PASS")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
