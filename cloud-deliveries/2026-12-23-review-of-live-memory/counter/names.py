"""Equal contents, a dead value formed again, a computed zero: names under edition 3 and under the text."""
import json
from examples import start, defs, B
from run_replay import run, S, envelope
cases = {"a=(x), b=(x), (a,b)": ("let", "a", ("tuple", "x"), ("let", "b", ("tuple", "x"), ("tuple", "a", "b"))),
 "length((x)) twice in a row, the tuple is dead between": ("let", "a", ("length", ("tuple", "x")), ("let", "b", ("length", ("tuple", "x")), ("tuple", "a", "b"))),
 "x - x with zero in the pool": ("tuple", ("sub", "x", "x"))}
for n, b in cases.items():
    d = start(defs(("main", ["x"], b))); print(n)
    for image, profile in (("/build-base/evaluator", "a3b-pair"), ("/build-new/evaluator", "a3b-pair"), ("/build-new/evaluator", "a4-live")):
        e = json.loads(json.dumps(d)); e["context"]["descriptors"]["profile"] = profile
        if profile != "a4-live": del e["grant"]["L"]
        code, lines, err = run(S + image, e)
        out = [(l["event"], json.dumps(f["reference"]), f.get("interned", "-")) for l in lines for f in l.get("fragments", []) if f["phase"] == "Stage" and l["event_debit"][1]]
        print("   %-24s %s" % (image[1:10] + " " + profile, out), lines[-1]["projection"]["result"] if lines else err)
