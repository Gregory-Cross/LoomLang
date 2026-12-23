"""make-start.py run as the page says, on wrong and odd inputs and on random good ones.
usage: tool5.py FOLDER_WITH_TOOL SCRATCH REF SHARED_DIR"""
import sys, json, subprocess, pathlib, random, collections
from graph5 import *; from solve5 import certificate
tool, scr, REF = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]
sys.path.insert(0, sys.argv[4]); import ref
scr.mkdir(exist_ok=True); PROG = json.load(open(tool/"PROGRAM-FULL.json"))
def make(raw, out="o.start.json", fresh=True):
    (scr/"i.json").write_bytes(raw if isinstance(raw, bytes) else raw.encode())
    if fresh: (scr/out).unlink(missing_ok=True)
    p = subprocess.run([sys.executable, str(tool/"make-start.py"), "i.json", out], cwd=scr, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip(), (scr/out).exists()
def offered(doc): return value(doc["pool"], doc["admissions"][doc["offered"][0]])
def refrun(doc, obs="ordinary"):
    rc, out, err = ref.run(REF, doc, obs)
    if rc: return "exit %d: %s" % (rc, err.strip()[:110])
    q = json.loads(out.splitlines()[-1]); return str(q.get("projection", q).get("result", q.get("projection", q)))[:110]
G = '{"A":[[1,2],[2,4]],"b":[1,3],"certificate":{"multipliers":[-2,1]}}'
def g(a, b): assert a in G; return G.replace(a, b)
big = 10**30
cases = {
 "good": G, "Boolean in A": g("[1,2]", "[true,2]"), "float 1.0": g("[1,2]", "[1.0,2]"), "1e3": g("[1,2]", "[1e3,2]"), "string": g("[1,2]", '["1",2]'),
 "NaN": g("[1,2]", "[NaN,2]"), "Infinity": g("[1,2]", "[Infinity,2]"), "null row": g("[1,2]", "null"), "minus zero -0": g("[1,2]", "[-0,2]"),
 "fraction 1/2 unquoted": g("[1,2]", "[1/2,2]"),
 "denominator 0": '{"A":[[1]],"b":[1],"certificate":{"numerators":[0],"denominator":0}}',
 "denominator -1": '{"A":[[1]],"b":[1],"certificate":{"numerators":[-1],"denominator":-1}}',
 "empty A,b; multipliers []": '{"A":[],"b":[],"certificate":{"multipliers":[]}}',
 "m=0, n=2 given, solution": '{"A":[],"b":[],"n":2,"certificate":{"numerators":[0,0],"denominator":1}}',
 "m=0, n not given, 2 numerators": '{"A":[],"b":[],"certificate":{"numerators":[0,0],"denominator":1}}',
 "n=0, b=0": '{"A":[[],[]],"b":[0,0],"certificate":{"numerators":[],"denominator":1}}',
 "n=0, b!=0": '{"A":[[],[]],"b":[0,3],"certificate":{"multipliers":[0,1]}}',
 "ragged": g("[2,4]", "[2]"), "b too short": g("[1,3]", "[1]"), "multipliers too many": g("[-2,1]", "[-2,1,0]"), "n contradicts": g('"b"', '"n":3,"b"'),
 "duplicate key b": g('"b":[1,3]', '"b":[1,2],"b":[1,3]'), "duplicate key A": g('"A":[[1,2],[2,4]]', '"A":[[1,0],[0,1]],"A":[[1,2],[2,4]]'),
 "extra key comment": g('"b"', '"comment":"mine","b"'), "both kinds": g("[-2,1]", '[-2,1],"denominator":1,"numerators":[0,0]'),
 "BOM": b"\xef\xbb\xbf" + G.encode(), "CRLF": G.replace(",", ",\r\n"), "UTF-16": G.encode("utf-16"), "not UTF-8": g('"b"', '"c\u00e9":1,"b"').encode("latin-1"),
 "empty file": "", "top level list": "[1]", "deep nesting": "[" * 200000,
 "coefficient 2^62": '{"A":[[%d]],"b":[%d],"certificate":{"numerators":[1],"denominator":1}}' % (2**62, 2**62),
 "coefficient 2^62-1": '{"A":[[%d]],"b":[%d],"certificate":{"numerators":[1],"denominator":1}}' % (2**62-1, 2**62-1),
 "coefficient 10^30": '{"A":[[%d]],"b":[%d],"certificate":{"numerators":[1],"denominator":1}}' % (big, big),
 "coefficient of 5000 digits": g("[1,2]", "[1" + "0"*5000 + ",2]"),
 "W negative": g('"b"', '"W":-1,"b"'), "W=5": g('"b"', '"W":5,"b"'), "W=10^30": g('"b"', '"W":%d,"b"' % big), "W=true": g('"b"', '"W":true,"b"'),
}
for name, raw in cases.items():
    rc, msg, made = make(raw); t = "TRACEBACK " + msg.splitlines()[-1][:80] if "Traceback" in msg else msg.splitlines()[0][:130]
    line = "%-34s exit %d start %-3s %s" % (name, rc, "yes" if made else "no", t)
    if made:
        doc = json.loads((scr/"o.start.json").read_text()); d = json.loads(raw if isinstance(raw, str) else raw.decode("utf-8-sig"))
        line += " | start holds the input: %s | reference: %s" % (offered(doc) == want_input(d), refrun(doc))
    print(line)
rc, msg, made = make(G); before = (scr/"o.start.json").read_bytes(); rc, msg, made = make(cases["n=0, b=0"], fresh=False)
print("output exists: exit", rc, msg, "| old file untouched:", before == (scr/"o.start.json").read_bytes())
R = random.Random(9); K = collections.Counter()
for k in range(300):
    m, n = R.randint(0, 4), R.randint(0, 4); s = R.choice((1, 9, 10**6, 10**17))
    d = {"A": [[R.randint(-s, s) for _ in range(n)] for _ in range(m)], "b": [R.randint(-s, s) for _ in range(m)], "n": n}
    d["certificate"] = certificate(d["A"], d["b"], n) if k % 2 else R.choice(({"multipliers": [R.randint(-s, s) for _ in range(m)]}, {"numerators": [R.randint(-s, s) for _ in range(n)], "denominator": R.randint(1, s)}))
    rc, msg, made = make(json.dumps(d)); assert rc == 0, msg
    doc = json.loads((scr/"o.start.json").read_text()); w = want_input(d)
    same = offered(doc) == w and doc["program"] == PROG
    const = {"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"empty":E,"none":NONE,"false":("c","truth",0,E),"true":("c","truth",1,E),"solution":("c","solution",0,E),"contradiction":("c","contradiction",0,E)}
    same &= all(value(doc["pool"], a) == b for a, b in const.items())
    from solve5 import right
    same &= ("certificate equations hold" in msg) == (right(d["A"], d["b"], n, d["certificate"]) is not None)
    e = dict(d); e["b"] = [x + 1 for x in d["b"]]; planted = offered(doc) == want_input(e) and m > 0
    K["start, constants, program and preview right", same] += 1; K["planted fault (b+1) not noticed", planted] += 1
print(dict(K))
