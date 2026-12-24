#!/usr/bin/env python3
"""The numbers that A's page prints, typed off the page by me, against new runs: python3 -B again.py A_FOLDER TREE/reference/ocaml/linux-quickstart.py BUILD LOOMTEXT.py"""
import json, os, pathlib, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
A, quick, build, tool = [pathlib.Path(x).resolve() for x in sys.argv[1:]]
W = {"01-read": ("3", "2/0", "6", "2/0"), "02-arithmetic": ("6", "32/3", "12", "41/4"), "03-compare": ("order.0(⟨⟩)", "28/2", "order.2(⟨⟩)", "39/2"), "04-branch": ("4", "29/2", "6", "40/2"),
     "05-call": ("6", "34/3", "12", "43/4"), "06-get": ("5", "6/0", "5", "6/0"), "07-length": ("2", "5/2", "4", "6/3"), "08-let": ("12", "72/7", "24", "86/9"),
     "09-case": ("option.1(3)", "6/2", "option.1(6)", "7/2"), "10-loop": ("10", "395/30", "36", "868/77")}
want = {f"text/{k}-{s}.loom": v for k, (a, p, b, q) in W.items() for s, v in (("small", (a, p)), ("double", (b, q)))}
for n, last, pend in ((4, "395/30", "375/26"), (8, "868/77", "801/66"), (32, "4342/475", "4073/420"), (64, "9807/1132", "9179/1017")):
    for e in ("e3", "e4"): want[f"text/tail-{e}-tail-{n}.loom"] = (str(n * (n + 1) // 2), last); want[f"text/tail-{e}-pending-{n}.loom"] = (str(n * (n + 1) // 2), pend)
want["reader/first-hit.loom"], want["reader/first-none.loom"] = ("option.1(8)", "274/26"), ("option.0(⟨⟩)", "223/19")
size = {"tail-e3-tail-64": 1958229, "tail-e3-pending-64": 9531922, "tail-e4-tail-64": 1889869, "tail-e4-pending-64": 9470531}
for line in (A / "MISTAKES.md").read_text(encoding="utf-8").splitlines():
    if m := re.match(r"- (\S+): (.*) \(W/C (\d+/\d+)\)", line): want[f"mistakes/{m[1]}.json"] = (m[2], m[3])
def one(item):
    name, (says, paid) = item
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); b = t / "b"; b.mkdir(); os.symlink(build / "evaluator", b / "evaluator"); f = A / name
        if f.suffix == ".loom": (t / "s.json").write_bytes(subprocess.run([sys.executable, "-B", tool, "doc", f], capture_output=True, check=True).stdout); f = t / "s.json"
        r = subprocess.run([sys.executable, "-B", quick, b, "run", f], capture_output=True, text=True, encoding="utf-8"); out = r.stdout + r.stderr
        got = re.search(r"Paid in all: (\d+) work and (\d+)", out); got = f"{got[1]}/{got[2]}" if got else "0/0"
        ok = got == paid and (f"Result: {says}\n" in out if name[0] != "m" else says.split(" at ")[0] in out)
        k = pathlib.Path(name).stem; note = ""
        if k in size: n = (b / "record.jsonl").stat().st_size; note = f"; record {n} bytes, printed {size[k]}"; ok &= n == size[k]
        return ok, f"{'same ' if ok else 'OTHER'} {name}: {says} {paid}{note}" + ("" if ok else f" | here {got}: {out.strip()[:300]}")
with ThreadPoolExecutor(4) as pool: got = list(pool.map(one, want.items()))
print("\n".join(x for _, x in got)); print(sum(o for o, _ in got), "of", len(got), "as printed")
