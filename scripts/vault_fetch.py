#!/usr/bin/env python3
"""Download CCS, its sfx and the MIT reference packages from SaltVault (outside the repo).
Prints only names relevant to this project, because the workflow log is public."""
import hashlib, json, os, re, subprocess, sys, tarfile, zipfile

WANT = re.compile(r"cartoon.?cast|(^|[^a-z])ccs|sfx|zelva|claude.?animated", re.I)

def sv(*a):
    r = subprocess.run(["saltvault", *a], capture_output=True, text=True)
    if r.returncode:
        sys.exit("saltvault %s failed: %s" % (a[0], (r.stdout + r.stderr)[-600:]))
    return json.loads(r.stdout)

def direct_get(entries, out):
    """Fallback when the index msg_id is stale: find the message by its SV1 caption. Read-only."""
    from saltvault import SaltVaultClient, SaltVaultConfig
    from saltvault.tg_index import decode_file_caption
    client = SaltVaultClient(SaltVaultConfig.from_env())
    space = client._get_ready_space(None)
    cid, ah = str(space["tg_channel_id"]), space.get("tg_access_hash")

    async def work(backend, guard):
        msgs = await backend.list_channel_messages(cid, ah)
        print("channel messages:", len(msgs), sorted(msgs[0]) if msgs else [])
        for f, name in entries:
            found = None
            for m in msgs:
                cap = m.get("caption") or m.get("message") or m.get("text") or ""
                mid = m.get("msg_id") or m.get("id") or m.get("message_id")
                meta = decode_file_caption(cap) or {}
                if f["id"] in (meta.get("id"), meta.get("file_id")) or f["id"] in cap:
                    found = mid
            if not found:
                # index stores (server id << 20); try the server id itself
                found = f["parts"][0]["msg_id"] >> 20
            dest = os.path.join(out, name)
            try:
                await backend.download_message_to_file(tg_channel_id=cid, tg_access_hash=ah, tg_message_id=int(found),
                    out_path=__import__("pathlib").Path(dest), expected_size=f["size"], resume_offset=0,
                    should_abort=guard.should_abort)
            except Exception as e:
                print("direct get failed", name, "msg", found, e)
                continue
            digest = hashlib.sha256(open(dest, "rb").read()).hexdigest()
            if digest != f["sha256"]:
                os.remove(dest)
                sys.exit("checksum mismatch for " + name)
            print("verified", name, "msg", found)

    client._with_leased_backend(work)

def main():
    res = sv("ls", "--recursive", "--refresh")
    files = res.get("files") or res.get("data", {}).get("files") or []
    print("vault file count:", len(files), "keys:", sorted(files[0]) if files else sorted(res))
    hits = [f for f in files if WANT.search(json.dumps([f.get("name"), f.get("real_name"), f.get("folder"), f.get("path")]))]
    out = "/tmp/dl"
    os.makedirs(out, exist_ok=True)
    pending = []
    for f in hits:
        name = os.path.basename(f["name"])
        print("match:", f["id"], name, f.get("path"), f.get("size"), f.get("sha256"))
        if f["size"] < 600e6 and name.endswith((".zip", ".tar.gz", ".skill")):
            r = subprocess.run(["saltvault", "get", f["id"], os.path.join(out, name)], capture_output=True)
            if r.returncode:
                pending.append((f, name))
    if pending:
        direct_get(pending, out)
    for name in os.listdir(out):
        p = os.path.join(out, name)
        base = "/tmp/ccs" if re.search(r"^cartoon|^ccs|sfx", name, re.I) else "/tmp/refs"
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
