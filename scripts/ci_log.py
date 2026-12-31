#!/usr/bin/env python3
"""Publish a redacted CI log to the `ci-logs` branch (runner logs are not reachable from every builder).
Usage: ci_log.py <logfile> <name>"""
import base64, json, os, re, sys, urllib.request, urllib.error

def redact(text, env=os.environ):
    for k in ("SALTVAULT_API_KEY", "TELEGRAM_API_ID", "TELEGRAM_API_HASH", "ARTIFACT_PASSPHRASE", "GH_TOKEN"):
        if env.get(k):
            text = text.replace(env[k], "<%s>" % k)
    text = re.sub(r"(sv_|github_pat_|ghs_|ghp_)[A-Za-z0-9_]{16,}", "<token>", text)
    text = re.sub(r"\+\d{8,15}", "<phone>", text)
    return re.sub(r'("?session_string"?\s*[:=]\s*)\S+', r"\1<session>", text)

def api(path, method="GET", data=None):
    url = "https://api.github.com/repos/%s/%s" % (os.environ["GITHUB_REPOSITORY"], path)
    req = urllib.request.Request(url, method=method, data=json.dumps(data).encode() if data else None,
                                 headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"]})
    return json.load(urllib.request.urlopen(req))

def main():
    log, name = sys.argv[1], sys.argv[2]
    text = redact(open(log, errors="replace").read())[-60000:]
    try:
        api("git/ref/heads/ci-logs")
    except urllib.error.HTTPError:
        head = api("git/ref/heads/main")["object"]["sha"]
        api("git/refs", "POST", {"ref": "refs/heads/ci-logs", "sha": head})
    api("contents/reports/ci/%s-%s.log" % (os.environ["GITHUB_RUN_ID"], name), "PUT",
        {"message": "ci log", "branch": "ci-logs", "content": base64.b64encode(text.encode()).decode()})

if __name__ == "__main__":
    main()
