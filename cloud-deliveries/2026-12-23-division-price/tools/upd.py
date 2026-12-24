"""Remakes everything that stores a price: a4_compared.json, stream_compare_test.json, plan_runs.py. usage: upd.py TREE VARIANT EVALUATOR
Records come from the second writer, never from the evaluator; the evaluator is only asked whether it agrees."""
import hashlib, importlib, json, os, re, subprocess, sys
import os
S = os.environ["LOOM_WORKDIR"]          # holds second/writer (the folder second/writer of this delivery)
tree, variant, evaluator = sys.argv[1:4]; sys.path.insert(0, S+"/second/writer"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import regrant
from regrant import fit, write
D = tree+"/compiler/m2/development/"; sys.path.insert(0, tree+"/compiler/m2/machine"); import a1_emit
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()
def ev(doc, o):
    raw = a1_emit.written(doc); p = subprocess.run([evaluator, doc["batch"]+"/"+doc["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True); assert p.returncode == 0, p.stderr; return p.stdout.decode()
path = D+"a4_compared.json"; rows = open(path, encoding="utf-8").read().split("\n"); out, moved, news, equal = [], [], {}, 0
for l in rows:
    if not l.startswith("{"): out.append(l); continue
    r = json.loads(l.rstrip(",")); d = r["start"]; new = json.loads(fit(json.dumps(d), variant))["grant"]["W"]; o = l
    if new != d["grant"]["W"]:
        a = '"grant":{"W":%d,' % d["grant"]["W"]; assert l.count(a) == 1; o = o.replace(a, '"grant":{"W":%d,' % new); moved.append((r["name"], d["grant"]["W"], new)); d["grant"]["W"] = new
    for ob, s in r["streams"].items():
        c, t, _ = write(json.dumps(d), ob, variant); assert c == 0 and t == ev(d, ob), r["name"]; h = sha(t); equal += h == s["sha256"]; o = o.replace(s["sha256"], h)
        if ob == "ordinary": news[r["name"]] = [json.loads(x) for x in t.splitlines()]
    out.append(o)
open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out)); print("a4_compared: streams unchanged", equal, "; other grants", moved)
path = D+"stream_compare_test.json"; L = open(path, encoding="utf-8").read().split("\n"); d = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")); names = []
for i, l in enumerate(L):
    if not l.startswith("{") or not re.search('"divmod.funded"|"mul.natural"', l): continue
    tail = "," if l.endswith(",") else ""; r = json.loads(l.rstrip(",")); assert d(r)+tail == l
    r["start"] = json.loads(fit(json.dumps(r["start"], ensure_ascii=False), variant)) if r["start"]["grant"] != json.loads(fit(json.dumps(r["start"]), variant))["grant"] else r["start"]
    c, t, _ = write(json.dumps(r["start"]), r["observer"], variant); new = [json.loads(x) for x in t.splitlines()]; assert t == ev(r["start"], r["observer"]) and len(new) == len(r["records"]); ctx = next(b["start_context"] for b in new if "start_context" in b)
    if ctx != r["context"]: r["context"] = ctx
    for a, b in zip(r["records"], new):
        if a.get("start_context", 0) is None: assert b["start_context"] == r["context"]; b["start_context"] = None
    if r["records"] != new: names.append(r["name"])
    r["records"] = new; r["sha256"] = sha(t); L[i] = d(r)+tail
open(path, "w", encoding="utf-8", newline="\n").write("\n".join(L)); print("stream_compare_test:", names)
path = D+"plan_runs.py"; s = open(path, encoding="utf-8").read(); changed = []
def told(m):
    op = m[1]
    def row(k):
        x, y, w = int(k[1]), int(k[2]), int(k[3]); n = regrant.price(op, x, y, variant)
        if n != w: changed.append((op, x, y, w, n))
        return f"({x}, {y}, {n},"
    return re.sub(r"\((\d+), (\d+), (\d+),", row, m[0])
s = re.sub(r'    "(mul|divmod)": \[\(.*?\)\],\n', told, s, flags=re.S)
i = s.index("\nENDS = {"); j = s.index("}\n", i); e = s[i:j]
def endrow(m):
    if m[1] not in news: return m[0]
    p = [l for l in news[m[1]] if "committed_pair" in l][-1]["committed_pair"]
    if p[0] != int(m[2]): changed.append((m[1], int(m[2]), p[0]))
    assert p[1] == int(m[3]); return f'"{m[1]}": ({p[0]}, {p[1]},'
s = s[:i]+re.sub(r'"([^"]+)": \((\d+), (\d+),', endrow, e)+s[j:]
open(path, "w", encoding="utf-8", newline="\n").write(s); print("plan_runs:", changed)
