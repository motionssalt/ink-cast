#!/usr/bin/env python3
"""Pre-commit guard: secrets, CCS package files, third-party game assets."""
import hashlib, os, re, subprocess, sys

MARK = "CCS-FREE" + "-1"
MARK_OK = {"docs/BUILD_PROMPT.md", "docs/ASSETS.md"}  # our own text that names the mark
SECRETS = [r"github_pat_[A-Za-z0-9_]{30,}", r"ghp_[A-Za-z0-9]{30,}", r"\bsv_[0-9a-f]{32,}",
           r"(TELEGRAM_API_HASH|API_HASH)\s*[=:]\s*['\"]?[0-9a-f]{32}"]
BAD_PATH = re.compile(r"(^|/)(sfx|ccs|refs)/|\.(zip|tar\.gz|gpg)$|(^|/)(steve|alex|creeper|villager|mojang|minecraft)[^/]*\.(png|jpg|ogg|json)$", re.I)


VENDOR_OK = {"vendor/ccs.tar.gz.gpg", "vendor/ccs-sfx.tar.gz.gpg"}  # brief 3.2: encrypted only


def symmetric_gpg(data):
    """OpenPGP packet tag 3 (symmetric-key encrypted session key), old or new format."""
    return len(data) > 16 and (data[0] == 0xC3 or data[0] & 0xFC == 0x8C)


def files(root):
    r = subprocess.run(["git", "-C", root, "ls-files", "-co", "--exclude-standard", "-z"], capture_output=True, check=True)
    return [p for p in r.stdout.decode().split("\0") if p]


def ccs_hashes(d):
    out = set()
    for base, _, names in os.walk(d or ""):
        for n in names:
            p = os.path.join(base, n)
            if os.path.isfile(p) and os.path.getsize(p) > 200:
                with open(p, "rb") as fh:
                    out.add(hashlib.sha256(fh.read()).hexdigest())
    return out


def check(root=".", ccs_dir=None):
    problems, known = [], ccs_hashes(ccs_dir)
    for f in files(root):
        p = os.path.join(root, f)
        if not os.path.isfile(p):
            continue
        if f in VENDOR_OK:
            with open(p, "rb") as fh:
                if not symmetric_gpg(fh.read(64)):
                    problems.append(f"{f}: not GnuPG symmetric encryption")
            continue
        if BAD_PATH.search(f):
            problems.append(f"{f}: forbidden path")
        with open(p, "rb") as fh:
            data = fh.read()
        text = data.decode("utf-8", "ignore")
        if MARK in text and f not in MARK_OK:
            problems.append(f"{f}: carries the CCS edition mark")
        if any(re.search(x, text) for x in SECRETS):
            problems.append(f"{f}: looks like a secret")
        if known and len(data) > 200 and hashlib.sha256(data).hexdigest() in known:
            problems.append(f"{f}: identical to a CCS package file")
    return problems


if __name__ == "__main__":
    bad = check(sys.argv[1] if len(sys.argv) > 1 else ".", os.environ.get("CCS_DIR", "/tmp/ccs"))
    print("\n".join(bad) or "guard: OK")
    sys.exit(1 if bad else 0)
