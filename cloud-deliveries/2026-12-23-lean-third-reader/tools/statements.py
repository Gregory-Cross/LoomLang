#!/usr/bin/env python3
"""statements.py OLD NEW (two folders reference/lean/E3): which theorem statements and definitions of OLD are not in NEW word for word, comments aside."""
import re, sys
from pathlib import Path
def decls(folder):
    out = {}
    for f in sorted(Path(folder).glob("LoomE3/**/*.lean")):
        if f.parent.name == "Edition3": continue
        text = re.sub(r"/-.*?-/|--[^\n]*", "", f.read_text(encoding="utf-8"), flags=re.S)
        for p in re.split(r"\n(?=(?:@\[[^\]]*\] )?(?:noncomputable |private |partial )*(?:def|theorem|inductive|structure|abbrev)\b)", text)[1:]:
            kind, name = re.match(r"(?:@\[[^\]]*\] )?(?:noncomputable |private |partial )*(\w+) (\S+)", p).groups()
            body = p
            if kind == "theorem": body = re.split(r":=\s*(?:by\b|\n|fun|⟨|\w|\.)", p)[0] if ":=" in p else p.split("\n  |")[0]
            out[(str(f.relative_to(folder)), kind, name)] = " ".join(body.split("\n\n")[0].split())
    return out
a, b = decls(sys.argv[1]), decls(sys.argv[2])
th = [k for k in a if k[1] == "theorem"]
print(f"{len(th)} theorems and {len(a) - len(th)} definitions before; {len(b)} declarations after")
for k in a:
    if k not in b: print("  gone:", *k)
    elif a[k] != b[k]: print("  changed:", *k)
