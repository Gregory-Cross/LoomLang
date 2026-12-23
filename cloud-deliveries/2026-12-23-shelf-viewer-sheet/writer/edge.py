"""edge.py TREE: documents at the writer's own limits, and callers' mistakes. Prints one line for each."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/compiler/m2/machine")
import a1_emit
def doc(profile="b2-pair", **more):
    return dict(dict(batch="B", start="S", context=dict(admission="A0", admission_map="i=n", build="B0", descriptors=dict(canonical="K0", hash="H0", profile=profile),
        export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool=dict(v=5), admissions=dict(i="v"), offered=["i"], grant=dict(W=1, C=0), declarations={},
        program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="n", sites=dict(n=["local", "d.p"])))), selection=["d", "n", 1]), **more)
raw = lambda d: json.dumps(d, ensure_ascii=False).encode("utf-8", "surrogatepass")
def say(name, data, observer="ordinary", f=None):
    t = time.perf_counter()
    try: r = (f or a1_emit.prepare)(data, observer); w = "accepted " + a1_emit.digest(b"".join(r[:2]))[:12]
    except BaseException as e: w = "%s: %r cause=%s suppressed=%s" % (type(e).__name__, str(e)[:110], type(e.__context__).__name__, e.__suppress_context__)
    print(name, "|", w); print("   %.2f s" % (time.perf_counter() - t), name, file=sys.stderr)
def named(name): d = doc(); d["program"]["definitions"][name] = 7; return d
def deep(n): x = 0; return raw(doc()).replace(b'"offered": ["i"]', b'"offered": ' + b"[" * n + b"]" * n)
say("healthy", raw(doc()))
for profile in ("a2-pair", "a2-tuple-pair"): say("healthy " + profile, raw(doc(profile)))
say("healthy a3a-pair", raw(doc("a3a-pair", builtin_pool=[])))
def boundary(): # the deepest document that prepare takes
    lo, hi = 1, 200000
    while lo < hi:
        mid = (lo + hi + 1) // 2
        try: a1_emit.prepare(deep(mid), "ordinary"); lo = mid
        except RecursionError: hi = mid - 1
    return lo
print("deepest list taken |", boundary())
say("beyond it", deep(200001))
say("beyond it, with an outer fault", deep(200001).replace(b'"pool"', b'"pol"'))
say("a natural of 100000 digits", raw(doc()).replace(b'"v": 5', b'"v": ' + b"7" * 100000))
say("the same, with an outer fault", raw(doc()).replace(b'"v": 5', b'"v": ' + b"7" * 100000).replace(b'"program"', b'"progrm"'))
say("8000001 bytes", raw(doc()) + b" " * 8000001)
say("no start, 8 MB", b'{"zz": [' + b"1," * 3900000 + b"1]}")
for name in ("a/b~c", "line\nbreak", "", "\u2028"): say("definition named %a is a number" % name, raw(named(name)))
say("a lone half of a pair in a name", raw(doc()).replace(b'"d": {', b'"\\ud800": 7, "d": {'))
say("text for bytes", raw(doc()).decode()); say("nothing for bytes", None); say("no observer", raw(doc()), None)
say("two members of one name", raw(doc()).replace(b'"batch"', b'"start": 1, "batch"'))
say("E3 by rules, misnamed", raw(doc("a3b-pair", builtin_pool=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], rule=[], sites={}))))))
for m in ("root", "rules"): say("E1 without " + m, raw(doc(program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], sites=7))))))
class Broken(dict): pass
kept = a1_emit.edition
def broken(*a): raise KeyError("descriptor_sha256")
a1_emit.edition = broken
say("a broken edition file, healthy start", raw(doc())); say("a broken edition file, no grant", raw({k: v for k, v in doc().items() if k != "grant"}))
a1_emit.edition = kept
def exhausted(*a): raise MemoryError()
kept = a1_emit._prepare if hasattr(a1_emit, "_prepare") else None
a1_emit.a2_subject.record = exhausted
say("memory runs out in the record", raw(doc("a2-pair")))
