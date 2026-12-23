"""The repository's hint scan (c_forms.py) and the instructions of a Windows compiler, for each writer in editions 1, 2 and 3. python3 -B scan.py NEW_FOLDER
Compiler: x86_64-w64-mingw32-gcc of this machine, not the pinned one. c_forms wants pycparser 3.12 by its version text; here the installed one is allowed."""
import collections, re, subprocess, sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "shared")]; import build as B
sys.path[:0] = [str(B.M2 / "development")]; import c_forms as c, shutil, pycparser
GCC = "x86_64-w64-mingw32-gcc"; c.TOOLS = ((Path(shutil.which(GCC)), None),); c.pinned = lambda: True; print("pycparser", pycparser.__version__); pycparser.__version__ = "3.12"
out = Path(sys.argv[1]); shop = B.Shop(out, GCC, include=None); base = {}
for ed, f in dict(E1="E1/mixed/MIX3.json", E2="E2/mixed/PGLEN.json", E3="E3/mixed/G28.json").items():
    for a, t in B.arms().items():
        u = shop.units((B.M2 / "editions" / f).read_bytes(), t); o = shop.object(u, "m1_records.c", ("-S",)); s = o.read_text()
        ops = collections.Counter(re.findall(r"^\t([a-z][a-z0-9]*)\b", s, re.M)); calls = collections.Counter(re.findall(r"^\tcall\t(\S+)", s, re.M))
        if a == "base": base[ed] = set(ops), set(calls)
        frames = re.search(r"\nstring:.*?subq\t\$(\d+), %rsp", s, re.S)
        print(ed, "%-11s" % a, "scan:", c.scan(u) or "nothing", "| instructions not in base:", sorted(set(ops) - base[ed][0]) or "none", "| new callees:", sorted(set(calls) - base[ed][1]) or "none", "| calls of put %d, append %d, strlen %d" % (calls["put"], calls["append"], calls["strlen"]), "| frame of string", frames and frames[1], flush=True)
