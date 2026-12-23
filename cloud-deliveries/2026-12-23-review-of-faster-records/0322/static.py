"""python3 -B static.py SCRATCH : how much stack the whole image can need below root by its machine code: the longest chain of direct calls from root, helpers and the linked C
library parts included. Linux image: the C library is outside, so its functions count 0. mingw image: its printf is inside, the system's DLLs are outside."""
import json, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE.parent / "shared"), str(HERE)]
import build, frames
sys.setrecursionlimit(10000); S = Path(sys.argv[1]); shutil.rmtree(S / "st", ignore_errors=True)
for conf in ("gcc-14 plain", "mingw gcc-13", "gcc-13 -O2 plain", "mingw -O2"):
    gcc, flags = frames.CONFIGS[conf]; win = gcc == frames.WIN; units = {p.name: p.read_bytes() for p in (S / "r/new/flat-10/u").iterdir()}
    shop = build.Shop(S / "st" / re.sub(r"\W+", "_", conf), gcc, flags, None if win else HERE.parent / "shared/include"); exe = shop.link(units, "image.exe")
    od = "x86_64-w64-mingw32-objdump" if win else "objdump"; txt = subprocess.run([od, "-d", "--no-show-raw-insn", str(exe)], capture_output=True, text=True).stdout
    name = {int(a, 16): n for a, n in re.findall(r"^([0-9a-f]+) <(.+)>:", txt, re.M)}; names = [n for n in name.values() if list(name.values()).count(n) == 1]
    own = frames.own(od, exe, names); addr = {n: a for a, n in name.items()}; memo, loop, ind = {}, set(), set()
    def need(n, path=()):
        if n in path: loop.add(n); return 0, ()
        if n in memo or n not in own: return memo.get(n, (0, (n + "?",)))
        dc, deep, notes, _, to = own[n]; best = (deep, (n,))
        for t, d in to.items():
            if type(t) is str: ind.add((n, t)); continue
            if t not in name: continue
            v, p = need(name[t], path + (n,))
            if v + d > best[0]: best = (v + d, (n,) + p)
        memo[n] = best; return best
    v, p = need("root"); print(conf, "| root and all below:", v, "bytes | root itself", own["root"][1], "| chain", " > ".join(p), "| in cycles:", sorted(loop), "| indirect calls:", len(ind), sorted(ind)[:6], "| notes", sorted({(n, x) for n in memo for x in own[n][2]})[:5])
    print("   largest frames:", sorted(((own[n][1], n) for n in memo), reverse=True)[:5])
