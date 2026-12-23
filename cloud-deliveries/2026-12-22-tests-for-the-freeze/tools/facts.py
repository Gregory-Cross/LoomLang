"""The sentences of EDITION.md about named files (line 134), checked once on the files themselves.  python3 -B facts.py REPOSITORY EVALUATOR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import observe
E3, ref = Path(sys.argv[1]) / "compiler/m2/editions/E3/mixed", sys.argv[2]
def ask(n): code, out, err = observe.evaluator(ref, (E3 / (n + ".json")).read_bytes().rstrip(b"\n"), "linked-exact"); return observe.short(code, out, err), [json.loads(l) for l in out.splitlines()]
bad = 0
def say(s, ok, what):
    global bad; bad += not ok; print("ok    " if ok else "DIFFER", s, what)
a, ra = ask("MixA"); prices = [r["event_debit"] for r in ra if r["kind"] == "private-event"]
say("L134.1", (a["W"], a["C"]) == (56, 4) and [24, 2] in prices and [28, 2] in prices, (a["W"], a["C"], prices))
b, _ = ask("MixB"); say("L134.2", (b["W"], b["C"], b["result"]) == (43, 6, 8), (b["W"], b["C"], b["result"]))
def formed(n): return [f["reference"] for r in ask(n)[1] if r["kind"] == "private-event" for f in r["fragments"] if f["phase"] == "Stage" and "interned" in f]
s, z = formed("ZeroSeed"), formed("ZeroNew"); say("L134.3", s != z and ["canonical", "natural-zero"] in s and ["canonical", "natural-zero"] not in z, (s, z))
g = {n: ask(n)[0] for n in ("G28", "G28W", "G28C", "G28WC")}; say("L134.4", [x["ending"] for x in g.values()] == ["return", "cut work", "cut construction", "cut work"], {k: (v["ending"], v["W"], v["C"]) for k, v in g.items()})
r = ask("BareArg")[1]; p = next(f["prepayment"] for e in r if e.get("event") == "call" for f in e["fragments"] if f["phase"] == "Quote")[0]; say("L134.5", p["origin"]["occurrence"] == "n1" and p["paid_event"]["occurrence"] == "n2", (p["origin"]["site"], p["paid_event"]["site"]))
for n in ("Direct", "ThroughLet"): say("L134.6", ask(n)[0]["ending"] == "analysis as operand", n)
for n in ("NoRules", "NoAnalysis"): x = ask(n)[0]; say("L134.7", x["ending"] == "report", (n, x["result"]["cause"], x["result"]["operation"]))
x, y = ask("Fail")[0], ask("CallShort")[0]; say("L134.8", (x["ending"], y["ending"]) == ("failure", "cut work"), (x["ending"], x["W"], y["ending"], y["W"]))
sys.exit(bool(bad))
