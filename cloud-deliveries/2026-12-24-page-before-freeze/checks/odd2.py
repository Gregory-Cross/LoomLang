"""The doubtful places that reader A names (A, C to F): the evaluator, and whether the set has such a start.   odd2.py EVALUATOR E4-FOLDER"""
import json, sys
import odd
L = ["local", "d.p"]; pro = lambda f, args: odd.prog({"n": ["call", "f", args], "a": L, "b": L}, f=f)
an = {"n": ["prim", "mul", ["c", "b"]], "c": ["case_of", "a", "option", [[0, "x"], [1, "y"]], None], "a": L, "b": L, "x": ["literal", "q"], "y": ["literal", "q"]}
def end(t, d, pick=None):
    for o in ("ordinary", "linked-exact"):
        c, ls, err = odd.go(d, o); z = ls[-1] if ls else {}; print(t, "|", o, "| exit", c, "|", len(ls), "lines |", z.get("projection") or z.get("report", {}).get("cause") or "", "|", err, "|", pick(ls) if pick and ls else "")
end("A unused empty tuple e", odd.doc(pool={"q": 7, "e": ["tuple", []]}, program=odd.prog({"n": ["prim", "compare", ["a", "b"]], "a": L, "b": L})), lambda ls: [x["fragments"][-1]["publication"]["slots"] for x in ls if x.get("event") == "compare"])
end("C one ground and the screen", odd.doc(grant={"W": 9}, program=odd.prog(an))); end("C the screen alone", odd.doc(program=odd.prog(an)))
end("D head (v,v)", odd.doc(program=pro({"parameters": ["x", "y"], "rules": [{"patterns": [["var", "v"], ["var", "v"]], "body": "z"}], "sites": {"z": ["literal", "q"]}}, ["a", "b"])))
end("E handle not admitted", odd.doc(admissions={}))
one = lambda rules, sites: odd.doc(program=odd.prog({"n": ["call", "f", ["a"]], "a": L}, f={"parameters": ["x"], "rules": rules, "sites": sites}))
end("F no rules", one([], {})); end("F two patterns, one parameter", one([{"patterns": [["var", "v"], ["var", "w"]], "body": "z"}], {"z": ["literal", "q"]}))
c = one([{"patterns": [["con", "option", 0, []]], "body": "z"}], {"z": ["literal", "q"]}); c["context"] = odd.sched(["d", "n", 1], "commit")
end("no rule fits, stop at commit of the call", c, lambda ls: [x.get("transition") or x["kind"] for x in ls])
exp = {}; 
for l in open(sys.argv[2] + "/tests/expected.tsv", encoding="utf-8"): n, o, x, *_ = l.split("\t"); exp[n, o] = x
import lzma, collections
cause = collections.Counter()
for l in lzma.open(sys.argv[2] + "/tests/records.jsonl.xz", "rt", encoding="utf-8"):
    n, o, t = json.loads(l)
    if o == "ordinary" and '"kind":"pre-entry"' in t: cause[json.loads(t.split("\n")[0])["report"]["cause"]] += 1
print("the set, documents by their one ground:", dict(cause))
