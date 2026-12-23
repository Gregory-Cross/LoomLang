#!/usr/bin/env python3
"""Look for private things. usage: privacy.py FILE-OR-FOLDER... [--plant]   In a patch only added lines count, removed and context lines are listed apart."""
import pathlib, re, sys
plant = "--plant" in sys.argv; args = [a for a in sys.argv[1:] if a != "--plant"]
RULES = {"e-mail": r"[\w.+-]+@[\w-]+\.[\w.-]+", "home path": r"/(?:home|Users|root|tmp)/[\w.-]+|[A-Za-z]:\\+\w+|~/\w+", "key or token": r"(?i)\b(?:sk-[\w-]{8,}|gh[pous]_\w{8,}|AKIA\w{8,}|BEGIN [A-Z ]*PRIVATE KEY)|(?:password|secret|token)\s*[:=]\s*\S+",
         "session or chat link": r"claude\.ai/\S+|session_\w+", "number of a machine": r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "person": r"Gregory|Cross\b|grego\b|SpysyWeeb|[Oo]wner'?s name", "work folder": r"\.codex[\\/]reviews|_relay|owner-record"}
hits = {}
def look(name, n, line, kind):
    for k, r in RULES.items():
        for m in re.findall(r, line): hits.setdefault((kind, k, m if isinstance(m, str) else m[0]), []).append(f"{name}:{n}")
for a in args:
    a = pathlib.Path(a)
    for f in sorted(a.rglob("*")) if a.is_dir() else [a]:
        if not f.is_file() or "__pycache__" in f.parts or f.suffix == ".png": continue
        lines = f.read_text(errors="replace").splitlines()
        if plant: lines += ["+write to someone@example.org or see /home/someone/x, token: abcdef, 10.1.2.3"]; plant = False
        for n, l in enumerate(lines, 1):
            if f.suffix == ".patch": look(f.name, n, l[1:], "added" if l.startswith("+") else "removed" if l.startswith("-") else "context")
            else: look(str(f.relative_to(a.parent)), n, l, "file")
for (kind, k, m), at in sorted(hits.items()): print(f"{kind:8} {k:22} {m!r}: {len(at)} x, first {at[0]}")
print(len(hits), "different finds"); sys.exit(any(k in ("e-mail", "key or token", "session or chat link", "number of a machine") or k == "home path" and kind == "added" for kind, k, m in hits))
