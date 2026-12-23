"""compileds.py S WORK OUT WORKERS PLANTED : plants each compiled fault in a copy of the tree and runs the set's own runner on all documents (compiled1.py)."""
import json, os, shutil, subprocess, sys, time, threading, concurrent.futures as cf
from pathlib import Path
from ask import kind
S, W, OUT, N = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]); HERE = Path(__file__).parent
def run(texts, name):
    d = W/name; shutil.rmtree(d, ignore_errors=True); (d/"f").mkdir(parents=True); shutil.copytree(W.parent/"t0", d/"t")
    for f, x in texts.items(): (d/"t/compiler/m2"/f).write_bytes(x.encode())
    p = subprocess.run([sys.executable, "-B", str(HERE/"compiled1.py"), str(W.parent/"set/E3/tests"), str(d/"t"), str(d/"f"), str(d/"out.json")], capture_output=True, text=True)
    r = json.load(open(d/"out.json")) if (d/"out.json").exists() else dict(broken=(p.stdout+p.stderr)[-400:])
    shutil.rmtree(d); return r
C = run({}, "control"); assert not C["failed"] and C["not_run"] == 26 and C["ends"], "the unchanged tree fails"
print("control: the unchanged tree fails nothing,", C["ran"], "ran,", C["not_run"], "not run", flush=True)
lock = threading.Lock()
def one(p):
    p = json.load(open(p)); t = time.time(); r = {k: p[k] for k in ("key", "side", "names", "given", "title")}; g = run(p["texts"], p["key"])
    if "broken" in g: r["not_built"] = g["broken"]
    else:
        seen = {}; notbuilt = 0; first = None
        for n, bad in g["failed"].items():
            a, b = C["answers"][n], g["answers"][n]
            if isinstance(a, str) or isinstance(b, str) or len(a) != 2 or len(b) != 2: m = "rr"
            else: m = "".join(kind(tuple(x), tuple(y)) or "-" for x, y in zip(a, b))
            seen[n] = m; first = first or [n, bad[0][1]]; notbuilt += "it doesn't compile" in bad[0][1]
        odd = [n for n in C["answers"] if n not in g["failed"] and C["answers"][n] != g["answers"].get(n)]
        r.update(seen=seen, timeouts=g["timeouts"], doesnt_compile=notbuilt, first=first, differs_but_not_failed=odd, counts=g["ends"])
    r["seconds"] = round(time.time()-t, 1)
    with lock: out.write(json.dumps(r, ensure_ascii=False)+"\n"); out.flush()
done = {json.loads(l)["key"] for l in open(OUT, encoding="utf-8")} if OUT.exists() else set()
todo = [f for f in sorted(Path(sys.argv[5]).glob("compiled-*.json")) if f.stem[9:] not in done]
out = open(OUT, "a", encoding="utf-8"); print(len(done), "done,", len(todo), "to do", flush=True)
with cf.ThreadPoolExecutor(N) as x: list(x.map(one, todo))
print("end")
