"""A run that meets the build's depth of 64 frames: what the image says, and what a limit is then."""
from base import *
b = Bench(TREE, WORK / "deep")
def chain(n): # f0 calls f1 calls ... : no tail calls, since each answer goes through a tuple
    defs = {"main": dict(parameters=["x"], root="r", sites=dict(r=["call", "f1", ["a"]], a=["local", "main.x"]))}
    for k in range(1, n + 1):
        f = "f%d" % k
        defs[f] = dict(parameters=["q"], root="r", sites=dict(r=["local", f + ".q"]) if k == n else dict(r=["call", "f%d" % (k + 1), ["a"]], a=["local", f + ".q"]))
    return defs
import walks
for n in (63, 64):
    d = walks.document({}, "r", {}, 5, 1000, 1000); d["program"]["definitions"] = chain(n)
    p = b.image(d, single=False); code, out, err, live, _ = b.run(p, d); last = json.loads(out.splitlines()[-1])
    print("frames below the entry's:", n, "exit", code, repr(err), "last line:", json.dumps(last["projection"]))
import own
d = own.OWN["loop"]; d["pool"]["input"] = 301; d["grant"] = dict(W=10**6, C=10**6)
b = Bench(TREE, WORK / "deep2"); p = b.image(d, single=False); code, out, err, _, _ = b.run(p, d)
print("150 turns of a loop: exit", code, json.dumps(json.loads(out.splitlines()[-1])["projection"], ensure_ascii=False))
d = own.OWN["twice"]; d["grant"] = dict(W=100, C=100); p = b.image(d)
for level in (63, 64):
    for call in ("step", "tail"):
        code, out, err, _, s = b.run(p, d, [("step", 0), ("open", 3), ("open", 2), ("step", 1), ("level", level), (call, 2), ("end", 0)])
        print("the call's event by a1_%s in frame %d: answer %d, %s, exit %d" % (call, level, s[-1]["answer"], s[-1]["cause"] if s[-1]["stop"] else "paid", code))
