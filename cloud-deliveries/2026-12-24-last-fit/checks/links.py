#!/usr/bin/env python3
"""links.py TREE    Every link inside the repository on the pages of reference/lean, docs/start, examples and README.md: is there such a file, and such a heading?"""
import re, sys
from pathlib import Path
T = Path(sys.argv[1]).resolve(); bad = n = 0
def heads(p):
    seen, out = {}, set()
    for h in re.findall(r"(?m)^#+ +(.*?)\s*$", re.sub(r"(?s)```.*?```|~~~.*?~~~", "", p.read_text(encoding="utf-8"))):
        s = re.sub(r"[^\w\- ]", "", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).lower()).replace(" ", "-"); k = seen.get(s, 0); seen[s] = k + 1; out.add(s if not k else f"{s}-{k}")
    return out
for p in [T / "README.md", *(T / "reference/lean").glob("*.md"), *(T / "reference/lean").glob("*/*.md"), *(T / "docs/start").glob("*.md"), *(T / "examples").glob("*.md"), *(T / "examples").glob("*/README.md")]:
    for link, at in re.findall(r"\]\((?!https?:|mailto:)([^)#\s]*)#?([^)\s]*)\)", re.sub(r"(?s)```.*?```", "", p.read_text(encoding="utf-8"))):
        q = p.parent / link if link else p; n += 1
        if not q.exists() or at and q.suffix == ".md" and at not in heads(q): bad += 1; print("BROKEN", p.relative_to(T).as_posix(), link, at)
print(f"{n} links, {bad} broken"); sys.exit(bool(bad))
