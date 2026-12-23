"""Shared by my checks of 0237: run a start on the evaluator and bring its records into one small form. Own code; nothing of the author's is imported."""
import json, os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "reference-build"))
from run_start import run
SCRATCH = pathlib.Path(os.environ.get("REVIEW_SCRATCH", "/tmp/claude-0/-home-user-LoomLang/08d9d66d-496a-5137-927f-223f6bd8c503/scratchpad"))
AUTHOR = SCRATCH / "dot/0237"
EXE = SCRATCH / "ref/evaluator"

def text(v):
    """A value of the author's form as the evaluator prints it inside a compound."""
    if isinstance(v, int): return str(v)
    if v[0] == "tuple":
        return "⟨" + ",".join(map(text, v[1])) + "⟩"
    return f"{v[1]}.{v[3]}({text(v[4])})"

def printed(v): return v if isinstance(v, int) else text(v)

def values(doc, rows):
    """Reference (as JSON text) -> value in the author's form, from the pool and the tuples and cases staged in the run."""
    pool, out = doc["pool"], {}
    def of(label):
        e = pool[label]
        if isinstance(e, int): return e
        return ["tuple", [of(x) for x in e[1]]] if e[0] == "tuple" else ["case", *e[1:4], of(e[4])]
    for l in pool: out[json.dumps(l)] = of(l)
    out[json.dumps(["canonical", "natural-zero"])] = 0
    for r in rows:
        for f in r.get("fragments", []):
            if f["phase"] == "Stage" and "slots" in f:
                kids = [out[json.dumps(s)] for s in f["slots"]]
                h = f["header"]
                out.setdefault(json.dumps(f["reference"]), ["tuple", kids] if h["kind"] == "tuple" else ["case", h["choice"], h["count"], h["alternative"], kids[0]])
    return out

def ledger(rows):
    """[site, request, paid?] in order."""
    return [[r["site"], r["requested"], "commit" in r["terminal"]] for r in rows if r["kind"] == "private-event"]
