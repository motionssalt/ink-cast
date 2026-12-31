#!/usr/bin/env python3
"""Temporary diagnostic: client signatures and part layout of the CCS entry (no secrets, no file content)."""
import inspect, json, subprocess, importlib, pkgutil, re
import saltvault
def sv(*a): return json.loads(subprocess.run(["saltvault", *a], capture_output=True, text=True).stdout)
r = sv("ls", "--recursive", "--refresh")
for f in r.get("files") or r["data"]["files"]:
    if re.search("cartoon|zelva|claude", f["name"], re.I):
        print(json.dumps({k: f.get(k) for k in ("id", "name", "path", "part_count", "parts", "size")}))
for m in pkgutil.iter_modules(saltvault.__path__):
    mod = importlib.import_module("saltvault." + m.name)
    for n, c in vars(mod).items():
        if getattr(c, "__module__", "") != mod.__name__: continue
        if inspect.isclass(c):
            for mn, fn in vars(c).items():
                if inspect.isfunction(fn): print(m.name, n + "." + mn, inspect.signature(fn))
        elif inspect.isfunction(c): print(m.name, n, inspect.signature(c))
