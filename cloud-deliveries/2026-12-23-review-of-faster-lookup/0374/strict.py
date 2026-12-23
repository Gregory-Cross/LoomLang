"""python3 -B strict.py NOTATION.PY REF ROOT : whole start documents under ROOT. Where the strict reading refuses or the program changed, what does the evaluator say of the original, and of the changed one?"""
import collections, importlib.util, json, pathlib, subprocess, sys
here = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(here.parent / "shared")]
import ref
spec = importlib.util.spec_from_file_location("notation", sys.argv[1]); N = importlib.util.module_from_spec(spec); spec.loader.exec_module(N)
c = collections.Counter(); ex = {}; seen = set()
def say(d):
    key = d["fixture_key"] if "fixture_key" in d else d["batch"] + "/" + d["start"]
    if d.get("reading"): key += "/" + d["reading"]
    b = ref.raw(d); r = subprocess.run([sys.argv[2], key, "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    x, o, e = r.returncode, r.stdout, r.stderr.decode("utf-8", "replace"); q = json.loads(o.splitlines()[-1]) if o else {}; p = q.get("projection", {})
    if x: return "exit %d %s" % (x, e.split(" at ")[0][:70]), o
    return ("pre-entry" if q["kind"] == "pre-entry" else next((k for k in ("stop", "failure", "result") if k in p), "none")), o
def visit(x, name):
    if isinstance(x, dict) and {"batch", "start", "context", "program"} <= set(x) and isinstance(x["context"], dict):
        k = json.dumps(x)
        if k in seen: return
        seen.add(k); prof = x["context"].get("descriptors", {}).get("profile"); g = x["program"]
        try:
            g2 = N.parse(N.inverse(x), external_pool=True)[0]
            if N.canonical(g2) == N.canonical(g): c["same"] += 1; return
            a, o = say(x); b, o2 = say(dict(x, program=g2)); key = "%s CHANGED; original: %s; changed: %s; records %s" % (prof, a, b, "same" if o == o2 else "differ")
        except Exception as e: key = "%s strict refuses (%s); evaluator: %s" % (prof, str(e).split("expected")[-1][:46], say(x)[0])
        c[key] += 1; ex.setdefault(key, "%s %s/%s" % (name, x["batch"], x["start"])); return
    for y in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()): visit(y, name)
for f in sorted(pathlib.Path(sys.argv[3]).rglob("*.json")):
    if f.stat().st_size < 8_000_000:
        try: visit(json.loads(f.read_bytes()), f.name)
        except (ValueError, RecursionError): c["file not read"] += 1
for k in sorted(c): print("%5d  %s   %s" % (c[k], k, ex.get(k, "")))
