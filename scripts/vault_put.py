#!/usr/bin/env python3
"""Upload finished files to SaltVault one at a time (one Telegram session) and append to docs/VAULT_INDEX.md.
Usage: vault_put.py /folder file [file ...]"""
import datetime, hashlib, json, os, subprocess, sys, time

def main(folder, files, tag):
    failed, rows = 0, []
    for p in files:
        for attempt in range(3):
            r = subprocess.run(["saltvault", "put", p, "--folder", folder, "--tag", tag], capture_output=True, text=True)
            if r.returncode == 0:
                f = json.loads(r.stdout)["file"]
                digest = hashlib.sha256(open(p, "rb").read()).hexdigest()
                rows.append("| %s | %s | %s | %d | %s | %s | %s |" % (f["id"], os.path.basename(p), folder, os.path.getsize(p), digest, tag, datetime.date.today()))
                print("uploaded", f["id"], os.path.basename(p))
                break
            print("put failed", os.path.basename(p), (r.stdout + r.stderr)[-300:])
            time.sleep(70 * (attempt + 1))  # honour lease cooldown / flood wait
        else:
            failed += 1
    if rows:
        os.makedirs("docs", exist_ok=True)
        path = "docs/VAULT_INDEX.md"
        if not os.path.exists(path):
            open(path, "w").write("# SaltVault index\n\n| id | name | folder | bytes | sha256 | tag | date |\n|---|---|---|---|---|---|---|\n")
        open(path, "a").write("\n".join(rows) + "\n")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2:], os.environ.get("VAULT_TAG", "blockcast")))
