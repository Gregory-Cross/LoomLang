"""What each start exercises: the evaluator's counted points, and features of the document and its record. python3 -B cover.py COV_DIR SCRATCH BANK_DIR REPO
COV_DIR/cov is the evaluator built as bytecode, program.ml compiled by `ocamlcp -P a` (a counter in each function, branch, match arm, loop and handler;
1.3 s to build), COV_DIR/points prints a dump's counters. Writes SCRATCH/cover.json: start -> [points reached, features]. tables.py makes the tables.
Not seen by points: a condition's inner parts, values, order, core.ml and the reader. Not seen by features: whatever is not listed in features()."""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import faults
POINTS = r'''let () = for i = 1 to Array.length Sys.argv - 1 do
  let ic = open_in_bin Sys.argv.(i) in let l : (string * (string * int array)) list = input_value ic in close_in ic;
  List.iter (fun (m, (_, a)) -> Printf.printf "%s %d" m (Array.length a); Array.iteri (fun i n -> if n > 0 then Printf.printf " %d" i) a) l; print_newline () done'''
def form(defs, n):
    k = n[0]; return ("ruled call" if "rules" in defs[n[1]] else "plain call") if k == "call" else n[1] if k == "prim" else k
def order(l, i): return "only" if len(l) == 1 else "first" if i == 0 else "last" if i == len(l) - 1 else "inner"
def tree(prog):
    defs = prog["definitions"]; at = defaultdict(set)
    for f, D in defs.items():
        if "root" in D: at[f, D["root"]].add("entry root" if f == prog["entry"] else "callee root")
        for r in D.get("rules", []): at[f, r["body"]].add("rule body")
        for s, n in D["sites"].items():
            k = form(defs, n); c = n[0]
            kids = [("init", n[1]), ("body", n[2])] if c == "let" else [(order(n[2], i), x) for i, x in enumerate(n[2])] if c == "call" else \
                [(order(n[1], i), x) for i, x in enumerate(n[1])] if c == "tuple" else [("payload", n[3])] if c == "case" else [("left", n[2][0]), ("right", n[2][1])] if c == "prim" else \
                [("operand", n[1])] if c == "length" else [("subject", n[1]), ("index", n[2])] if c == "get" else \
                [("subject", n[1])] + [("arm " + order(n[3], i), b[1]) for i, b in enumerate(n[3])] + ([("else", n[4])] if n[4] else []) if c == "case_of" else []
            for p, x in kids: at[f, x].add(k + " " + p)
    return at
