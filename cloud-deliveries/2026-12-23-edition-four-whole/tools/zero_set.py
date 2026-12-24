"""The test set and the other stored starts with the row shl.zero. The stored documents keep what they are for: where a price decides, the grant moves with it. Twelve new documents.
usage: zero_set.py TREE OLD NEW NEW_STARTS     OLD and NEW are the folders of the second evaluator (writer.py, show.py, facts.py) before and after"""
import csv, hashlib, importlib, json, lzma, re, sys
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import csr_matrix
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
def load(folder):
    for m in ("writer", "show", "facts"): sys.modules.pop(m, None)
    sys.path.insert(0, folder); r = [importlib.import_module(m) for m in ("writer", "show", "facts")]; sys.path.pop(0); assert all(Path(m.__file__).parent == Path(folder).resolve() or str(folder) in m.__file__ for m in r); return r
tree, (W0, S0, F0), (W1, S1, F1) = Path(sys.argv[1]), load(sys.argv[2]), load(sys.argv[3]); assert W0 is not W1
T, D = tree/"compiler/m2/editions/E4/tests", tree/"compiler/m2/development"; ch = lambda W: dict(W.CHOICES, variant="c12"); SEEN = {"shl.natural", "shl.zero"}; dumps = lambda d: json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def ending(t, W):
    c, text, fs = W.write(t, "ordinary", ch(W)); L = [json.loads(x) for x in text.split("\n")[:-1]]
    if c or not L or "projection" not in L[-1]: return None, fs, L
    last = [l for l in L if l["kind"] == "private-event"][-1]; return (len(L), last["site"], last["visit"], last["phase"], json.dumps(L[-1]["projection"].get("stop"))), fs, L
def fit(t):
    """the grant with which the document still ends as it did, as near to its price as before"""
    was, fs, L = ending(t, W0)
    if was is None or not any(f["row"] in SEEN for f in fs): return t
    d = json.loads(t); w0 = d["grant"]["W"]
    n = len([f for f in fs if f["row"] in SEEN and f["w"] is not None and f["hook"] != "before-quote"])
    pick = lambda W: [f["w"] for f in W.write(t, "ordinary", ch(W))[2] if f["row"] in SEEN and f["w"] is not None and f["hook"] != "before-quote"][:n]
    delta = sum(pick(W0))-sum(pick(W1)); last = [l for l in L if l["kind"] == "private-event"][-1]; refused = last["phase"] in ("WorkCheck", "PairCheck")
    spare = (last["balances_before"] if refused else last["settled"])[0]-(next((f["w"] for f in reversed(fs) if f["w"] is not None), 0) if refused else 0); same = lambda g: ending(json.dumps(dict(d, grant=dict(d["grant"], W=g)), ensure_ascii=False), W1)[0]
    now = same(w0)
    if delta and w0-delta >= 0 and (-60 <= spare < 500 or now != was) and same(w0-delta)[-1:] == was[-1:] and same(w0-delta)[1:4] == was[1:4]: d["grant"]["W"] = w0-delta; return dumps(d)
    if now is None or now[-1] != was[-1]:        # refused for work before, and the new row is so cheap that it isn't any more
        g = next((g for g in range(min(w0, 5000), -1, -1) if (lambda e: e and e[1:3] == was[1:3] and e[-1] == was[-1])(same(g))), None)
        print("a smaller grant, so that it still ends as its name says:", d["start"], w0, g, was, same(g) if g is not None else now)
        if g is not None: d["grant"]["W"] = g; return dumps(d)
    return t
def said(F, k, i, L):
    try: return F.fact(k, i, L, 0)
    except Exception: return "-"
