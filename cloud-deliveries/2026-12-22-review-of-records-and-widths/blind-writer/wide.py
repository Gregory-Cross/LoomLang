"""The blind writer on many starts against the evaluator, both observers. usage: wide.py EVALUATOR FILE...   (JSON start, list of starts, byte-cases, or JSON lines)"""
import io, json, pathlib, subprocess, sys, contextlib, threading
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from writer import record
exe = sys.argv[1]
def starts(f):
    t = pathlib.Path(f).read_text(encoding="utf-8")
    try: x = json.loads(t)
    except ValueError: x = [json.loads(l) for l in t.splitlines()]
    def dig(x):
        if isinstance(x, dict) and "program" in x and "context" in x: yield x
        elif isinstance(x, dict):
            for v in x.values(): yield from dig(v)
        elif isinstance(x, list):
            for v in x: yield from dig(v)
    return [d for d in dig(x) if isinstance(d["context"], dict) and str(d["context"].get("descriptors", {}).get("profile", "")) in ("a3a-pair", "a3b-pair")]
def one(job):
    f, d, o = job; text = json.dumps(d, ensure_ascii=False, separators=(",", ":")); raw = text.encode()
    try: r = subprocess.run([exe, "%s/%s" % (d["batch"], d["start"]), o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=20)
    except Exception: return f, d["start"], o, "evaluator over 20 s or refused argument", ""
    if len(r.stdout) > 4000000: return f, d["start"], o, "over 4 MB, not compared", ""
    with contextlib.redirect_stderr(io.StringIO()) as e:
        try: code, out = record(text, o)
        except BaseException as x: code, out = 99, "writer failed: %r" % x
    if out.encode() == r.stdout and code == r.returncode: return f, d["start"], o, "same, records" if out else "same, no record", ""
    if r.returncode and not r.stdout: return f, d["start"], o, "document error that the writer doesn't check", r.stderr.decode()[:150]
    A, B = out.splitlines(), r.stdout.decode().splitlines(); i = next((i for i, (a, b) in enumerate(zip(A, B)) if a != b), min(len(A), len(B)))
    def first(a, b, p=""):
        if type(a) is dict and type(b) is dict:
            for k in sorted(set(a) | set(b)):
                if a.get(k, "(absent)") != b.get(k, "(absent)"): return first(a.get(k, "(absent)"), b.get(k, "(absent)"), p + "." + k)
        if type(a) is list and type(b) is list and len(a) == len(b):
            for j, (x, y) in enumerate(zip(a, b)):
                if x != y: return first(x, y, p + "[]")
        return p + " blind %s evaluator %s" % (json.dumps(a, ensure_ascii=False)[:150], json.dumps(b, ensure_ascii=False)[:150])
    try: w = first(json.loads(A[i]), json.loads(B[i]))
    except Exception: w = "exit %s/%s lines %d/%d %s %s" % (code, r.returncode, len(A), len(B), out[:120] if code else "", e.getvalue()[:120])
    return f, d["start"], o, "DIFFER", "line %d %s" % (i, w)
if __name__ == "__main__":
    sys.setrecursionlimit(200000); jobs = {}
    for f in sys.argv[2:]:
        for d in starts(f):
            for o in ("ordinary", "linked-exact"): jobs[json.dumps(d, sort_keys=False), o] = (pathlib.Path(f).name, d, o)
    n = Counter(); shown = Counter()
    with Pool(3) as p:
        for f, s, o, k, w in p.imap_unordered(one, list(jobs.values()), 8):
            n[k] += 1
            key = w.split(" blind")[0][w.find(" ", 5):] if k == "DIFFER" else w[:60]
            if k in ("DIFFER", "document error that the writer doesn't check"):
                shown[k, key] += 1
                if shown[k, key] <= 2: print(k, f, s[:60], o, w[:420])
    print(dict(n)); print(*shown.most_common(30), sep="\n")
