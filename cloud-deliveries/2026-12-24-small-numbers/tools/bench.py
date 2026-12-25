"""Times of the long starts: today's note, the note with the five patches, and the trial's programs. Bound to one processor; the least and the median.
env S. argv: make | time OUT.json ROUNDS [names]"""
import json, os, pathlib, re, statistics, subprocess, sys; S = pathlib.Path(os.environ["S"]); sys.path[:0] = [str(S/"w"), str(S/"d/2026-12-24-bare-time/tools")]
import run as R
MODES = {"big each -O0": "num=big pay=each inline=0 opt=-O0", "big each calls": "num=big pay=each inline=0", "big each": "num=big pay=each", "big pass": "num=big pay=pass", "tag each -O0": "num=tag pay=each inline=0 opt=-O0", "tag each calls": "num=tag pay=each inline=0", "tag each": "num=tag pay=each", "tag block": "num=tag pay=block", "tag pass": "num=tag pay=pass",
         "raw each calls": "num=raw pay=each inline=0", "raw each": "num=raw pay=each", "raw block": "num=raw pay=block", "raw pass calls": "num=raw pay=pass inline=0", "raw pass": "num=raw pay=pass", "tag pass lend0": "num=tag pay=pass lend=0", "big each lend0": "num=big pay=each lend=0", "raw pass clang": "num=raw pay=pass cc=clang", "tag pass clang": "num=tag pay=pass cc=clang"}
rows = [r for r in R.rows("long.tsv") if r[0] in os.environ.get("NAMES","08-a 10-a 13-a 16-a 19-a 20-a 20-42").split()]; at = lambda n, m: S/"trial"/n/m.replace(" ", "_")
if sys.argv[1] == "make":
    from concurrent.futures import ThreadPoolExecutor
    def one(j): n, p, m = j; return j, subprocess.run([sys.executable, str(S/"w/small.py"), p, str(at(n, m)), *MODES[m].split()], capture_output=True, text=True)
    jobs = [(n, p, m) for n, p in rows for m in MODES if not (at(n, m)/"p").exists()]
    with ThreadPoolExecutor(3) as x:
        for j, q in x.map(one, jobs):
            if q.returncode: print(j, q.stderr[-300:])
    sys.exit()
os.sched_setaffinity(0, {2}); N = int(sys.argv[3]); only = sys.argv[4:]; out = {}
for n, p in rows:
    if only and n not in only: continue
    d = json.loads(pathlib.Path(p).read_bytes()); g = d["grant"]; o = out[n] = {}; ends = set()
    d0 = dict(d, grant={"W": 0, "C": g["C"]}); empty = R.a1_emit.prepare(json.dumps(d0, ensure_ascii=False, separators=(",", ":")).encode(), "ordinary")[1]
    for b in ("note", "quick"):
        t0 = min(R.run([str(S/"exe"/b/n/"program")], empty)[1] for _ in range(3)); r = [R.run([str(S/"exe"/b/n/"program")], R.offer(p)) for _ in range(N)]
        o[b] = [round((x[1] - t0) * 1e3, 2) for x in r]; ends.add(re.search(rb"paid ([\d ]+)", r[0][3])[1])
    for m in MODES:
        f = at(n, m); q = subprocess.run([str(f/"p"), str(f/"input"), str(g["W"]), str(g["C"]), str(max(3, 2 * N))], capture_output=True)
        o[m] = [float(x) for x in re.findall(rb"ms ([\d.]+)", q.stderr)]; ends.add(re.search(rb"paid ([\d ]+)", q.stdout)[1]); o.setdefault("blocks", {})[m] = int(re.search(rb"blocks (\d+)", q.stderr)[1])
    assert len(ends) == 1, (n, ends)
    json.dump(out, open(sys.argv[2], "w")); base = min(o["note"]); print(n, " | ".join("%s %.1f (%.0f)" % (k, min(v), base / min(v)) for k, v in o.items() if k != "blocks"), flush=True)
