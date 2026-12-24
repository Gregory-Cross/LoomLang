"""A compiled program's own stop at the call of a definition with rules: is there a `rule-selection` line? And what do the judges say of a run that has one?
    on_linux2.py ruled.py NEW_FOLDER     (as guards.py)"""
import json, os, sys, importlib.util
from pathlib import Path
T = os.environ["LOOM_TREE"] + "/compiler/m2/"; sys.path.insert(0, T + "development"); sys.path.insert(0, str(Path(__file__).parent))
import a1_offer, a1_emit, a1_compare, odd, a4_storage as S
spec = importlib.util.spec_from_file_location("runner", T + "editions/E4/tests/run.py"); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
out = Path(sys.argv[1]); out.mkdir(); build, _ = a1_offer.workshop(out); sys.argv[1] = os.environ["LOOM_EVALUATOR"]
f = {"parameters": ["x"], "rules": [{"patterns": [["var", "v"]], "body": "s"}], "sites": {"s": ["prim", "add", ["c", "k"]], "c": ["call", "f", ["u"]], "u": ["local", "f.r0.v"], "k": ["literal", "q"]}}
d = odd.doc(program=odd.prog({"n": ["call", "f", ["a"]], "a": ["local", "d.p"]}, f=f), grant={"W": 2000, "C": 2000})
e = odd.doc(program=odd.prog({"n": ["call", "g", ["a"]], "a": ["local", "d.p"]}, g=dict(f, rules=[{"patterns": [["var", "v"]], "body": "k"}], sites={"k": ["literal", "q"]})))
dump = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
def look(name, doc, code, text, err):
    want = "".join(dump(x) for x in odd.go(doc)[1]); ls = text.splitlines(True); tail = [json.loads(x) for x in ls[-3:]]
    i = max(i for i, x in enumerate(ls) if '"kind":"private-event"' in x); stop = json.loads(ls[i]); print(name, "| exit", code, err.strip(), "| last lines", [x.get("transition") or x["kind"] for x in tail], "| runner:", R.own_stop(want.encode(), text.encode()))
    w = want.splitlines(True); j = next(k for k in range(i + 1, len(w)) if json.loads(w[k]).get("transition") == "rule-selection"); r = json.loads(w[j])
    for k in ("call_commit_ordinal", "callee_activation", "rejected", "selected"): r.pop(k, None)
    r.update(selection="unreached", phase="HostStop", available=stop["settled"], committed_prefix=stop["committed_prefix_after"])
    more = "".join(ls[:i + 1]) + dump(r) + "".join(ls[i + 1:]); print("   the same with a rule-selection line | runner:", R.own_stop(want.encode(), more.encode()), "| own_end of a1_compare allows it:", a1_compare.own_end("".join(ls[:i]).encode(), stop).startswith("".join([dump(r), *ls[i + 1:]]).encode()))
c = a1_offer.child(build("deep ruled", d, "production", []), a1_emit.prepare(a1_offer.raw(d), "ordinary")[1]); look("stack guard", d, *c[:3])
p = build("ruled storage", e, "production", S.COUNTING); last = S.run(p, S.offer(e, "ordinary"))[3]
for n in range(1, last + 1):
    code, text, err, _, who, _ = S.run(p, S.offer(e, "ordinary", " " * n))
    if '"occurrence":"n"' in text and '"cause":"memory guard"' in text and text.endswith("}\n") and '"public-projection"' in text: look("memory guard, refused " + who, e, code, text, err); break
