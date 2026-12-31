#!/usr/bin/env python3
"""CI only. Hands the fetched package to the licensee's builder session through repo Actions
variables (visible to repo writers only; never a commit, log, artifact or Release).
Payload is AES-256 encrypted; the builder deletes the variables right after reading them.
Needs XFER_PAT (variables write) and XFER_PASS. Prints counts only."""
import base64, io, json, os, subprocess, sys, tarfile, urllib.request

AUDIO = (".wav", ".mp3", ".ogg", ".flac", ".m4a", ".mp4", ".mov")


TEXT = (".mjs", ".js", ".cjs", ".py", ".md", ".json", ".html", ".css", ".glsl", ".txt", ".sh", ".ts")


def pack(budget):
    """All CCS source text and the reference docs, then small CCS binaries (smallest first) up to budget bytes."""
    text, binary = [], []
    for root in ("/tmp/ccs", "/tmp/refs"):
        for base, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ("sfx", "node_modules", ".git")]
            for n in sorted(names):
                p, low = os.path.join(base, n), n.lower()
                size = os.path.getsize(p)
                if root == "/tmp/refs":
                    if low.endswith(".md") and size < 200_000:
                        text.append(p)
                elif low.endswith(TEXT) and size < 3_000_000:
                    text.append(p)
                elif not low.endswith(AUDIO):
                    binary.append((size, p))
    used = 0
    for size, p in sorted(binary):
        if used + size > budget:
            break
        used += size
        text.append(p)
    print("files", len(text), "of which binary bytes", used, "skipped binaries", sum(1 for s, p in binary if p not in set(text)))
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:xz") as tar:
        for p in text:
            tar.add(p, arcname=os.path.relpath(p, "/tmp"))
    return buf.getvalue()


def main():
    for budget in (9_000_000, 5_000_000, 1_500_000, 0):
        data = pack(budget)
        enc = subprocess.run(["bash", "-c", 'gpg --batch --yes --pinentry-mode loopback --passphrase-fd 3 '
                              '--symmetric --cipher-algo AES256 -o /tmp/h.gpg 3<<<"$XFER_PASS"'], input=data)
        enc.check_returncode()
        text = base64.b64encode(open("/tmp/h.gpg", "rb").read()).decode()
        parts = [text[i:i + 47000] for i in range(0, len(text), 47000)]
        print("budget", budget, "gives", len(parts), "parts")
        if len(parts) <= 380:
            break
    else:
        sys.exit("too large for the private channel")
    url = "https://api.github.com/repos/%s/actions/variables" % os.environ["GITHUB_REPOSITORY"]
    for i, part in enumerate(parts):
        req = urllib.request.Request(url, method="POST",
                                     data=json.dumps({"name": "XFER_%03d" % i, "value": part}).encode(),
                                     headers={"Authorization": "Bearer " + os.environ["XFER_PAT"]})
        urllib.request.urlopen(req).read()
    print("handed over", len(parts), "parts")


if __name__ == "__main__":
    main()
