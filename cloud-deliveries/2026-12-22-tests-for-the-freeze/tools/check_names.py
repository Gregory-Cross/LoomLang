"""The translation of names.py beside the Lean text of the branch names-theorem-in-lean, on every document given.
python3 -B check_names.py EVALUATOR E3NAMES LEAN_SCRIPTS_FOLDER DOCUMENTS...      (a folder of .json files, or a file with a document in each line)
Lean gives for a document: the record of today (old), the record under the decided rule (new), and its own translation of new back to old, each cut down
to places, prices, balances, names of operands and values, and the end. Compared: 1. my new record, cut down in the same way, with Lean's new;
2. the evaluator's record, cut down, with Lean's translation of its new record; 3. in both records everything but names is equal."""
import collections, json, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, sys.argv[3])
import names, observe
import compare_names as L
def small(records, definitions, new):
    """Lean's form of a whole record. The page's `interned` is what tells their reader that a value was formed, so it is put back for the reading."""
    if new:
        for r in records:
            for f in r.get("fragments", ()):
                if f["phase"] == "Stage" and ("natural" in f or "header" in f or "arity" in f) and isinstance(f["reference"], list) and f["reference"][0] == "formed": f["interned"] = False
    events, end = L.reference_names(records, definitions)
    if new:
        for e in events: e["act"].pop("interned", None)
    return events, end
def bare(x): return "N" if isinstance(x, list) and len(x) == 2 and x[0] in ("formed", "builtin", "canonical") else {k: "N" if k.endswith("reference") or (k in ("tuple", "index") and not isinstance(v, int)) else ["N"] * len(v) if k in ("slots", "argument_references") else bare(v) for k, v in x.items() if k != "interned"} if isinstance(x, dict) else [bare(v) for v in x] if isinstance(x, list) else x
def main():
    ref, lean, _, *given = sys.argv[1:]; raws = []
    for g in map(Path, given): raws += [(p.stem, p.read_bytes().rstrip(b"\n")) for p in sorted(g.glob("*.json"))] if g.is_dir() else [("%s:%d" % (g.name, i), l) for i, l in enumerate(g.read_bytes().splitlines(), 1) if l]
    count, bad = collections.Counter(), []
    todo = []
    for n, raw in raws:
        code, out, err = observe.evaluator(ref, raw, "linked-exact")
        if code or json.loads(out.splitlines()[0])["kind"] == "pre-entry": count["no run"] += 1
        else: todo.append((n, raw, out))
    with tempfile.NamedTemporaryFile("wb", suffix=".jsonl") as f:
        f.write(b"".join(r + b"\n" for _, r, _ in todo)); f.flush(); answers = subprocess.run([lean, f.name], capture_output=True, check=True).stdout.decode().split("\n")[:-1]
    assert len(answers) == len(todo)
    for (n, raw, out), a in zip(todo, answers):
        a = json.loads(a); ds = list(json.loads(raw)["program"]["definitions"])
        if "error" in a: count["Lean's reader refuses"] += 1; bad.append((n, a["error"])); continue
        for o, old in (("linked-exact", out), ("ordinary", observe.evaluator(ref, raw, "ordinary")[1])):
            new = names.translate(raw, old); x, y = [[json.loads(l) for l in t.splitlines()] for t in (old, new)]
            if b"interned" in new: bad.append((n, "interned"))
            if bare(x) != bare(y): bad.append((n, "more than names differs"))
            for title, rs, want, is_new in (("new", y, a["new"], True), ("old", x, a["translated"], False)):
                ev, end = small(rs, ds, is_new)
                if L.dump(ev) != L.dump(want["events"]) or L.dump(end) != L.dump(L.lean_end(want["end"])): bad.append((n, o + ": differs from Lean's " + title))
            count["records changed by the rule" if new != old else "records equal under both rules"] += 1
    print(len(raws), "documents", dict(count), "different", len(bad)); [print("  ", *b) for b in bad[:20]]; return bool(bad)
if __name__ == "__main__": sys.exit(main())
