#!/usr/bin/env python3
"""idle.py TREE    Each planted fault of the five folders of proofs: does its old text still occur exactly once in the file that it changes? One that doesn't is idle.
Reads only; whether a fault is also NOTICED is another question, and only the folder's own command answers it."""
import importlib.util, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve(); L = root / "reference/lean"; bad = total = 0
def load(p):
    old = sys.path[:]; sys.path[:0] = [str(p.parent), str(L / "E3/checks")]
    for n in ("check", "faults", "fingerprints", "texts", "tool", "build", "judge", "each_other"): sys.modules.pop(n, None)
    s = importlib.util.spec_from_file_location("t_" + p.parent.parent.name.replace("-", "") + p.stem, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path[:] = old; return m
for folder, file in (("E3", "faults.py"), ("E4", "faults.py"), ("E3-shelf", "check.py"), ("E4-shelf", "check.py"), ("E4-text", "faults.py"), ("E4-text", "tool.py")):
    p = L / folder / "checks" / file
    if not p.exists(): print(f"{folder}/{file}: not in this tree"); continue
    m = load(p); n = idle = free = 0
    for row in m.FAULTS:
        title = next(x for x in row if isinstance(x, str) and " " in x); r = list(row); flat = []
        if file == "check.py":                                  # title, file, old, new, more; or a list of (file, old, new) in the place of old; or a list of files and a pattern
            if isinstance(r[2], list): flat = [("*" + f, a, b) for f, a, b in r[2]]
            elif isinstance(r[1], list): flat = [("~" + f, r[2], r[3]) for f in r[1]]
            elif isinstance(r[2], str) and r[2]: flat = [("*" + r[1], r[2], r[3])]
        elif isinstance(r[-1], list): flat = [("Check.lean", a, b) for a, b in r[-1]]
        else:
            while len(r) >= 3 and isinstance(r[-3], str) and re.search(r"/|\.(lean|txt|py|toml|json|md)$", r[-3]) and " " not in r[-3]: flat.append(tuple(r[-3:])); r = r[:-3]
        n += 1
        if not flat: free += 1; print(f"  {folder}: nothing to compare: {title[:80]!r}")
        for f, a, b in flat:
            if a is None or callable(a) or callable(b): continue
            how, f = (f[0], f[1:]) if f[0] in "*~" else ("1", f)
            base = next((x for x in (L / folder / f, root / f) if x.is_file()), None); t = base.read_text(encoding="utf-8") if base else ""
            if folder == "E3" and f.startswith("examples/"): t = json.dumps(json.loads(t), ensure_ascii=False)      # so does E3's faults.py read it
            c = len(re.findall(a, t)) if how == "~" else t.count(a)
            if how == "~" and any(re.findall(x[1], (L / folder / x[0][1:]).read_text(encoding="utf-8")) for x in flat): continue      # a pattern for several files: one is enough
            if not c or how == "1" and c != 1: idle += 1; print(f"  {folder}: IDLE, {c} times in {f}: {title}")
    print(f"{folder}/{file}: {n} faults, {idle} idle, {free} not read"); bad += idle; total += n
print(f"{total} faults, {bad} idle"); sys.exit(bool(bad))
