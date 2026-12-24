"""What does a compiled program take on trust? Builds the program "always 7" and changes the offer behind its back.
Set LOOM_TREE, LOOM_WORK, LOOM_EVALUATOR and LOOM_CHECKS (folder checks of claude/cloud-2026-12-23-review-of-compiled-seven)."""
import copy, json, os, sys
sys.path.insert(0, os.environ["LOOM_CHECKS"])
import both
import a1_emit
base = {"batch":"B","start":"s","context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"x":5,"y":7},"admissions":{"h":"x"},"offered":["h"],"builtin_pool":[],"grant":{"W":400,"C":40},"declarations":[],"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"n","sites":{"n":["literal","y"]}}}},"selection":["d","n",1]}
image = both.image(base, "production")
true_wire = a1_emit.prepare(a1_emit.written(base), "ordinary")[1]
def run(wire):
    keep = a1_emit.prepare
    a1_emit.prepare = lambda raw, o: (None, wire, None)
    try: return both.compiled(image, base, "ordinary")
    finally: a1_emit.prepare = keep
def end(r):
    if r[0]: return f"exit {r[0]}, {r[2].strip()!r}, {len(r[1])} bytes"
    return "result " + str(json.loads(r[1].splitlines()[-1])["projection"].get("result"))
honest = run(true_wire); print("honest offer:", end(honest), "| same bytes as the evaluator:", honest[1] == both.evaluated(base, "ordinary")[1])
def offer(change):
    o = json.loads(true_wire); change(o); return a1_emit.written(o)
def subject(d): return json.loads(a1_emit.prepare(a1_emit.written(d), "ordinary")[1])["subject"]
def input9(o): o["pool"]["x"] = 9
r = run(offer(input9)); print("other input, same program digest:", end(r), "| same bytes as the honest record:", r[1] == honest[1])
def lit8(o): o["pool"]["y"] = 8
r = run(offer(lit8)); print("LITERAL changed to 8, program digest left as it was:", end(r))
other = copy.deepcopy(base); other["pool"]["y"] = 8
print("  the digest that this program should have is another one:", subject(other) != subject(base))
def label(o): o["context"]["program"] = "Q"
r = run(offer(label)); print("program's name tag changed to Q, digest left:", end(r), "| record says", json.loads(r[1].splitlines()[0])["start_context"]["program"] if r[1] else "-")
def wrong(o): o["subject"] = "0" * 64
print("control, another program digest:", end(run(offer(wrong))))
