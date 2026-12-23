"""evaluators.py S WORK OUT WORKERS : builds each planted evaluator and asks all documents under both observers. Goes on where OUT ends."""
import json, os, shutil, subprocess, sys, time, threading, concurrent.futures as cf
from pathlib import Path
from ask import *
S, W, OUT, N = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4])
T = S/"placed/E3/tests"; DOCS = documents(T/"documents", T/"expected.jsonl")
BASE = dict(decided=S/"ref-decided-src", today=S/"ref-today")
MOD = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
ROWS = [json.loads(l) for l in open(T/"expected.jsonl", encoding="utf-8")]
WANT = {}; slow = 0
for names, b in BASE.items():
    for (n, k, raw), r in zip(DOCS, ROWS):
        for o in OBS:
            t = time.time(); a = ask(b/"ref", k, raw, o); slow = max(slow, time.time()-t); WANT[names, n, o] = a; e = r[names][o]
            assert a[0] == e["exit"] and (a[1] == e["sha256"] if a[0] == 0 else a[2] == e["words"]), ("the unchanged evaluator differs from the set", names, n, o)
print("control: the unchanged evaluators give all stored answers; slowest answer %.2f s" % slow, flush=True)
def build(p, d):
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True); src = BASE[p["names"]]
    for f in src.iterdir():
        if f.suffix in (".cmi", ".cmx", ".o", ".mli", ".ml"): os.symlink(f, d/f.name)
    for f, x in p["texts"].items(): (d/f).unlink(); (d/f).write_bytes(x.encode())
    for m in MOD[min(MOD.index(f.split(".")[0]) for f in p["texts"]):]:
        mli = (d/(m+".mli")).exists()
        for s in ([".mli"] if mli else [])+[".ml"]:
            for e in [".cmi"] if s == ".mli" else [".cmx", ".o"]+([] if mli else [".cmi"]): (d/(m+e)).unlink(missing_ok=True)
            q = subprocess.run(["ocamlopt", "-linscan", "-open", "Compat", "-w", "-a", "-c", m+s], cwd=d, capture_output=True, text=True)
            if q.returncode: return q.stderr[-400:]
    q = subprocess.run(["ocamlopt", "-o", "ref", "compat.cmx", *[m+".cmx" for m in MOD]], cwd=d, capture_output=True, text=True)
    return q.stderr[-400:] if q.returncode else None
lock = threading.Lock()
def one(p):
    p = json.load(open(p))
    d = W/p["key"]; t = time.time(); r = {k: p[k] for k in ("key", "side", "names", "given", "title")}; bad = build(p, d)
    if bad: r["not_built"] = bad
    else:
        q = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("ask.py")), str(d/"ref"), str(T)], capture_output=True, text=True)
        got, late = json.loads(q.stdout); seen = {}
        for n, two in got.items():
            m = "".join(kind(WANT[p["names"], n, o], tuple(g)) or "-" for o, g in zip(OBS, two))
            if m != "--": seen[n] = m
        r.update(seen=seen, timeouts=late)
    shutil.rmtree(d, ignore_errors=True); r["seconds"] = round(time.time()-t, 1)
    with lock: out.write(json.dumps(r, ensure_ascii=False)+"\n"); out.flush()
done = {json.loads(l)["key"] for l in open(OUT, encoding="utf-8")} if OUT.exists() else set()
todo = [f for f in sorted(Path(sys.argv[5]).glob("evaluator-*.json")) if f.stem[10:] not in done]
out = open(OUT, "a", encoding="utf-8"); print(len(done), "done,", len(todo), "to do", flush=True)
with cf.ThreadPoolExecutor(N) as x: list(x.map(one, todo))
print("end")
