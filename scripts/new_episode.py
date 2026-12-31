#!/usr/bin/env python3
"""python scripts/new_episode.py <id> : create the plan templates and a film.json skeleton."""
import json, os, sys

HINTS = {"premise": "idea, audience, promise", "script": "voice-over text with beat markers",
         "beats": "scene by scene: purpose, location, characters, emotion, new information, change of look",
         "shotlist": "shot size, camera purpose, duration", "acting": "key poses and expressions per beat",
         "sound": "cues per beat", "risk": "what could go wrong, what is weak"}

def main(eid, root="episodes"):
    ep = os.path.join(root, eid)
    os.makedirs(os.path.join(ep, "plan"))
    for name, hint in HINTS.items():
        open(os.path.join(ep, "plan", name + ".md"), "w").write("# %s\n\nTODO: %s\n" % (name, hint))
    skeleton = {"title": eid, "voices": {"narrator": {"voice": "en-NG-AbeoNeural"}, "mama": {"voice": "en-NG-EzinneNeural"}},
                "scenes": [{"location": "market", "tod": "morning", "music": "warm", "purpose": "TODO",
                            "actors": [{"id": "mama", "x": 960}],
                            "beats": [{"say": ["mama", "Replace me."], "expr": {"mama": "smile"}, "shot": {"on": "mama", "zoom": 1.5},
                                       "do": [{"who": "mama", "action": "wave", "dur": 1.2}]}]}]}
    json.dump(skeleton, open(os.path.join(ep, "film.json"), "w"), indent=1)

if __name__ == "__main__":
    main(*sys.argv[1:])