if __name__ == "__main__":
    lines = (T/"starts.jsonl").read_bytes().decode().split("\n")[:-1]; rows = {r["name"]: r for r in csv.DictReader((T/"SET.tsv").open(encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)}; head = list(next(iter(rows.values())))
    keys = {l.split("\t")[0]: set(l.split("\t")[1].split(" ")) for l in (T/"KEYS.tsv").read_bytes().decode().split("\n")[1:-1]}; code = {l.split("\t")[0]: l.split("\t")[2] for l in (T/"expected.tsv").read_bytes().decode().split("\n")[1:-1]}
    before = set().union(*keys.values()); out, moved, fact = [], [], lambda F, k, i, L: F.fact(k, i, L, 0)
    for l in lines:
        n = json.loads(l)["start"]; r = rows[n]
        if code[n] == "2": out.append(l); continue
        m = fit(l); a = dict(S0.show(l, ch(W0))); b = dict(S1.show(m, ch(W1))); extra = keys[n]-set(a); now = keys[n] if keys[n] == {r["key"]} and r["key"][0] == "T" else set(b) | extra
        if m != l: moved.append(n)
        if r["key"] not in now:
            c = sorted(now-keys[n] or now); c = [k for k in c if k[0] == r["key"][0]] or c; print("another key for", n, r["key"], "->", c[0]); r["key"] = c[0]
        obs = "linked-exact" if r["fact"].startswith("linked-exact: ") else "ordinary"; pre = "linked-exact: " if obs != "ordinary" else ""; L = [json.loads(x) for x in W1.write(m, obs, ch(W1))[1].split("\n")[:-1]]
        i = None if pre else b.get(r["key"])
        if r["key"] in extra:
            O = [json.loads(x) for x in W0.write(l, obs, ch(W0))[1].split("\n")[:-1]]
            i = next(j for j in [None, *range(len(O))] if pre+said(F0, r["key"], j, O) == r["fact"])   # the line that the old fact spoke of
        r["fact"] = pre+fact(F1, r["key"], i, L); keys[n] = now; out.append(m)
    small = {n for n, r in rows.items() if r["set"] == "small"}; covered = set().union(*(keys[n] for n in small))
    for l in Path(sys.argv[4]).read_bytes().decode().split("\n")[:-1]:
        d = json.loads(l); n = d["start"]; b = dict(S1.show(l, ch(W1))); keys[n] = set(b); L = [json.loads(x) for x in W1.write(l, "ordinary", ch(W1))[1].split("\n")[:-1]]
        k = sorted(set(b)-before-covered or set(b)-covered or {x for x in b if "shl" in x} or b)[0]; s = "small" if set(b)-covered else "large"; covered |= set(b) if s == "small" else set()
        rows[n] = {"name": n, "set": s, "from": "claude/cloud-2026-12-23-edition-four-whole", "key": k, "section": "E4-b, Table E4-b, prices", "fact": fact(F1, k, b[k], L)}; out.append(l)
    everything = sorted(set().union(*keys.values())); at = {k: i for i, k in enumerate(everything)}; names = list(keys); cost = np.array([1 if rows[n]["set"] == "small" else 1.0001 for n in names])
    A = csr_matrix(([1]*sum(map(len, keys.values())), tuple(zip(*[(at[k], j) for j, n in enumerate(names) for k in keys[n]]))), shape=(len(everything), len(names))); s = milp(cost, constraints=LinearConstraint(A, 1), integrality=np.ones(len(names)), bounds=Bounds(0, 1), options={"time_limit": 40, "mip_rel_gap": 0}); assert s.status == 0
    was = {n for n in names if rows[n]["set"] == "small"}; small = {n for n, x in zip(names, s.x) if x > .5}; print("small set: in", sorted(small-was), "out", sorted(was-small))
    for n in names: rows[n]["set"] = "small" if n in small else "large"
    rec, exp = [], ["name\tobserver\texit\tbytes\tsha256"]
    for l in out:
        n = json.loads(l)["start"]; rows[n]["sha256"] = hashlib.sha256((l+"\n").encode()).hexdigest(); rows[n]["keys"] = str(len(keys[n]))
        for o in ("ordinary", "linked-exact"):
            c, t, _ = W1.write(l, o, ch(W1)); exp.append(f"{n}\t{o}\t{c}\t{len(t.encode())}\t{hashlib.sha256(t.encode()).hexdigest()}"); rec.append(json.dumps([n, o, t], ensure_ascii=False))
    order = [json.loads(l)["start"] for l in out]; w = lambda f, ls: (T/f).write_bytes(("\n".join(ls)+"\n").encode())
    w("starts.jsonl", out); w("SET.tsv", ["\t".join(head)]+["\t".join(rows[n][h] for h in head) for n in (list(rows))]); w("KEYS.tsv", ["name\tkeys"]+[n+"\t"+" ".join(sorted(keys[n])) for n in order]); w("expected.tsv", exp); (T/"records.jsonl.xz").write_bytes(lzma.compress(("\n".join(rec)+"\n").encode(), preset=9 | lzma.PRESET_EXTREME))
    print(len(out), "documents, other grants", len(moved), "; keys", len(everything), "gone", sorted(before-set(everything)), "new", len(set(everything)-before), "; small", len(small), "misses", sorted(set(everything)-set().union(*(keys[n] for n in small))), "least", len(small), "proved")
    p = T/"README.md"; t = p.read_bytes().decode()
    for a, b in (("the small set, 176 documents", f"the small set, {len(small)} documents"), ("# all 552", f"# all {len(out)}")): assert t.count(a) == 1; t = t.replace(a, b)
    t, n = re.subn(r"The small set shows all \d+ keys, and no smaller choice of these documents does\.", f"The small set shows all {len(everything)} keys" + (", and no smaller choice of these documents does." if True else f". {round(s.fun)} of the documents would be enough; the choice is that of the first set, with what the row `shl.zero` needs."), t); assert n == 1; p.write_bytes(t.encode())
    # the other stored starts: only grants. Their streams are made by remake.py
    for f in ("a4_compared.json", "a1_hand.json", "stream_compare_test.json"):
        L = (D/f).read_bytes().decode().split("\n"); c = []
        for i, l in enumerate(L):
            tail = "," if l.endswith(",") else ""
            try: r = json.loads(l.rstrip(","))
            except ValueError: continue
            if type(r) is not dict or type(r.get("start")) is not dict or r["start"]["context"]["descriptors"]["profile"] != "a4-pair": continue
            g, m = r["start"]["grant"], json.loads(fit(json.dumps(r["start"], ensure_ascii=False)))["grant"]
            if g != m: a = '"grant":{"W":%d,' % g["W"]; b = '"W":%d}' % g["W"]; assert l.count(a) == 1 or l.count('"grant":'+json.dumps(g, separators=(",", ":"))) >= 1, l[:300]; L[i] = l.replace('"grant":'+json.dumps(g, separators=(",", ":")), '"grant":'+json.dumps(m, separators=(",", ":"))); c.append((r["name"], g["W"], m["W"]))
        (D/f).write_bytes("\n".join(L).encode()); print(f, "other grants", c)
    q = D/"a4_set.py"; t = q.read_bytes().decode(); q.write_bytes(t.replace("The 552 documents", f"The {len(out)} documents").encode())
