"""Writes set/, more/, their EXPECTED.jsonl, records and lists from the choice.
python3 -B build_set.py EVALUATOR CANDIDATES CHOSEN.json FAULTS MATRIX..      Every answer is measured here on EVALUATOR, under both observers."""
import collections, gzip, hashlib, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
import classes, documents, matrix, model, names, observe
W, K = "rules/0231/WAYS-STARTS.json:", "stops/keep/0285:"
OLD = {"E3/byte-cases.json#Stop09": ("stop-commit-at-an-add-with-its-exact-price", "L122.7 L122.8 L124.9 L51.2"),
 "E3/byte-cases.json#Report02": ("report-a-visit-of-zero", "L82 L77.1 L77.2"), W + "I3b": ("the-index-of-get-is-no-analysis", "L112.4"),
 W + "C01a": ("no-unknown-member-at-the-top", "L11.21 L11.23"), W + "C02:context.build": ("the-context-names-a-build", "L11.14"), W + "C07b": ("only-one-handle-is-offered", "L11.7"),
 W + "C11b": ("a-selection-has-no-fourth-part", "L11.13"), W + "D01d": ("an-unoffered-handle-maps-into-the-pool-too", "L102.4"), W + "E08a": ("reserved-labels-allow-no-shared-site", "L11.17 L15.11"),
 W + "E10d": ("the-else-does-not-see-the-arm-binding", "L15.7"), W + "E10f": ("a-rule-body-does-not-see-the-parameters", "L15.9"), W + "E11b": ("a-call-has-no-argument-too-many", "L15.4"),
 W + "F03": ("a-stop-phase-is-one-of-three", "L122.1 L120.6"), W + "F07c": ("a-stop-target-is-found-in-its-own-definition", "L120.4 L120.5"), W + "F09": ("a-stop-visit-is-positive", "L120.5 L120.6"),
 W + "I8": ("the-screen-ends-after-the-first-head-of-variables", "L112.3"), "rules/0237/EXTRA-STARTS.json:start:X6": ("a-rejected-head-leaves-no-binding", "L69.6"),
 K + "both-root-rules": ("a-definition-has-no-root-beside-rules", "L15.1"), K + "disconnected-site": ("no-site-stands-apart", "L15.13"), K + "divmod": ("there-is-no-divmod", "L11.10 L15.3"),
 K + "double-14": ("report-a-missing-analysis-row", "L98 L106.15 L9.12"), K + "double-15": ("two-grounds-a-repeated-branch-of-no-choice", "L106.2 L90"), K + "duplicate-member": ("the-reader-refuses-a-repeated-member", "L11.12"),
 K + "empty-choice-name-zero-count": ("a-choice-name-may-be-empty", "L15.19 L106.4"), K + "empty-rule-list": ("report-an-empty-rule-list", "L93 L106.6"), K + "excluded-admission_mode": ("there-is-no-admission-mode", "L11.10 L11.19 L11.20"),
 K + "excluded-fixture_key": ("there-is-no-fixture-key", "L11.19 L11.20"), K + "missing-builtin_pool": ("builtin-pool-is-required", "L11.15"), K + "ordinary-ignored-selection": ("ordinary-ignores-what-linked-exact-counts-twice", "L102.6 L102.7"),
 K + "pattern-name-dot": ("a-pattern-variable-has-no-dot", "L15.15"), K + "site-entry": ("no-site-is-called-entry", "L15.14"), K + "text/a call to a definition without parameters": ("there-is-no-call-without-arguments", "L11.10 L15.4"),
 K + "text/schedule another word": ("the-schedule-word-is-exact", "L120.1"), K + "text/two binders with one spelling": ("a-local-fits-one-binder-only", "L106.11 L15.4"), K + "text/two equal tuples in the pool": ("equal-tuples-in-the-pool-are-refused", "L13.4"),
 K + "too-many-pattern-children": ("a-pattern-has-at-most-one-child", "L15.8"), "stops/keep/0287:NORULE-SUBJECT-short-before-quote": ("a-stop-before-quote-precedes-refusal-and-closes-subjects", "L122.2 L122.4 L122.10 L65.13 L128.3 L69.13"),
 "stops/keep/0291:count-ignored": ("no-ground-for-a-faulty-case-off-root", "L13.8 L126.1")}
