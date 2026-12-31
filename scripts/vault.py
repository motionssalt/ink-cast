#!/usr/bin/env python3
"""SaltVault operations (CI only). Sequential: one Telegram session.
  vault.py fetch                 CCS into /tmp/ccs, MIT refs into /tmp/refs
  vault.py put /folder file...   upload, re-download to verify, append docs/VAULT_INDEX.md
The workflow log is public, so only our own file names are printed."""
import datetime, hashlib, json, os, pathlib, re, subprocess, sys, tarfile, time, zipfile

WANT = re.compile(r"cartoon.?cast|(^|[^a-z])ccs|sfx|zelva|claude.?animated", re.I)
INDEX = "docs/VAULT_INDEX.md"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sv(*args):
    r = subprocess.run(["saltvault", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("saltvault %s failed: %s" % (args[0], (r.stdout + r.stderr)[-500:]))
    return json.loads(r.stdout)


def listing():
    res = sv("ls", "--recursive", "--refresh")
    return res.get("files") or res.get("data", {}).get("files") or []


def download(entry, dest):
    """`saltvault get`, falling back to a read-only lookup when the index message id is stale."""
    r = subprocess.run(["saltvault", "get", entry["id"], dest], capture_output=True)
    if r.returncode:
        from saltvault import SaltVaultClient, SaltVaultConfig
        client = SaltVaultClient(SaltVaultConfig.from_env())
        space = client._get_ready_space(None)
        cid, ah = str(space["tg_channel_id"]), space.get("tg_access_hash")

        async def work(backend, guard):
            found = None
            for m in await backend.list_channel_messages(cid, ah):
                cap = m.get("caption") or m.get("message") or m.get("text") or ""
                if entry["id"] in cap:
                    found = m.get("msg_id") or m.get("id") or m.get("message_id")
            await backend.download_message_to_file(
                tg_channel_id=cid, tg_access_hash=ah,
                tg_message_id=int(found or entry["parts"][0]["msg_id"] >> 20),
                out_path=pathlib.Path(dest), expected_size=entry["size"], resume_offset=0,
                should_abort=guard.should_abort)

        client._with_leased_backend(work)
    if sha(dest) != entry["sha256"]:
        os.remove(dest)
        raise RuntimeError("checksum mismatch for " + entry["id"])


def fetch():
    out = "/tmp/dl"
    os.makedirs(out, exist_ok=True)
    got_ccs = False
    for f in listing():
        name = os.path.basename(f["name"])
        if not WANT.search(json.dumps([f.get("name"), f.get("path")])) or not name.endswith((".zip", ".tar.gz", ".skill")):
            continue
        ccs = bool(re.search(r"cartoon|(^|[^a-z])ccs|sfx", name, re.I))
        download(f, os.path.join(out, name))
        dest = os.path.join("/tmp/ccs" if ccs else "/tmp/refs", re.sub(r"\.(zip|tar\.gz|skill)$", "", name))
        os.makedirs(dest, exist_ok=True)
        if name.endswith(".tar.gz"):
            with tarfile.open(os.path.join(out, name)) as t:
                t.extractall(dest, filter="data")
        else:
            with zipfile.ZipFile(os.path.join(out, name)) as z:
                z.extractall(dest)
        got_ccs |= ccs
        print("verified and unpacked", f["id"], name, f["size"], f["sha256"])
    if not got_ccs:
        sys.exit("CCS package not found in this key's channel")


def put(folder, paths, tag):
    for p in paths:
        digest = sha(p)
        for attempt in range(3):
            try:
                f = sv("put", p, "--folder", folder, "--tag", tag)["file"]
                break
            except RuntimeError as e:
                print(e)
                if attempt == 2:
                    raise
                time.sleep(70 * (attempt + 1))  # lease cooldown / flood wait
        entry = next(x for x in listing() if x["id"] == f["id"])
        check = "/tmp/verify.bin"
        download(entry, check)
        os.remove(check)
        if entry["sha256"] != digest:
            sys.exit("uploaded checksum differs: " + os.path.basename(p))
        if not os.path.exists(INDEX):
            with open(INDEX, "w") as fh:
                fh.write("# SaltVault index\n\n| id | name | folder | bytes | sha256 | tag | date |\n|---|---|---|---|---|---|---|\n")
        with open(INDEX, "a") as fh:
            fh.write("| %s | %s | %s | %d | %s | %s | %s |\n" % (
                f["id"], os.path.basename(p), folder, os.path.getsize(p), digest, tag, datetime.date.today()))
        print("uploaded and re-downloaded OK", f["id"], os.path.basename(p))


if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        fetch()
    else:
        put(sys.argv[2], sys.argv[3:], os.environ.get("VAULT_TAG", "inkcast"))
