"""A real compiled program of a4-pair whose N-th request for storage fails, for each N: does it write the beginning of the record?   LOOM_TREE LOOM_EVALUATOR LOOM_WORK, python3 norooms.py NAME.."""
import collections, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.environ["LOOM_CHECKS"]); import both
from pathlib import Path
SET = both.TREE / "compiler/m2/editions/E4/tests"; docs = {json.loads(l)["start"]: json.loads(l) for l in (SET / "starts.jsonl").read_bytes().split(b"\n")[:-1]}
sys.path.insert(0, str(SET)); import run as R
SO = str(Path(__file__).resolve().parent / "failing.so"); total = collections.Counter(); shown = {}
for name in sys.argv[1:]:
    d = docs[name]
    try: both.a1_emit.emit(both.a1_emit.written(d), 'production')
    except ValueError as e: print('no image:', name, e); continue
    want = both.evaluated(d, "ordinary")[1]; image = both.image(d, "production"); offer = both.a1_emit.prepare(both.a1_emit.written(d), "ordinary")[1]
    def one(n):
        rr, rw = os.pipe(); lr, lw = os.pipe()
        p = subprocess.run([str(image)], input=offer, capture_output=True, pass_fds=(rw, lw), timeout=20, env={"PATH": "/usr/bin", "LOOM_M1_READY": str(rw), "LOOM_M2_LIVE": str(lw), "LOOM_M2_CHALLENGE": "0" * 32, "LD_PRELOAD": SO, "FAIL_AT": str(n)})
        for f in (rr, rw, lr, lw): os.close(f)
        return n, p.returncode, p.stdout, p.stderr.decode().strip().replace("\n", " / ").replace("\r", "")
    with ThreadPoolExecutor(3) as ex: runs = list(ex.map(one, range(int(os.environ.get("MOST", "400")))))
    for n, code, out, err in runs:
        v = R.judge((0, len(want), R.hashlib.sha256(want).hexdigest()), code, out, err.encode())[0]
        if (v == 'incomplete' and out or v == 'different') and not want.startswith(out): v = 'incomplete, own stop' if hasattr(R, 'own_stop') and R.own_stop(want, out, d['context']['schedule']) else 'different'
        kind = ("the whole record" if out == want else "a beginning" if want.startswith(out) else "NOT a beginning"); k = (code, err, kind, 'runner: ' + v); total[k] += 1
        if kind[0] == "N" and k not in shown: shown[k] = (name, n, out[len(os.path.commonprefix([out, want])) - 60:][:200])
for k, v in sorted(total.items(), key=str): print(v, k)
for k, v in shown.items(): print(k, v)