def shape(code, out, err):
    m = re.search(r"has (\d+) pre-entry faults", err)
    return dict(exit=code, sha256=hashlib.sha256(out).hexdigest() if code == 0 else None, grounds=int(m[1]) if code and m else None)
def main():
    ref, cands, chosen, faults, *files = sys.argv[1:]; docs = dict(matrix.load(cands)); chosen = json.load(open(chosen))["chosen"]
    F = {r["id"]: r for r in map(json.loads, open(faults, encoding="utf-8"))}; M = {r["id"]: r["noticed"] for p in files for r in map(json.loads, open(p))}
    sentence = [l.split("\t")[0] for l in open(ROOT / "rules/sentences.tsv", encoding="utf-8")]; cs = set(chosen); T = [s for s in sentence if s not in classes.CLASS]
    met = {s: collections.Counter(n for i, f in F.items() if s in f["breaks"] for n in M[i] if n in cs) for s in T}
    predicted = {}
    for p in sorted((ROOT / "predictions").glob("FROZEN-*.jsonl"), key=lambda p: int(p.stem.split("-")[1])):
        for r in map(json.loads, open(p, encoding="utf-8")): predicted[r["name"]] = r["predicted"]
    rest = ["new/" + n for n in documents.DOCS if "new/" + n not in cs]; tests = collections.defaultdict(list); lists = {}
    for part, names_ in (("set", chosen), ("more", rest)):
        folder = ROOT / part; folder.mkdir(exist_ok=True); [p.unlink() for p in folder.glob("*.json*")]; rows, records = [], {"today": [], "frozen": []}
        for n in names_:
            raw = docs[n]; name, asks = (n[4:], list(documents.DOCS[n[4:]]["tests"])) if n.startswith("new/") else (OLD[n][0], OLD[n][1].split())
            for i, f in F.items():                                       # what only this document of the set notices belongs to it
                if part == "set" and n in M[i] and len(cs & set(M[i])) == 1: asks += [b for b in f["breaks"] if b not in asks]
            if part == "set": asks += [s for s in T if n in met[s] and len(met[s]) == 1 and s not in asks]
            (folder / (name + ".json")).write_bytes(raw); row = dict(name=name, source="new" if n.startswith("new/") else n, asks=asks, bytes=len(raw), document_sha256=hashlib.sha256(raw).hexdigest(), labels=n in ("new/canonical-is-K0", "new/hash-is-H0"), today={}, frozen={})
            for o in observe.OBSERVERS:
                got = observe.evaluator(ref, raw, o); short = observe.short(*got); short.pop("message", None); row["today"][o] = {**shape(*got), **short}
                new = (2, b"", "") if row["labels"] else (got[0], names.translate(raw, got[1]), got[2]); row["frozen"][o] = {**shape(*new), **({"ending": "document error"} if row["labels"] else short)}
                for k, v in (("today", got), ("frozen", new)):
                    if v[0] == 0: records[k].append([name, o, v[1].decode()])
            rows.append(row)
            if part == "set":
                for s in asks: tests[s].append(name)
                for s in T:
                    if n in met[s] and name not in tests[s]: tests[s].append(name)
        rows.sort(key=lambda r: r["name"]); (folder / "EXPECTED.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        for k, v in records.items():
            with open(folder / ("records-%s.jsonl.gz" % k), "wb") as f, gzip.GzipFile("", "wb", 9, f, 0) as g: g.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in sorted(v)).encode())
        with open(folder / "LIST.md", "w", encoding="utf-8") as f:
            f.write("# %s\n\nMade by tools/build_set.py; measured on the evaluator of today. W and C are paid; events counts the priced events, the last one included if it was refused or stopped; paid counts the committed ones. The sample is that of linked-exact: selected debit, then what is available. Where the observers differ in more than the sample, both are given. The digest is the start of the SHA-256 of the whole record; whole digests are in EXPECTED.jsonl.\n\n| Document | Sentences, the main one first | Bytes | Ending | Result | W | C | Events | Paid | Sample | Record today: ordinary, linked-exact | Under the decided rule |\n|---|---|--:|---|---|--:|--:|--:|--:|---|---|---|\n" % ("The set" if part == "set" else "More documents: single demands of sentences that the set tests at another place"))
            for r in rows:
                a, b = (r["today"][o] for o in observe.OBSERVERS); z, y = (r["frozen"][o] for o in observe.OBSERVERS); cell = lambda x: str(x).replace("|", "\\|")
                res = lambda x: "" if x.get("result") is None else cell(x["result"] if not isinstance(x["result"], dict) else ", ".join("%s %s" % (k, json.dumps(v, ensure_ascii=False)) for k, v in x["result"].items()))
                dig = lambda x, w: ", ".join(e["sha256"][:12] if e["sha256"] else "refused" for e in (x, w)) if x["sha256"] or w["sha256"] else "none"
                end = a["ending"] if a["ending"] == b["ending"] else "%s; linked-exact: %s" % (a["ending"], b["ending"])
                f.write("| [%s](%s.json) | %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s |\n" % (r["name"], r["name"].replace("@", "%40"), " ".join(r["asks"][:6]) + (" …" if len(r["asks"]) > 6 else ""), r["bytes"], end, res(a), a.get("W", ""), a.get("C", ""), a.get("events", ""), a.get("paid", ""), "%s, %s" % (b["selected"], b["available"]) if "selected" in b else "", dig(a, b), "document error" if r["labels"] else "the same" if (a["sha256"], b["sha256"]) == (z["sha256"], y["sha256"]) else dig(z, y)))
        lists[part] = rows; print(part, len(rows), "documents,", sum(r["bytes"] for r in rows), "bytes")
    text = dict(l.rstrip("\n").split("\t", 1) for l in open(ROOT / "rules/sentences.tsv", encoding="utf-8")); lost = [s for s in T if not tests[s]]
    with open(ROOT / "rules/RULES.md", "w", encoding="utf-8") as f:
        f.write("# The sentences of EDITION.md and the documents that test them\n\nMade by tools/build_set.py. L69.3 is the third sentence of line 69 of compiler/m2/editions/E3/EDITION.md (the file at commit 724fd4f). A document tests a sentence if it notices a planted fault that breaks it, or, marked *, if it was written for it and no fault could be planted. At most five documents are named. Where none is named, the reason stands there.\n\n%d sentences: %d tested, %d can't be tested by a document.\n\nThe reasons:\n\n%s\n| Sentence | Text | Tested by, or why not | Faults |\n|---|---|---|--:|\n" % (len(text), len(T), len(text) - len(T), "".join("- %s: %s (%d sentences)\n" % (k, v, sum(c == k for c in classes.CLASS.values())) for k, v in classes.WHY.items()) + "\n"))
        for s in sentence:
            n = sum(s in x["breaks"] for x in F.values()); t = tests[s]
            f.write("| %s | %s | %s | %s |\n" % (s, text[s].replace("|", "\\|") if len(text[s]) < 400 else text[s][:400].replace("|", "\\|") + " …", classes.CLASS[s] if s in classes.CLASS else (", ".join(t[:5]) + (" and %d more" % (len(t) - 5) if len(t) > 5 else "") + ("" if n else " *")), n or ""))
    for part in lists.values():
        for r in part:
            if r["name"] in predicted:
                p = predicted[r["name"]]; g = r["today"]["linked-exact"]
                if not r["labels"] and any(p[k] != g.get(k) for k in p): 
                    if documents.DOCS[r["name"]]["observer"] is None: print("prediction differs:", r["name"], p, g)
    print("sentences:", len(T), "to test, without a document:", lost)
if __name__ == "__main__": main()
