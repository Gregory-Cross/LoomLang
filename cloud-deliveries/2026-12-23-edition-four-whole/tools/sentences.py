"""Holds what the new sentences of the page claim against every stored record. usage: sentences.py TREE [EVALUATOR]"""
import json, lzma, sys, subprocess
from collections import Counter
from pathlib import Path
sys.set_int_max_str_digits(0)
T = Path(sys.argv[1])/"compiler/m2/editions/E4/tests"; n = Counter(); bad = []
def need(ok, what, name):
    n[what] += 1
    if not ok: bad.append((what, name))
def walk(o):
    yield o
    for x in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else ()): yield from walk(x)
raw = {json.loads(l)["start"]: (l+chr(10)).encode() for l in (T/"starts.jsonl").read_bytes().decode().split("\n")[:-1]}
starts = {k: json.loads(b) for k, b in raw.items()}
code = {tuple(l.split("\t")[:2]): l.split("\t")[2] for l in (T/"expected.tsv").read_bytes().decode().split("\n")[1:-1]}
for l in lzma.open(T/"records.jsonl.xz", "rt", encoding="utf-8", newline="\n"):
    name, ob, text = json.loads(l); L = [json.loads(x) for x in text.split("\n")[:-1]]
    if code[name, ob] == "2": need(not L, "a refused document has no line", name); continue
    kinds = [x["kind"] for x in L]
    if kinds[0] == "pre-entry": need(len(L) == 1, "a pre-entry report is the whole record", name); continue
    need(kinds[0] == "private-event" and L[0]["event"] == "entry" and kinds.count("public-projection") == 1 and kinds[-1] == "public-projection", "a run that reaches the entry ends with its one projection", name)
    causes = [w["cause"] for x in L for w in walk(x) if isinstance(w, dict) and "cause" in w and w is not x.get("start_context", {}).get("schedule") and (w.get("phase") == "HostStop" or set(w) == {"cause"})]
    sch = starts[name]["context"]["schedule"]
    for c in causes: need(isinstance(sch, dict) and c == sch["cause"], "each cause of a stop is that of the schedule", name)
    for x in L:
        for w in walk(x):
            if not isinstance(w, dict): continue
            if "binary_digits" in w:
                b = w["binary_digits"]; v = w.get("natural"); width = w.get("width") or (w.get("header") or {}).get("width") or w.get("construction")
                need(set(b) <= {"0", "1"} and (b == "0" or b[0] == "1") and len(b) == width and (v is None or int(b, 2) == v), "digits: highest first, as many as the width, zero is 0", name)
            if "role" in w and "binary_digits" in w: n["  of these, numbers of a division"] += 1
            if "widths" in w and "natural_stages" in w:
                s = w["natural_stages"]; need(w["widths"] == {"quotient": len(s[0]["binary_digits"]), "remainder": len(s[1]["binary_digits"])}, "widths of a division are bits(q) and bits(r)", name)
        if x["kind"] == "private-event" and x["event"] == "divmod" and x["fragments"]:
            q = x["fragments"][0].get("e4_price", {}); st = [f for f in x["fragments"] if f["phase"] == "Stage"]
            if q.get("route") == "divmod.short" and st: need(st[0]["widths"] == {"quotient": 1, "remainder": q["a"]}, "short division: widths 1 and a", name)
        if x["kind"] == "private-event" and x["event"] == "shr" and x["fragments"]:
            f = x["fragments"][0]; rows = [f["e4_price"]["route"]] + [w["price_row"] for w in walk(x["fragments"]) if isinstance(w, dict) and "price_row" in w] + ([x["primitive"]["route"]] if "commit" in x["terminal"] else [])
            if rows[0] != "shr.wrong-kind": need(set(rows) == {"shr.natural"}, "both right shifts say shr.natural everywhere", name)
        for w in walk(x.get("fragments", [])):
            if isinstance(w, dict) and "work_certificate" in w: need(w["work_certificate"]["symbolic_deficit"]["operands"] == [h["reference"] for h in x["fragments"][0]["operand_headers"]], "operands of a certified stop: left, then right", name); n["  of these, with equal names"] += w["work_certificate"]["symbolic_deficit"]["operands"][0] == w["work_certificate"]["symbolic_deficit"]["operands"][1]
for k, v in n.items(): print(v, k)
print("BAD", len(bad), bad[:10])
if len(sys.argv) > 2:
    def said(k, d): p = subprocess.run([sys.argv[2], d["batch"]+"/"+k, "ordinary", "program-stdin", str(len(raw[k]))], input=raw[k], capture_output=True); return p.returncode, len(p.stdout), bool(p.stderr.strip())
    ref = [k for k in starts if code[k, "ordinary"] == "2"]; print(len(ref), "refused documents; the evaluator's end other than exit 2, no byte, words:", [k for k in ref if said(k, starts[k]) != (2, 0, True)])
