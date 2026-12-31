#!/usr/bin/env python3
"""Enforce the plan-first rules (build prompt 3.7) on episodes/<id>."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from bc import film as F, acting, character, world

PLANS = ["premise", "script", "beats", "shotlist", "acting", "sound", "risk"]
MAX_SCENE, MAX_SHOT = 60.0, 12.0

def audit(ep, voice=None):
    bad = []
    for p in PLANS:
        path = os.path.join(ep, "plan", p + ".md")
        if not os.path.exists(path) or len(open(path).read().strip()) < 80 or "TODO" in open(path).read():
            bad.append("plan/%s.md missing or unfinished" % p)
    data = F.load(os.path.join(ep, "film.json"))
    beats, scenes, total = F.timing(data, voice)
    prev = None
    for i, (sc, (a, z)) in enumerate(zip(data["scenes"], scenes)):
        if not sc.get("purpose"):
            bad.append("scene %d: no purpose" % i)
        if sc["location"] not in world.LOCATIONS:
            bad.append("scene %d: unknown location" % i)
        if z - a > MAX_SCENE:
            bad.append("scene %d: %.0fs without a location change" % (i, z - a))
        look = (sc["location"], sc.get("tod"), sc.get("music"), sc.get("weather"))
        if look == prev:
            bad.append("scene %d: no visual or music change from previous" % i)
        prev = look
    for b in beats:
        d, sc = b["data"], data["scenes"][b["scene"]]
        ids = [x["id"] for x in sc["actors"]]
        if b["end"] - b["start"] > MAX_SHOT:
            bad.append("%s: shot longer than %ds" % (b["id"], MAX_SHOT))
        if "shot" not in d:
            bad.append("%s: no shot" % b["id"])
        if "say" in d:
            who = d["say"][0]
            if who not in data["voices"]:
                bad.append("%s: no voice for %s" % (b["id"], who))
            if who != "narrator" and who not in ids:
                bad.append("%s: speaker %s not in scene" % (b["id"], who))
            if who != "narrator" and who not in d.get("expr", {}):
                bad.append("%s: speaker has no expression" % b["id"])
        for a in d.get("do", []):
            if a["who"] not in ids:
                bad.append("%s: actor %s not in scene" % (b["id"], a["who"]))
            if a["action"] not in acting.ACTIONS + acting.MOVES + ["appear", "drop", "take"]:
                bad.append("%s: unknown action %s" % (b["id"], a["action"]))
            if a["action"] in ("give", "take", "drop") and not d.get("sfx"):
                bad.append("%s: contact without a sound" % b["id"])
        for e in d.get("expr", {}).values():
            if e not in character.EXPRESSIONS:
                bad.append("%s: unknown expression %s" % (b["id"], e))
    first = beats[0]
    if first["voice_at"] > 2 or not (first["data"].get("do") or first["data"].get("sfx")):
        bad.append("hook: something must be said and happen inside the first 2 seconds")
    return bad, total

if __name__ == "__main__":
    bad, total = audit(sys.argv[1])
    print("\n".join(bad) or "plan audit: PASS (estimated %.0fs)" % total)
    sys.exit(1 if bad else 0)
