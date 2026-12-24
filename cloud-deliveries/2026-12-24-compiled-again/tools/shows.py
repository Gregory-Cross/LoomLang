"""What does a record show, in numbers? python3 -B shows.py TREE EVALUATOR [START.json...]   First the whole set of edition 4, then each start.
visits: greatest visit of one site. activation: greatest number of an activation. digits: widest operand of each operation. longest_line: in bytes. p_...: of the written program."""
import collections, json, lzma, re, subprocess, sys
sys.set_int_max_str_digits(0); tree, evaluator, *starts = sys.argv[1:]; E = tree + "/compiler/m2/editions/E4/tests/"
VISIT, ACT, SITE = re.compile(rb'"visit":(\d+)[,}]'), re.compile(rb'"activation":(\d+)'), re.compile(rb'"event":"(\w+)"')
PRICE = re.compile(rb'"e4_price":\{[^}]*?"a":(\d+)[^}]*?"b":(\d+)')
def facts(text):
    f = collections.Counter(); f["lines"] = text.count(b"\n"); f["bytes"] = len(text); f["longest_line"] = max(map(len, text.split(b"\n")))
    for l in text.split(b"\n"):
        for m in VISIT.finditer(l): f["visits"] = max(f["visits"], int(m[1]))
        m = ACT.search(l); f["activation"] = max(f["activation"], int(m[1]) if m else 0)
        e = SITE.search(l); p = PRICE.search(l)
        if e and p: k = e[1].decode(); f["n_" + k] += 1; f["digits_" + k] = max(f["digits_" + k], int(p[1]), int(p[2]))
    return f
def written(d):
    q = d["program"]["definitions"].values(); sites = [x for f in q for x in f.get("sites", {}).values()]
    return dict(p_definitions=len(q), p_sites=len(sites), p_most_sites_in_one=max((len(f.get("sites", {})) for f in q), default=0), p_pool=len(d["pool"]), p_most_parameters=max((len(f.get("parameters", f.get("params", []))) for f in q), default=0),
                p_declared=len(d["declarations"]))
top = {}
for l in open(E + "starts.jsonl", "rb").read().split(b"\n"):
    if not l.strip(): continue
    d = json.loads(l)
    if type(d.get("program")) is not dict: continue
    try: w = written(d)
    except (TypeError, AttributeError, KeyError): continue
    for k, v in w.items():
        if v > top.get(k, (0, ""))[0]: top[k] = (v, d["start"])
for x in lzma.open(E + "records.jsonl.xz", "rb").read().split(b"\n"):
    if not x.strip(): continue
    n, o, t = json.loads(x)
    if o == "ordinary":
        for k, v in facts(t.encode()).items():
            if v > top.get(k, (0, ""))[0]: top[k] = (v, n)
print("the set, greatest of any document:", {k: "%d (%s)" % v for k, v in sorted(top.items())})
for s in starts:
    raw = open(s, "rb").read(); d = json.loads(raw)
    p = subprocess.run([evaluator, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True)
    f = {**facts(p.stdout), **written(d)}
    print(s.split("/")[-1], len(raw), "bytes | beyond the set in:", {k: v for k, v in sorted(f.items()) if v > top.get(k, (0,))[0]}, "|", f["bytes"], "bytes in all")
