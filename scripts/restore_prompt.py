#!/usr/bin/env python3
"""Rebuild the prompt with the values held as Actions secrets (the GitHub token is not one and stays redacted)."""
import os, re

text = open("docs/BUILD_PROMPT.md").read()
for name in ("SALTVAULT_API_KEY", "TELEGRAM_API_ID", "TELEGRAM_API_HASH"):
    text = re.sub(rf"(?m)^({name}\s*=\s*)<REDACTED>", lambda m: m.group(1) + os.environ[name], text)
open("/tmp/INKCAST_BUILD_PROMPT.md", "w").write(text)
