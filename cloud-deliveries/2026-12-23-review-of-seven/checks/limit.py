"""limit.py EVALUATOR : time and greatest memory of single runs near the build's limit, each cut off after 40 s. All at once, four at a time."""
import json, os, subprocess, sys, time, tempfile
from concurrent.futures import ThreadPoolExecutor
ev = sys.argv[1]
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
def run(a):
    name, op, x, y, grant, sch = a
    nat = lambda v: ["natural", max(1, v.bit_length()), bin(v)[2:][::-1]]
    pool = {"x": nat(x), "y": nat(y)}
    d = dict(admissions={"h": "x"}, batch="L", builtin_pool=[], context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule=sch, scope="serial-root"),
      declarations=[], grant=dict(W=grant[0], C=grant[1]), offered=["h"], pool=pool, program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(a=["local", "d.p"], b=["literal", "y"], r=["prim", op, ["a", "b"]])))), selection=["d", "r", 1], start="s")
    b = json.dumps(d).encode(); f = tempfile.TemporaryFile(); f.write(b); f.seek(0); o = tempfile.TemporaryFile(); e = tempfile.TemporaryFile()
    t = time.time(); p = subprocess.Popen([ev, "L/s", "ordinary", "program-stdin", str(len(b))], stdin=f, stdout=o, stderr=e, preexec_fn=lambda: __import__("resource").setrlimit(__import__("resource").RLIMIT_CPU, (40, 40)))
    _, st, ru = os.wait4(p.pid, 0); p.returncode = 0; e.seek(0); o.seek(0); rec = o.read()
    how = "cut off after 40 s" if os.WIFSIGNALED(st) else "exit %d" % os.WEXITSTATUS(st); L = rec.splitlines(); end = ""
    if L and b'"public-projection"' in L[-1]: end = str(json.loads(L[-1])["projection"].get("stop", "result"))
    return "%-34s %7.1f s %6d MB  document %8d B  record %8d B  lines %d  %s %s %s" % (name, ru.ru_utime + ru.ru_stime, ru.ru_maxrss // 1024, len(b), len(rec), len(L), how, end, e.read()[:120].decode())
G = (10**9, 10**9); no = "no-external-interruption"; H = dict(selection=["d", "r", 1], after="hold", cause="k"); T = lambda n: 2**n - 1
jobs = [("shl 1 by 50000", "shl", 1, 50000, G, no), ("shl 1 by 100000", "shl", 1, 100000, G, no), ("shl 1 by 200000", "shl", 1, 200000, G, no), ("shl 1 by 400000", "shl", 1, 400000, G, no),
  ("shl 1 by 7999999 (8000000 digits)", "shl", 1, 7999999, G, no), ("shl 1 by 8000000 (one more)", "shl", 1, 8000000, G, no), ("the same, stop at hold", "shl", 1, 8000000, G, H), ("the same, C one short", "shl", 1, 8000000, (10**9, 8000000), no), ("the same, W too small", "shl", 1, 8000000, (10**6, 10**9), no),
  ("mul 5000 by 5000 digits", "mul", T(5000), T(4999), G, no), ("mul 10000 by 10000 digits", "mul", T(10000), T(9999), G, no), ("mul 20000 by 20000 digits", "mul", T(20000), T(19999), (10**12, 10**9), no),
  ("divmod 10000 by 5000 digits", "divmod", T(10000), T(5000) - 2, (10**12, 10**9), no), ("divmod 20000 by 10000 digits", "divmod", T(20000), T(10000) - 2, (10**12, 10**9), no),
  ("shl, y of 20000 digits, W to pay", "shl", 1, T(20000), (10**6100, 10**6100), no), ("shl, y of 60000 digits, W to pay", "shl", 1, T(60000), (10**18200, 10**18200), no), ("shl, y of 60000 digits, small W", "shl", 1, T(60000), G, no),
  ("add 200000 digits (old row)", "add", T(200000), 1, G, no), ("mul 100000 digits by 1", "mul", T(100000), 1, G, no), ("mul 200000 digits by 1", "mul", T(200000), 1, G, no)]
jobs = [j for j in jobs if not sys.argv[2:] or j[1] in sys.argv[2:]]
with ThreadPoolExecutor(4) as t:
    for r in t.map(run, jobs): print(r, flush=True)
