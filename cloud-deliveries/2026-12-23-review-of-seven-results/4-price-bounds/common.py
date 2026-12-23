"""Own helpers. Environment: FINAL = the result's folder final/, REF = reference evaluator.
actual(doc) runs the reference evaluator and adds up the debits itself. judge(claim, run) says whether a claim is true of a run."""
import json, os, sys, copy, random
HERE = os.path.dirname(os.path.abspath(__file__))
FINAL = os.environ.get("FINAL"); REF = os.environ["REF"]
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, "..", "shared"))
import ref as R
if FINAL:
    sys.path.insert(0, FINAL)
    import guard_io, checker_a, checker_b, kernel_a, kernel_b, proposer
    A = checker_a.verify; B = checker_b.verify
def enc(d): return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
def bits(n): return max(1, n.bit_length())
def actual(d, timeout=60):
    """(status, (w,c,events), width or None). status: return, unmatched, cut-W, cut-C, external, pre-entry, tool"""
    code, out, err = R.run(REF, enc(d) if isinstance(d, dict) else d, "ordinary", timeout)
    if code: return "tool", None, err.strip()[:200]
    rows = R.records(out); w = c = e = 0; end = None
    for r in rows:
        k = r["kind"]
        if k == "pre-entry": return "pre-entry", (0, 0, 0), r["report"]["cause"]
        if k == "private-event":
            w += r["event_debit"][0]; c += r["event_debit"][1]
            if r["committed_prefix_after"] > r["committed_prefix_before"]: e += 1
            assert [w, c] == r["committed_pair"] and e == r["committed_prefix_after"]
        if k == "public-projection": end = r["projection"]
    if "result" in end:
        v = end["result"]; return "return", (w, c, e), bits(v) if type(v) is int else 1
    if "failure" in end: return "unmatched", (w, c, e), None
    ax = end["stop"].get("axis")
    return ("cut-" + {"work": "W", "construction": "C"}.get(ax, ax) if ax else "external"), (w, c, e), None
def judge(bounds, run):
    """True: the claim holds for this run. bounds = {prefix, result_width}"""
    st, p, w = run; lo, hi = bounds["prefix"]
    if not all(a <= x <= b for a, x, b in zip(lo, p, hi)): return False
    if st != "return": return True
    rw = bounds["result_width"]
    return rw is not None and rw[0] <= w <= rw[1]
def proof(raw, which):
    """proof of the author's proposer as plain JSON data, or (None, reason)"""
    f = proposer.build_a if which == "a" else proposer.build_b
    try: return json.loads(guard_io.compact(f(raw))), None
    except (kernel_a.Unknown, kernel_b.Unknown, guard_io.Cap, MemoryError, RecursionError) as x: return None, "UNKNOWN " + str(x)
    except (guard_io.Refused, KeyError, TypeError, ValueError, IndexError, AttributeError) as x: return None, "REFUSED " + type(x).__name__ + " " + str(x)
class Prog:
    """builder of start documents. Values: int | ('t',(..)) | ('c',choice,count,number,v)"""
    def __init__(s, choices=None): s.pool = {}; s.ix = {}; s.defs = {}; s.n = 0; s.ch = dict(choices or {"q": 3}); s.empty = s.ref(("t", ())); s.none = s.ref(("c", "option", 2, 0, ("t", ())))
    def ref(s, v):
        if v not in s.ix:
            x = v if type(v) is int and v < 1 << 60 else ["natural", bits(v), bin(v)[2:][::-1]] if type(v) is int else ["tuple", [s.ref(y) for y in v[1]]] if v[0] == "t" else ["case", v[1], v[2], v[3], s.ref(v[4])]
            s.ix[v] = "L%d" % len(s.pool); s.pool[s.ix[v]] = x
        return s.ix[v]
    def d(s, name, pars): s.defs[name] = {"parameters": list(pars), "sites": {}}
    def new(s): s.n += 1; return "o%d" % s.n
    def at(s, d, node, k=None): k = k or s.new(); s.defs[d]["sites"][k] = node; return k
    def lit(s, d, v): return s.at(d, ["literal", s.ref(v)])
    def loc(s, d, b): return s.at(d, ["local", b])
    def doc(s, inp, W=10**9, C=10**9, start="t", schedule="no-external-interruption", entry="main"):
        return {"batch": "own", "start": start, "context": {"admission": "candidate", "admission_map": "candidate-map", "build": "paper-not-installed", "descriptors": {"canonical": "E3", "hash": "e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e", "profile": "a3b-pair"}, "export": "b", "program": start, "schedule": schedule, "scope": "serial-root"},
                "pool": s.pool, "admissions": {"h": s.ref(inp)}, "offered": ["h"], "grant": {"W": W, "C": C}, "declarations": s.ch, "program": {"entry": entry, "definitions": s.defs}, "selection": ["main", "entry", 1], "builtin_pool": [s.empty, s.none]}
