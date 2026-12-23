"""python3 -B runtime.py SCRATCH REF : after emit_runs.py. Builds each program with some compilers, plain and with stack marks, compares the whole stdout with the
reference evaluator, and compares the depth reached with B. Rows in SCRATCH/runs.jsonl."""
import json, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE.parent / "shared"), str(HERE)]
import build, frames, ref
S, REF = Path(sys.argv[1]), sys.argv[2]; T = time.time()
CONF = ["gcc-14 plain", "clang-18", "gcc-13 as shipped", "gcc-13 -O2 plain"]
def longest(frame, graph):
    best = {f: 0 for f in graph}
    for _ in range(64): best = {f: frame[f] + max((best[g] for g in graph[f]), default=0) for f in graph}
    return best["root"]
answers = {}
def job(x):
    d, conf, shop = x; gcc, flags = frames.CONFIGS[conf]; V = d.parent.name; name = "%s-%s-%s" % (V, d.name, re.sub(r"\W+", "_", conf))
    units = {p.name: p.read_bytes() for p in (d / "u").iterdir()}; graph = json.loads((d / "graph.json").read_text())
    if d.name.endswith(("1000", "-150")) and conf not in CONF[:2]: return []
    w = S / "w" / name; w.mkdir(parents=True); [(w / n).write_bytes(b) for n, b in units.items()]
    su, own, bad = frames.compile(w, conf, HERE.parent / "shared/include"); assert not bad, bad
    top = {}; code = {}
    for n in su: k = n.split(".")[0]; top[k] = max(top.get(k, 0), su[n]); code[k] = max(code.get(k, 0), own[n][1])
    B, codeB = longest(top, graph), longest(code, graph); admitted = max(top.values()) < 4000
    plain = shop.link(units, name + ".plain"); objs = [str(shop.object(units, n)) for n in sorted(units) if n.endswith(".c")]
    po = str(shop.object(units, "program.c")); syms = [l.split()[-1] for l in subprocess.run(["nm", "-u", po], capture_output=True, text=True).stdout.splitlines()]
    syms = [s for s in syms if s.startswith("a1_") or s == "memset"]
    with open(w / "stubs.s", "w") as f:
        f.write(".text\n" + "".join(".globl __wrap_%s\n__wrap_%s: cmpq %%rsp,rev_low(%%rip)\n jbe 1f\n movq %%rsp,rev_low(%%rip)\n1: jmp __real_%s@PLT\n" % (s, s, s) for s in syms if s != "memset"))
        f.write(".globl rev_enter\nrev_enter: movq %rsp,rev_root(%rip)\n movq $-1,rev_low(%rip)\n jmp __real_a1_root@PLT\n.section .note.GNU-stack,\"\",@progbits\n")
    marked = S / "w" / (name + ".marked"); wraps = ["-Wl,--wrap=" + s for s in ["main", "a1_root"] + [s for s in syms if s != "memset"]]
    # only the calls that program.o makes are to be counted: the other objects are joined first, so that their own calls of a1_* are bound already
    p = subprocess.run([gcc, "-O1", "-c", str(HERE / "water.c"), "-fno-stack-protector", "-o", str(w / "water.o")], capture_output=True, text=True); assert not p.returncode, p.stderr
    p = subprocess.run([gcc, *objs, str(w / "stubs.s"), str(w / "water.o"), *wraps, "-o", str(marked)], capture_output=True, text=True); assert not p.returncode, p.stderr[-800:]
    where = [int(l.split()[0], 16) for l in subprocess.run(["nm", str(marked)], capture_output=True, text=True).stdout.splitlines() if re.search(r" t root(\.\w+)*$", l)]
    a1root = max(frames.own("objdump", marked, ["a1_root"])["a1_root"][4].get(w, 0) for w in where)  # its settled depth at the call of root; 0 if it is a jump
    out = []
    for n, ob in json.loads((d / "rows.json").read_text()):
        raw = (d / (n + ".json")).read_bytes(); wire = (d / (n + "." + ob)).read_bytes()
        if (raw, ob) not in answers: answers[raw, ob] = ref.run(REF, raw, ob)
        r = answers[raw, ob]; a = build.child(plain, wire); b = build.child(marked, wire); rr, low, rl, mr, ml = map(int, Path(str(marked) + ".water").read_text().split())
        reached = rr != 0; topmost = rr - (a1root - 8) if a1root else rr + 8  # the address just above root's return address
        out.append(dict(v=V, design=d.name, config=conf, take=n, observer=ob, equal=r[1] == a[1] and r[0] == a[0], marked_equal=a[:3] == b[:3], bytes=len(a[1]), sha=__import__("hashlib").sha256(a[1]).hexdigest()[:16], exit=a[0], ending=build.ending(a[1]), B=B, codeB=codeB, admitted=admitted,
            generated=topmost - (low + 8) if reached else None, below_root=topmost - rl if reached else None, whole=mr - ml))
    return out
if __name__ == "__main__":
    shutil.rmtree(S / "w", ignore_errors=True); shutil.rmtree(S / "shop", ignore_errors=True)
    shops = {c: build.Shop(S / "shop" / re.sub(r"\W+", "_", c), frames.CONFIGS[c][0], frames.CONFIGS[c][1]) for c in CONF}
    jobs = [(d, c, shops[c]) for v in ("new", "old") for d in sorted((S / "r" / v).iterdir()) for c in CONF]
    with ThreadPoolExecutor(2) as pool, open(S / "runs.jsonl", "w") as f:
        for rows in pool.map(job, jobs): [f.write(json.dumps(r) + "\n") for r in rows]; f.flush()
    print(round(time.time() - T), "s")