def features(d, R, code):
    prog = d["program"]; defs = prog["definitions"]; at = tree(prog); F = set(); prof = d["context"]["descriptors"]["profile"]; sites = lambda r: (r["definition"], r["occurrence"])
    if code == 2: F.add("refused with exit 2 " + str([sorted(at[f, x]) for (f, x) in at if defs[f]["sites"][x][0] == "case_of"][:1])); return F
    widths = {}
    for r in R:
        if r["kind"] == "pre-entry": F.add("report " + r["report"]["cause"]); continue
        if r["kind"] == "public-projection":
            p = r["projection"]; x = p.get("result"); F.add("projects " + (type(x).__name__ if "result" in p else next(k for k in ("failure", "stop") if k in p))); continue
        s = sites(r); t = r.get("transition"); node = defs[s[0]]["sites"].get(s[1]); me = form(defs, node) if node else "entry"
        if t is None or t in ("let-extension", "analysis-enter"):
            for p in at[s]: F.add("pair | %s | %s" % (p, me))
            if r.get("visit", 1) > 1: F.add("again | " + me)
            if t is None and any(q.get("site") == r["site"] for k in ("pending_arguments", "pending_construction", "pending_primitives") for q in r.get(k, [])): F.add("again while open | " + me)
        if t is None:
            stop = r["terminal"].get("stop"); quote = r["fragments"][0] if r["fragments"] else {}
            pr = r.get("primitive") or {}; heads = quote.get("operand_headers", []); w = [h.get("width", h.get("kind")) for h in heads]
            if me in ("add", "sub", "compare", "get", "length") and w:
                rel = "natural " + ("same width" if w[0] == w[1] else "left narrower" if w[0] < w[1] else "left wider") if len(w) == 2 and all(type(x) is int for x in w) else "of " + ",".join("natural" if type(x) is int else x for x in w)
                F.add("operands | %s | %s" % (me, rel))
                if any(type(x) is int and x > 3 for x in w): F.add("operands | %s | wider than 3" % me)
                pub = next((f for f in r["fragments"] if f["phase"] == "Stage"), {}); F.add("route | %s | %s" % (me, pub.get("route", pr.get("route"))))
            for f in r["fragments"]:
                if f["phase"] == "Stage" and "interned" in f: F.add("reused %s | %s" % (f["interned"], me))
            if stop:
                F.add("stop | %s | %s" % (stop.get("axis", "host " + str(stop.get("after"))), me))
                for p in at[s]: F.add("stop at | %s | %s" % (stop.get("axis", "host"), p))
                if "axis" in stop and all(type(x) is int and x > 0 for x in r["deficits"]): F.add("stop short on both")
        elif t == "analysis-select":
            x = r["selection"]; h = r["subject_header"]; F.add("select | %s | %s" % (x["kind"], h["kind"] if x["kind"] == "Q-CaseNone" else order(node[3], x["position"]) if x["kind"] == "branch" else ""))
            if x["kind"] == "Q-CaseNone" and h["kind"] == "case": F.add("select | a case of another choice" + (" with as many" if h["count"] == dict([("option", 2), ("order", 3), ("truth", 2)] + [tuple(y) for y in (d["declarations"].items() if type(d["declarations"]) is dict else d["declarations"])]).get(node[2]) else ""))
            if "origin" in str(r["subject_origin"]): F.add("bare none | analysis subject")
        elif t == "analysis-subject-cut": F.add("subject cut")
        elif t == "rule-selection":
            F.add("rules | " + r["selection"] + (" rule %d" % min(r["selected"]["rule"], 2) if r["selection"] == "matched" else "")); F.add("rules | %d positions" % min(len(defs[r["target"]]["parameters"]), 3))
            for x in r.get("rejected", []):
                F.add("rules | fails at position %d depth %d %s%s" % (min(x["failing_position"], 3), min(x["failure"]["payload_depth"], 3), x["failure"]["reason"], ", names dropped" if x["discarded_bindings"] else ""))
                f = x["failure"]
                if f["reason"] == "different-tag": F.add("rules | another choice" if f["expected"][0] != f["observed"][0] else "rules | another number")
            if len(r.get("rejected", [])) > 1: F.add("rules | two heads fail")
            for b in (r.get("selected") or {}).get("substitution", []):
                F.add("rules | name at depth %d" % min(b["payload_depth"], 3))
                if "argument_origin" in b: F.add("rules | name inside a bare none")
            if r["selection"] == "unmatched":
                for p in at[s]: F.add("unmatched in | " + p)
                a = r["failure"]["argument_references"]
                if len(a) > 1: F.add("unmatched | several arguments" + (", one twice" if len({str(x) for x in a}) < len(a) else ""))
        for k in ("pending_construction", "pending_arguments"):
            for q in r.get(k, []):
                if any("origin" in c for c in q["completed"]): F.add("bare none | " + k)
        if t is None and any("origin" in p for f in r["fragments"] for p in f.get("prepayment", [])): F.add("bare none | call argument")
        if t == "let-extension" and "initializer_origin" in r: F.add("bare none | let")
    F.add("profile " + prof); return F
def main():
    cov, scratch, bank, repo = sys.argv[1:5]; exe = cov + "/cov"
    if not os.path.exists(cov + "/points"):
        open(cov + "/points.ml", "w").write(POINTS); subprocess.run(["ocamlc", "-w", "-a", "-o", "points", "points.ml"], cwd=cov, check=True)
    def go(item):
        n, d = item; b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(); dump = tempfile.mktemp(dir=scratch)
        p = subprocess.run([exe, d["batch"] + "/" + d["start"], "linked-exact", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=120, env=dict(os.environ, OCAMLPROF_DUMP=dump))
        l = subprocess.run([cov + "/points", dump], capture_output=True, text=True, check=True).stdout.split(); os.unlink(dump)
        return n, [list(map(int, l[2:])), sorted(features(d, [json.loads(x) for x in p.stdout.splitlines()], p.returncode))], int(l[1])
    with ThreadPoolExecutor(2) as pool: rows = list(pool.map(go, faults.documents(bank, repo)))
    json.dump({n: x for n, x, _ in rows}, open(scratch + "/cover.json", "w")); print("starts", len(rows), "points in program.ml", {k for _, _, k in rows})
if __name__ == "__main__": main()
