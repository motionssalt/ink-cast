#!/usr/bin/env python3
"""Create episodes/<id>/plan templates. Usage: new_episode.py <id>"""
import os, re, sys

TEMPLATES = {
    "premise.md": "", "script.md": "", "beats.md": "", "acting.md": "", "sound.md": "", "risk.md": "",
    "shots.md": "", "assets.md": "| id | type | status | shots | path |\n|---|---|---|---|---|\n",
    "deviations.md": "# Deviations\n\nnone\n",
}
SHOT_EXAMPLE = """<!-- Copy this block per shot; see scripts/plan_audit.py for the rules.
## S01 | 1.0s
- size:
- camera: static
- reason: none
- location:
- time:
- characters:
- assets:
- hook:
| t | body | face | hands | voice | sound | camera |
|---|---|---|---|---|---|---|
| 0.0 |  |  |  |  |  |  |
| 0.5 |  |  |  |  |  |  |
-->
"""


def create(ep, root="episodes"):
    if not re.fullmatch(r"[a-z0-9-]+", ep):
        sys.exit("id: lower-case letters, digits and hyphens")
    plan = os.path.join(root, ep, "plan")
    os.makedirs(plan)  # never overwrite an existing plan
    for name, body in TEMPLATES.items():
        with open(os.path.join(plan, name), "w") as f:
            f.write(SHOT_EXAMPLE if name == "shots.md" else body)
    return plan


if __name__ == "__main__":
    print(create(sys.argv[1]))
