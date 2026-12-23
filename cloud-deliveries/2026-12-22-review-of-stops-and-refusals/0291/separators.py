"""The offers that show the wrong versions, as whole start documents, run on the evaluator. python3 -B separators.py REF SHARED_FOLDER
Reads hunt.out; adds by hand the smallest offers with two faults, one for each order of each pair. Writes separators/*.json and KEEP.jsonl."""
import hashlib, json, sys
from pathlib import Path
import evaluator
here = Path(__file__).resolve().parent
REF, shared = sys.argv[1:3]; sys.path.insert(0, shared); import ref
T = lambda *x: ["tuple", list(x)]
BY_HAND = [ # name, pool, which fault comes first
    ("missing-slot-then-cycle", [("a", T("z")), ("b", T("b"))], "slot"), ("cycle-then-missing-slot", [("a", T("a")), ("b", T("z"))], "cycle"),
    ("missing-slot-then-equal-values", [("a", T("z")), ("b", 0), ("c", 0)], "slot"), ("equal-values-then-missing-slot", [("a", 0), ("b", 0), ("c", T("z"))], "value"),
    ("cycle-then-equal-values", [("a", T("a")), ("b", 0), ("c", 0)], "cycle"), ("equal-values-then-cycle", [("a", 0), ("b", 0), ("c", T("c"))], "value"),
    ("equal-values-below-a-later-missing-slot", [("a", T("b", "c", "z")), ("b", 0), ("c", 0)], "value"), ("equal-values-found-above-their-entry", [("a", T("b")), ("b", T("c")), ("c", 0), ("d", T("c"))], "value"),
    ("shared-entry-by-two-ways", [("a", T("b", "c")), ("b", T("d")), ("c", T("d", "d")), ("d", 0)], "valid"), ("equal-cases-off-every-root", [("a", 0), ("b", ["case", "x", 9, 9, "a"]), ("c", ["case", "x", 9, 9, "a"])], "value")]
BY_HAND.append(("sorted-labels-133", [("%03d" % i, i) for i in range(133)], "valid"))
SHOWN = {"sorted-labels-133": ["height-never-updated", "only-the-parent-balanced"]} # from run.out: a path of more than 131 entries
# Offers whose fact a frozen or committed case of the repository already has.
COVERED = {"reachable-entries-only": "bad-self-cycle (development/a1_e2_rows.py:27)", "entries-from-the-last": "two equal naturals (development/a1_offer.py:187)", "spelling-compared": "one natural in two spellings (development/e3_offer.py:285)",
    "only-the-offered-handle-resolved": "a mapping to no entry (development/e3_offer.py:286)", "literals-not-looked-up": "a literal without an entry (development/e3_offer.py)", "one-side-limbs-reversed": "binary-read-from-the-highest, here",
    "handles-before-labels": "the reader in front refuses a repeated member (machine/a1_emit.py:79-82)", "reserved-before-literals": "the two sides name different faults, see REVIEW.md", "limb-count-only": "lowest-limb-only, here", "slots-by-address": "two equal tuples (development/a1_offer.py:189)"}
def ending(out):
    if not out: return dict(ending="refused")
    rows = [json.loads(l) for l in out.splitlines()]; last = rows[-1]
    if last["kind"] == "pre-entry": return dict(ending="report", cause=last["report"]["cause"], records=len(rows))
    paid = [r for r in rows if r["kind"] == "private-event"][-1]
    return dict(ending="done", result=last["projection"]["result"], records=len(rows), W=999, C=9, paid=[999-paid["settled"][0], 9-paid["settled"][1]])
def main():
    rows, seen = [], {}
    for line in (here/"hunt.out").read_text(encoding="utf-8").splitlines():
        name, found, says, offer = line.split("\t")[:4]
        if not offer.startswith("{"): continue
        o = json.loads(offer, object_pairs_hook=lambda p: p); o = dict(o)
        pool, adm = o["pool"], [tuple(x) for x in o["admissions"]]
        seen.setdefault(json.dumps([pool, adm, o["offered"], o["literals"], o["builtin_pool"]]), []).append((name, says))
    for key, names in seen.items():
        pool, adm, offered, literals, reserved = json.loads(key)
        rows.append((names[0][0], ([tuple(p) for p in pool], [tuple(a) for a in adm], offered, literals, reserved), [n for n, _ in names], None))
    for name, pool, first in BY_HAND: rows.append((name, (pool, [("h", pool[0][0])], "h", [], []), [], first))
    folder = here/"separators"; folder.mkdir(exist_ok=True); keep, known = [], {}
    for name, offer, shows, first in rows:
        doc = evaluator.document(offer)
        if doc in known: print(name, "| the same document as", known[doc]); continue
        known[doc] = name; (folder/(name + ".json")).write_bytes(doc)
        want, at = evaluator.expected(offer); assert first in (None, want), name
        got, place, err = evaluator.found(ref, REF, doc); code, out, _ = ref.run(REF, doc)
        ok = got == want and (not at or place == at); end = ending(out); shows = shows or SHOWN.get(name, [])
        child = {"label": "a label occurs twice", "handle": "a handle occurs twice", "slot": "a slot names no entry", "cycle": "an entry contains itself", "value": "two entries hold one value",
                 "target": "a handle names no entry", "literal": "a literal names no entry", "reserved": "a reserved label names no entry"}.get(want)
        if name not in COVERED: keep.append(dict(name=name, document="separators/%s.json" % name, sha256=hashlib.sha256(doc).hexdigest(), shows=shows,
            why="the smallest offer found that shows these wrong versions" if shows else "which of two facts is named first, or that none is a fault", expected_exit=code, **end, first_fault=want if child else None, place=at, evaluator=err.strip() or None, child=child and "catalogue: " + child))
        print(name, "|", ",".join(shows) or "-", "|", want, "| exit", code, "|", err.strip()[:110] or json.dumps(end), "|", "agrees" if ok else "DIFFERS", "|", "not kept: " + COVERED[name] if name in COVERED else "kept")
    (here/"KEEP.jsonl").write_text("".join(json.dumps(k, ensure_ascii=False) + "\n" for k in keep), encoding="utf-8")
if __name__ == "__main__": main()
