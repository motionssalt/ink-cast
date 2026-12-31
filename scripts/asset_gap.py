#!/usr/bin/env python3
"""List missing assets of an episode; fail while any remain. Usage: asset_gap.py episodes/<id>"""
import os, sys
from plan_audit import missing_assets

if __name__ == "__main__":
    gaps = missing_assets(open(os.path.join(sys.argv[1], "plan", "assets.md")).read())
    print("\n".join(gaps) or "no missing assets")
    sys.exit(1 if gaps else 0)
