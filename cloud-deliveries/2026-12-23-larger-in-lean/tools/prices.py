#!/usr/bin/env python3
"""prices.py EVALUATOR E3RUN CHECKS-FOLDER OP... [--no-lean OP...]
Table E4-b of the page (tools/pagemodel.py, written from the page alone) beside the evaluator and e3run.
One event op(x,y) per document; grants: ample, one unit of work short, one of construction short, and hopeless.
Compared: row, price, value, requested, deficits, phase, widths, and in the evaluator's record R, p, T, gamma and the digit ranges."""
import sys, json, random, collections, subprocess, tempfile, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), sys.argv[3]]
import pagemodel as M, compare as C
ev, lean = sys.argv[1:3]
rest = sys.argv[4:]; cut = rest.index("--no-lean") if "--no-lean" in rest else len(rest)
ops, skip = [o for o in rest if o != "--no-lean"], set(rest[cut+1:])
R = random.Random(60)
def pairs(op):
    s = {(x, y) for x in range(12) for y in range(12)}
    edge = [v for k in range(4, 9) for v in (2**k-1, 2**k, 2**k+1)]
    s |= {(R.choice(edge), R.choice(edge)) for _ in range(120)}
    if op in ("shl",): s |= {(x, y) for x in (0, 1, 5, 2**70) for y in (31, 32, 100, 2**40, 2**70)}
    elif op == "shr": s |= {(x, y) for x in (0, 1, 5, 2**70-1) for y in (6, 7, 8, 63, 64, 69, 70, 127, 128, 2**40, 2**70)}
    else: s |= {(R.getrandbits(R.choice([9, 40, 90])), R.getrandbits(R.choice([1, 9, 40, 90]))) for _ in range(60)}
    return sorted(s)
def doc(i, op, x, y, W, C_):
    return json.dumps({"batch":"P","start":f"p{i}","context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},
     "pool":{"x":x,"y":y} if x != y else {"x":x},"admissions":{"h":"x"},"offered":["h"],"grant":{"W":W+3,"C":C_},"declarations":[],
     "program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","y" if x != y else "x"],"r":["prim",op,["a","b"]]}}}},"selection":["d","r",1],"builtin_pool":[]})
cases = []
for op in ops:
    for x, y in pairs(op):
        far = op == "shl" and y > 1000
        if far: grants = [(2, 5), (2**38, 5)] if y == 2**40 else [(2, 5)]
        else:
            m = M.model(op, x, y); w, c = m["work"], m["cons"]
            grants = [(w, c), (w-1, c), (w, c-1), (R.randrange(w), R.randrange(c+1))]
        cases += [(op, x, y, *g) for g in grants]
docs = [doc(i, *c) for i, c in enumerate(cases)]
def record(line):
    b = line.encode(); d = json.loads(line)
    p = subprocess.run([ev, f"P/{d['start']}", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    assert p.returncode == 0, p.stderr
    L = [json.loads(l) for l in p.stdout.split(b"\n") if l]
    return next(e for e in L if e.get("occurrence") == "r"), C.cut(L, "ordinary")["run"]
with ThreadPoolExecutor(4) as pool: recs = list(pool.map(record, docs))
pick = [i for i, c in enumerate(cases) if c[0] not in skip]
with tempfile.NamedTemporaryFile("w", suffix=".jsonl", encoding="utf-8") as f:
    f.write("\n".join(docs[i] for i in pick) + "\n"); f.flush()
    ours = dict(zip(pick, C.lean(lean, f.name, [docs[i] for i in pick], False))) if pick else {}
count = collections.Counter(); bad = []
def said(run):
    """price, value and refusal as the answer shows them"""
    e = run["end"]
    if e["kind"] == "cut": return ("cut", e["axis"], e["phase"], e["requested"], e["deficits"], e["widths"], e["rows"])
    x = run["events"][-1]; return ("paid", x["row"], x["price"], e["result"])
for i, (op, x, y, W, C_) in enumerate(cases):
    r = M.refusal(op, x, y, W, C_)
    if r is None:
        m = M.model(op, x, y); want = ("paid", m["row"], [m["work"], m["cons"]], m["value"])
    else: want = ("cut", r["axis"], r["phase"], r["requested"], r["deficits"], r)
    sides = [("evaluator", recs[i][1])] + ([("e3run", ours[i]["ordinary"]["run"])] if i in ours else [])
    for who, run in sides:
        got = said(run)
        if want[0] == "paid":
            v = got[3]
            show = f"⟨{want[3][0]},{want[3][1]}⟩" if op == "divmod" else str(want[3])
            row = recs[i][0]["primitive"]["route"] if who == "evaluator" else got[1]
            ok = (row, got[2], str(got[3])) == (want[1], want[2], show)
        else:
            ok = got[0] == "cut" and list(got[1:5]) == list(want[1:5])
            if ok and r["phase"] == "WorkCheck" and r.get("S") is not None: ok = got[5] == [list(r["S"]), list(r["D"]), r["classification"]]
        count[who + " " + want[0]] += 1
        if not ok: bad.append((who, op, x, y, W, C_, want, got))
    q = recs[i][0]; fr = {f["phase"]: f for f in q["fragments"]}
    if r is None or not r.get("certified"):
        m = M.model(op, x, y) if not (op == "shl" and y > 1000) else None
        if m:
            e = fr["Quote"]["e4_price"]
            if [e["R"], e["T"], e["gamma"]] != [m["R"], m["T"], m["gamma"]] or e["p"] != m["p"]: bad.append(("quote", op, x, y, e, m))
            for ph, key in (("SizePass", "size"), ("Stage", "stage")):
                if ph in fr:
                    got = fr[ph].get("digit_ranges"); got = got if got is None else [[g["position"], g["first"], g["last"], g["sweep"]] for g in got]
                    exp = m[key] if m[key] is None else [list(a) for a in m[key]]
                    count["digit lists"] += 1
                    if got != exp: bad.append(("digits", op, x, y, ph, got, exp))
                elif ph == "SizePass" and r is None and m["size"] is not None: bad.append(("no size pass", op, x, y))
    count["certified"] += bool(r and r.get("certified"))
print(len(cases), "documents", dict(count), "differences", len(bad))
for b in bad[:8]: print("  ", str(b)[:700])
sys.exit(bool(bad))
