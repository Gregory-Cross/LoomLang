"""The builder: documents that name what they want, and allowances that a first run of the evaluator gives.

    python3 build.py EVALUATOR OUT [--only TEXT]          OUT gets starts.jsonl, records.jsonl and wants.tsv

A document is made by `doc` in a file of docs:
    doc(name, why, sites or definitions, pool, want, **more)
  sites        {occurrence: node} of the one definition `d` with the parameter p and the root r; or definitions={name: definition} with entry="d"
  pool         {label: value}; the first label is offered, unless offered= says another
  want         what the allowance is to do. The builder runs the document once with plenty and reads the prices there:
    plenty()                      more than enough of both
    paid()                        exactly what the whole run costs, so the last unit of both is spent
    short_work(AT)                the event AT, reached with everything before it paid, lacks one unit of work; construction is exact
    short_construction(AT)        the same with one unit of construction; work is exact
    short_both(AT)                one unit of each
    left(AT, W, C)                when AT is reached just W and C are left, whatever AT costs. None: plenty
    beside(AT, dW, dC)            when AT is reached its own price and dW, dC more are left (may be negative). None: plenty
  stop         (AT, "before-quote" | "hold" | "commit", cause): the schedule of the start
  select       the selection, which linked-exact samples: a priced site, not an analysis or a let (default: d, r, 1)
AT = (definition, occurrence, visit). The members of the document that a document wants otherwise can be given in `more`, as change=lambda d: ...
"""
import json, os, runpy, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
PLENTY = 10 ** 9
DOCS = []
WHERE = {}      # name: the file of docs/ that has it
OBS = ("ordinary", "linked-exact")
def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def plenty(): return ("plenty",)
def paid(): return ("paid",)
def beside(at, dw, dc): return ("beside", at, dw, dc)
def left(at, w, c): return ("left", at, w, c)
def short_work(at): return beside(at, -1, 0)
def short_construction(at): return beside(at, 0, -1)
def short_both(at): return beside(at, -1, -1)


def doc(name, why, sites=None, pool=None, want=("plenty",), stop=None, definitions=None, offered=None, builtin=(), declarations=(), profile="a4-pair", change=None, exit=0, text=None, seen=(), select=("d", "r", 1)):
    if any(d["start"] == name for d, *_ in DOCS): raise SystemExit(f"{name} stands twice")
    definitions = definitions or {"d": {"parameters": ["p"], "root": "r", "sites": sites}}
    d = {"batch": "E4", "start": name, "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
         "pool": dict(pool), "admissions": {"h": offered or next(iter(pool))}, "offered": ["h"], "builtin_pool": list(builtin), "grant": {"W": PLENTY, "C": PLENTY}, "declarations": [list(x) for x in declarations],
         "program": {"entry": "d", "definitions": definitions}, "selection": list(select)}
    if stop: at, after, cause = stop; d["context"]["schedule"] = {"selection": list(at), "after": after, "cause": cause}
    if change: change(d)
    DOCS.append((d, why, want, exit, text, tuple(seen)))


def run(evaluator, d, observer="ordinary", line=None):
    line = line or dump(d).encode() + b"\n"
    p = subprocess.run([str(evaluator), f"{d['batch']}/{d['start']}", observer, "program-stdin", str(len(line))], input=line, capture_output=True, timeout=60)
    return p.returncode, p.stdout.decode(), p.stderr.decode(errors="replace").strip()


def allowance(evaluator, d, want):
    """the grant that does what is wanted, by the prices of this evaluator"""
    if want[0] == "plenty": return {"W": PLENTY, "C": PLENTY}
    if want[0] == "exactly": return {"W": want[1], "C": want[2]}      # only where the page speaks of the number itself, such as 0
    first = json.loads(dump(d)); first["context"]["schedule"] = "no-external-interruption" if want[0] != "paid" else d["context"]["schedule"]
    code, out, err = run(evaluator, first); events = [e for e in map(json.loads, out.splitlines()) if e["kind"] == "private-event"]
    if code or not events: raise SystemExit(f"{d['start']}: the first run ended with exit {code}: {err}")
    if want[0] == "paid": return dict(zip("WC", events[-1]["committed_pair"]))
    kind, at, w, c = want; e = next((e for e in events if [e["definition"], e["occurrence"], e["visit"]] == list(at)), None)
    if e is None: raise SystemExit(f"{d['start']}: the event {at} isn't reached")
    before = [x - y for x, y in zip(e["committed_pair"], e["event_debit"])]; own = e["event_debit"] if kind == "beside" else [0, 0]
    if kind == "beside" and e["phase"] != "Commit": raise SystemExit(f"{d['start']}: {at} has no price in the first run")
    return {k: PLENTY if x is None else b + o + x for k, x, b, o in zip("WC", (w, c), before, own)}


def make(evaluator, only=""):
    """[(name, why, want, line, {observer: (exit, record)}, sources)]"""
    out = []
    for d, why, want, exit, text, seen in DOCS:
        if only not in d["start"]: continue
        if exit == 0 and d.get("grant") == {"W": PLENTY, "C": PLENTY}: d["grant"] = allowance(evaluator, d, want)
        line = (text(dump(d)) if text else dump(d)).encode() + b"\n"; got = {o: run(evaluator, d, o, line) for o in OBS}
        exits = exit if isinstance(exit, dict) else dict.fromkeys(OBS, exit)
        if any(got[o][0] != exits[o] for o in OBS): raise SystemExit(f"{d['start']}: exits {[g[0] for g in got.values()]} where {exits} are wanted: {[g[2][:200] for g in got.values()]}")
        if any(exits[o] == 2 and (g[1] or not g[2]) for o, g in got.items()): raise SystemExit(f"{d['start']}: no proper refusal")
        out.append((d["start"], why, want, line, {o: g[:2] for o, g in got.items()}, seen))
    return out


def load(folder=Path(__file__).resolve().parent / "docs"):
    """the documents of all files of docs, in the order of the files' names"""
    DOCS.clear(); WHERE.clear()
    for p in sorted(Path(folder).glob("*.py")): exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), {**globals(), "__name__": "documents"}); WHERE.update({d[0]["start"]: p.stem for d in DOCS if d[0]["start"] not in WHERE})
    return DOCS


if __name__ == "__main__":
    evaluator, out = sys.argv[1], Path(sys.argv[2]); load(); out.mkdir(parents=True, exist_ok=True)
    rows = make(evaluator, sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else "")
    (out / "starts.jsonl").write_bytes(b"".join(r[3] for r in rows))
    (out / "records.jsonl").write_text("".join(json.dumps([r[0], o, *r[4][o]], ensure_ascii=False) + "\n" for r in rows for o in OBS), encoding="utf-8")
    (out / "wants.tsv").write_text("".join("\t".join((r[0], r[1], dump(r[2]))) + "\n" for r in rows), encoding="utf-8")
    print(len(rows), "documents")
