"""The main reader's own start for the case of 0230: a jump inside a definition by rules.
usage: python3 -B jump_check.py REPOSITORY EVALUATOR
d(p) = f(p).  f: rule 0 (a.1 x) -> f(id(x)); rule 1 (a.0 y) -> y.  id(q) = q.  Input a.1(a.0(7)) returns, a.1(a.2(7)) fails.
Expected by hand from EDITION.md 65-71 before the run: heads tried from 0 in both activations; the failure names a.2(7)."""
import copy, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "reference-build"))
from run_start import run
doc = json.load(open(pathlib.Path(sys.argv[1]) / "compiler/m2/editions/E3/mixed/MixB.json"))
doc["pool"] = {"n7": 7, "e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "u0": ["case", "a", 3, 0, "n7"], "u2": ["case", "a", 3, 2, "n7"],
               "ok": ["case", "a", 3, 1, "u0"], "bad": ["case", "a", 3, 1, "u2"]}
doc["builtin_pool"] = ["e", "none"]; doc["declarations"] = {"a": 3}; doc["grant"] = {"W": 40, "C": 0}; doc["selection"] = ["d", "entry", 1]
doc["program"] = {"entry": "d", "definitions": {
    "d": {"parameters": ["p"], "sites": {"c": ["call", "f", ["r"]], "r": ["local", "d.p"]}, "root": "c"},
    "id": {"parameters": ["q"], "sites": {"r": ["local", "id.q"]}, "root": "r"},
    "f": {"parameters": ["v"], "sites": {"j": ["call", "f", ["k"]], "k": ["call", "id", ["x"]], "x": ["local", "f.r0.x"], "y": ["local", "f.r1.y"]},
          "rules": [{"patterns": [["con", "a", 1, [["var", "x"]]]], "body": "j"}, {"patterns": [["con", "a", 0, [["var", "y"]]]], "body": "y"}]}}}
handle = next(iter(doc["admissions"]))
# x8 = ok: a.1(a.0(7)) under the two rules in the other order.
back = {"parameters": ["v"], "sites": {"x": ["local", "f.r0.x"], "j": ["call", "f", ["z"]], "z": ["local", "f.r1.z"]},
        "rules": [{"patterns": [["con", "a", 0, [["var", "x"]]]], "body": "x"}, {"patterns": [["con", "a", 1, [["var", "z"]]]], "body": "j"}]}
# "x8" goes from rule 1 back to rule 0: only this one can see a matcher that does not restart. By hand: 7.
for label in ("ok", "bad", "x8"):
    d = copy.deepcopy(doc); d["program"]["definitions"]["f"] = back if label == "x8" else d["program"]["definitions"]["f"]; d["admissions"] = {handle: "ok" if label == "x8" else label}
    code, rows, err, _ = run(sys.argv[2], d)
    print("==", label, "exit", code, err.strip())
    for r in rows:
        if r["kind"] == "public-projection": print("  ", json.dumps(r["projection"], ensure_ascii=False))
        elif r.get("phase") == "RuleSelection":
            sel = r.get("selected"); print("   rules: call", r["site"], "activation", r["activation"], "-> callee", r["callee_activation"], "rejected", len(r["rejected"]), "rule", sel and sel.get("rule"))
        elif r["kind"] == "private-event":
            pub = next((f["publication"] for f in r["fragments"] if f["phase"] == "Commit"), {}); print("   event", r["site"], "activation", r["activation"], "paid", r["event_debit"], "->", pub.get("reference", pub.get("activation")))
