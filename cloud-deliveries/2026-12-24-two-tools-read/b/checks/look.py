"""look.py: what the checker says of a text and what the compiled text prints. No evaluator (NOT RUN: OCaml isn't here).
FINE: a yes and exactly these bytes. HOLE: a yes and other bytes, a fault, or it doesn't compile. NO: refused. Environment as lab.py of 2026-12-23-text-checker."""
import importlib.util, json, os, sys
from pathlib import Path
sys.path.insert(0, os.environ["LOOM_TOOLS"])
import lab, a1_emit
def load(p):
    s = importlib.util.spec_from_file_location("checker", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def image(data, c):
    if not c.lstrip().startswith(b"#define"): return lab.build(data, c)
    old = lab.units; lab.units = lambda d, mode="production": (b"", old(d, mode)[1])
    try: return lab.build(data, c)
    finally: lab.units = old
def look(ck, data, c, observers=lab.OBSERVERS, always=False):
    out = {}; im = None
    for o in observers:
        ok, rec = ck.examine(c, json.loads(data), o)
        if not ok and not always: out[o] = ("NO", rec.decode()); continue
        if im is None:
            im, words = image(data, c)
            if im is None: out[o] = ("HOLE" if ok else "NO", "doesn't compile: " + words[:200]); im = None; continue
        g = lab.run(im, a1_emit.prepare(data, o)[1], timeout=120)
        same = g[0] == 0 and g[1] == rec
        out[o] = (("FINE" if same else "HOLE") if ok else "NO", "" if same else "checker: %s; image: exit %s, %d bytes, %r" % ("yes %d bytes" % len(rec) if ok else rec.decode(), g[0], len(g[1]), g[2][-160:]))
    return out
