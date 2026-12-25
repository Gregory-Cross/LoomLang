"""Form of every row of FAULTS in the five proof folders, unpacked as each folder's own loop does; no lake. forms.py ROOT [--plant]"""
import sys, re, json, importlib.util
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(sys.argv[1]).resolve(); L = ROOT / "reference/lean"; bad = []; n = {}
def mod(path):
    for k in ("check", "build", "each_other", "fingerprints", "quotes", "pins", "texts", "a1_emit"): sys.modules.pop(k, None)
    keep = sys.path[:]; sys.path.insert(0, str(path.parent))
    s = importlib.util.spec_from_file_location("m_" + path.parent.parent.name.replace("-", "_") + path.stem, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path[:] = keep; return m
def note(where, title, why): bad.append(f"{where}: {title}: {why}")
def rows(where, m):
    r = list(m.FAULTS)
    if "--plant" in sys.argv: r += PLANT[where]
    n[where] = len(r); titles = [x[0] if where in ("E3-shelf", "E4-shelf", "E4-text", "tool") else x[1] for x in r]
    for t in set(titles):
        if titles.count(t) > 1: note(where, t, "the title stands twice")
    return r
def edited(where, title, edits, base):
    if len(edits) % 3 or not edits: note(where, title, f"{len(edits)} entries after the head, not a multiple of 3")
    for f, old, new in zip(edits[::3], edits[1::3], edits[2::3]):
        p = base(f)
        if old is None:
            if not (isinstance(new, str) or callable(new)): note(where, title, "new text is no text")
            if callable(new): new(p.read_text(encoding="utf-8") if p.is_file() else "")
        elif not p.is_file(): note(where, title, f"no file {f}")
        else:
            t = READ(f, p); c = t.count(old)
            if c != 1: note(where, title, f"old text {c} times in {f}")
            if old == new: note(where, title, "changes nothing")
READ = lambda f, p: p.read_text(encoding="utf-8")
short = "too short a row"
PLANT = {"E3": [("quotes", short, L / "E3", "README.md", "x")], "E4": [("build", short, "LoomE4.lean", "x")], "E4-text": [(short, "last", "x", "Text.lean", "import")],
         "E3-shelf": [(short, "README.md", "a")], "E4-shelf": [(short, "Shelf4.lean", [("Shelf4.lean", "import", "x")])], "tool": [(short, "x")]}
# E3-shelf, E4-shelf
for d in ("E3-shelf", "E4-shelf"):
    m = mod(L / d / "checks/check.py"); base = L / d
    for r in rows(d, m):
        try: title, file, old, new, *more = r
        except ValueError as e: note(d, r[0], e); continue
        try:
            if not all(isinstance(x, str) for x in more) or len(more) > 1: note(d, title, "a fifth entry that is no text, or a sixth")
            if d == "E4-shelf" and isinstance(old, list):
                texts = {}
                for name, a, b in old:
                    t = texts.setdefault(name, (base / name).read_text(encoding="utf-8"))
                    if a not in t: note(d, title, f"{a!r} isn't in {name}")
                    texts[name] = t.replace(a, b)
                if not (base / file).is_file(): note(d, title, f"no file {file}")
                if new is not None and not isinstance(new, str): note(d, title, "end is no text")
                if more: note(d, title, "a fifth entry that is dropped")
            elif isinstance(file, list):
                hits = 0
                for name in file: _, k = re.subn(old, new, (base / name).read_text(encoding="utf-8")); hits += k
                if not hits: note(d, title, "pattern not found")
            elif file in m.SHELF or file in getattr(m, "DATA", {}):
                doc = json.loads((ROOT / file).read_text(encoding="utf-8")); D, s = {**getattr(m, "DATA", {}), **m.SHELF}[file]
                x = doc["program"]["definitions"][D]; x = x["sites"][s][2] if s else x["rules"]
                if x == x[::-1]: note(d, title, "exchange changes nothing")
            else:
                t = (base / file).read_text(encoding="utf-8")
                if not (old is None or t.count(old) == 1 or more): note(d, title, f"old text {t.count(old)} times")
                if old is not None and old not in t: note(d, title, "old text isn't there")
                if not isinstance(new, str): note(d, title, "new text is no text")
        except Exception as e: note(d, title, f"{type(e).__name__}: {e}")
# E3
m = mod(L / "E3/checks/faults.py"); known = {p.stem for p in (L / "E3/checks").glob("*.py")}
keep = READ
for r in rows("E3", m):
    try: check, title, where, *edits = r
    except ValueError as e: note("E3", r, e); continue
    if check not in known: note("E3", title, f"no check {check}")
    READ = lambda f, p: m.read(p.parents[len(Path(f).parts) - 1], f)
    edited("E3", title, edits, lambda f: Path(where) / f)
READ = keep
# E4
m = mod(L / "E4/checks/faults.py"); known = {p.stem for p in (L / "E4/checks").glob("*.*")} | {"told", "Real.lean"}
for r in rows("E4", m):
    check, title, *edits = r
    if check not in known: note("E4", title, f"no check {check}")
    edited("E4", title, edits, lambda f: (L / "E4" / f).resolve())
# E4-text
m = mod(L / "E4-text/checks/faults.py"); b = L / "E4-text"
src = "\n".join(p.read_text(encoding="utf-8") for p in [*b.glob("checks/*.py"), b / "checks/Audit.lean", *(L / "E3/checks").glob("*.py"), L / "E3/checks/Judge.lean"] if p.name not in ("faults.py", "tool.py"))
for r in rows("E4-text", m):
    try: name, due, word, *edits = r
    except ValueError as e: note("E4-text", r[0], e); continue
    for f in [] if due == "last" else due.split("|"):
        if not (b / f).is_file(): note("E4-text", name, f"no file {f}")
    re.compile(word)
    if word and word != "decide":
        for piece in re.split(r"\\S\*|\[\^\\n\]\*|LoomText4[\\.\w]*|the axiom sorryAx|\\n|, |the axiom ", word):   # the fixed words of the message
            if (piece := piece.replace("\\", "").strip()) and piece not in src and piece.rsplit(' ', 1)[0] not in src: note("E4-text", name, f"no message says {piece!r}")
        for t in re.findall(r"LoomText4((?:\\\.\w+)+)", word):
            t = t.split("\\.")[-1]; every = "".join(p.read_text(encoding="utf-8") for p in b.rglob("*.lean") if ".lake" not in p.parts) + "".join(e for e in edits if isinstance(e, str))
            if not re.search(r"\b" + t + r"\b", every): note("E4-text", name, f"no theorem {t}")
    edited("E4-text", name, edits, lambda f: b / f)
# tool.py
m = mod(L / "E4-text/checks/tool.py"); t = (b / "Check.lean").read_text(encoding="utf-8")
for r in rows("tool", m):
    try: name, word, e = r
    except ValueError as x: note("tool", r[0], x); continue
    for old, new in e:
        if t.count(old) != 1: note("tool", name, f"old text {t.count(old)} times")
    if word.split(":")[0].split(",")[0] not in t + (L / "E4-text/checks/tool.py").read_text(encoding="utf-8").split("FAULTS =")[0]: note("tool", name, f"no message {word!r}")
print(*bad, sep="\n"); print(n, sum(n.values()), "rows,", len(bad), "faults of form"); sys.exit(bool(bad))
