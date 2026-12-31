#!/usr/bin/env python3
"""Download CCS, its sfx and the MIT reference packages from SaltVault (outside the repo).
Prints only names relevant to this project, because the workflow log is public."""
import json, os, re, subprocess, sys, tarfile, zipfile

WANT = re.compile(r"cartoon.?cast|(^|[^a-z])ccs|sfx|zelva|claude.?animated", re.I)

def sv(*a):
    r = subprocess.run(["saltvault", *a], capture_output=True, text=True)
    if r.returncode:
        sys.exit("saltvault %s failed: %s" % (a[0], (r.stdout + r.stderr)[-600:]))
    return json.loads(r.stdout)

def main():
    res = sv("ls", "--recursive", "--refresh")
    files = res.get("files") or res.get("data", {}).get("files") or []
    print("vault file count:", len(files), "keys:", sorted(files[0]) if files else sorted(res))
    hits = [f for f in files if WANT.search(json.dumps([f.get("name"), f.get("real_name"), f.get("folder"), f.get("path")]))]
    out = "/tmp/dl"
    os.makedirs(out, exist_ok=True)
    for f in hits:
        name = os.path.basename(f.get("name") or f.get("real_name") or f["id"])
        print("match:", f["id"], name, f.get("folder"), f.get("size"), f.get("sha256"))
        if (f.get("size") or 0) < 600e6 and name.endswith((".zip", ".tar.gz", ".skill")):
            sv("get", f["id"], os.path.join(out, name))
    for name in os.listdir(out):
        p = os.path.join(out, name)
        base = "/tmp/ccs" if re.search(r"cartoon|ccs|sfx", name, re.I) else "/tmp/refs"
        dest = os.path.join(base, re.sub(r"\.(zip|tar\.gz|skill)$", "", name))
        os.makedirs(dest, exist_ok=True)
        if name.endswith(".tar.gz"):
            tarfile.open(p).extractall(dest, filter="data")
        else:
            zipfile.ZipFile(p).extractall(dest)
        print("unpacked", name, "->", dest)
    if not os.path.isdir("/tmp/ccs"):
        sys.exit("CCS package not found in this key's channel")

if __name__ == "__main__":
    main()
