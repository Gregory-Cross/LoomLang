"""python3 missing.py CATALOGUE-FOLDER EVALUATOR OUT.json     what the catalogue's named documents never meet, and one more document for each rule and edition

A text of the reader counts as met if the evaluator says it to a named document (cases and supplement, every profile). OUT.json has the form of the catalogue's
supplement: for each rule of RULES-OWN.md and each edition in which no named document breaks it, one document of wrong_documents.py with the evaluator's answer."""
import json, os, re, sys
from collections import Counter
from pathlib import Path
os.environ.setdefault("LOOM_WORK", "/nowhere")
import compare, wrong_documents as docs
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "standing"))
import document_rules as rules
sys.argv[1:], (folder, evaluator, out) = [], sys.argv[1:4]
compare.rig.EVALUATOR = evaluator
C = json.loads((Path(folder) / "CATALOGUE-FINAL.json").read_text(encoding="utf-8"))
sys.argv = ["on_catalogue.py", str(Path(folder) / "CATALOGUE-FINAL.json"), "/dev/null"]
from on_catalogue import edited  # noqa: E402  mine, for the edits

RUNS = {}


def ask(data, key):
    if (data, key) not in RUNS:
        RUNS[data, key] = [compare.evaluator(data, key, o) for o in ("ordinary", "linked-exact")]
    return RUNS[data, key]


def key(data, fallback="CAT/case"):
    try:
        d = json.loads(data)
        k = d.get("fixture_key") or d["batch"] + "/" + d["start"]
        k += "/" + d["reading"] if type(d.get("reading")) is str else ""
        return k if "\0" not in k else fallback
    except Exception:  # noqa: BLE001  the catalogue's runner does the same
        return fallback


met = {1: Counter(), 2: Counter(), 3: Counter(), 0: Counter()}
ED = lambda p: {"b2-pair": 1, "b3-pair": 1, "b13-pair": 1, "a1-add-pair": 1, "a2-tuple-pair": 2, "a2-pair": 2, "a3a-pair": 3, "a3b-pair": 3}.get(p, 0)
for c in C["cases"] + C["supplement"]:
    if "raw_hex" in c:
        data, ed = bytes.fromhex(c["raw_hex"]), 3
        if c.get("length") not in (None, len(data)):
            continue
    else:
        good = C["good"][c["base"]]
        data, ed = docs.raw(edited(good, c)), ED(good["context"]["descriptors"]["profile"])
    for r in ask(data, c.get("key") or key(data)):
        if r[0]:
            met[ed][re.sub(r"\s+", " ", r[3])] += 1
texts = {t: rules.printed(t) for t in rules.refusals(rules.reading()) if not t.startswith("report: ")}
has = {ed: {t for t, p in texts.items() if any(p.search(m) for m in met[ed])} for ed in met}
everywhere = set().union(*has.values())
print("texts of the reader:", len(texts), "| met by a named document:", len(everywhere), "| by edition:", {k: len(v) for k, v in has.items()})
elsewhere = [s for v in rules.ELSEWHERE.values() for s in v]
print("met by none, although a document can:", json.dumps(sorted(t for t in texts if t not in everywhere and not any(t.startswith(s) for s in elsewhere)), indent=1))
added, seen = [], set()
for name in [n for n in docs.RIGHT if ":" not in n]:
    ed = docs.edition(name)
    for rule, what, d in docs.wrong(name):
        data = docs.raw(d)
        if rule == "right" or len(data) > 20000 or (rule, ed) in seen and not (rule == "T08" and "65" in what and ("65", ed) not in seen):
            continue
        k = compare.key_of(data, name)
        got = ask(data, k)
        said = [re.sub(r"\s+", " ", r[3]) for r in got if r[0]]
        new = {t for t, p in texts.items() if any(p.search(m) for m in said)}
        if not said or (new and new <= has[ed] and not (rule == "T08" and "65" in what)):
            continue
        seen.update([(rule, ed), ("65", ed) if "65" in what else (rule, ed)])
        kinds = ["TOOL" if r[0] else "PRE" if r[1] == "pre-entry" else "RUN" for r in got]
        added.append(dict(id=f"E{ed}-{rule}", base=None, why=what, raw_hex=data.hex(), key=k, expected=kinds, says=said[0][:160]))
Path(out).write_text(json.dumps(dict(good={}, good_control_expectations={}, cases=[], mutation_bases=[], supplement=added), ensure_ascii=False, separators=(",", ":")).replace('},{"id"', '},\n{"id"') + "\n", encoding="utf-8")
print("documents added:", len(added), Counter(a["id"][:2] for a in added))
