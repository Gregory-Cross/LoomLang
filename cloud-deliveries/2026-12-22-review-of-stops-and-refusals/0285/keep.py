"""Which documents are worth keeping, and which are there already. python3 -B keep.py REPO REF FOLDER_OF_0285 OWN.jsonl KEEP.jsonl
Two documents are duplicates if the evaluator answers with the same measure:
  a document error: its text without names, numbers and places in lists; one report: cause, locus kind, extras' names, operation;
  a count: the sorted causes (as the author states them; the evaluator prints only their number); a run: none is dropped.
Compared with the reports of byte-cases.json and with the cases of compiler/m2/development/e3_offer.py (they are the repository's own)."""
import hashlib, json, re, sys
from collections import Counter
from common import *
repo, ref, folder, own, out_file = sys.argv[1:6]
def measure(got, causes=None):
    k, v = got
    if k in ("document", "screen"):
        v = v.removeprefix("program: "); v = re.sub(r"start document: (.*?) at byte \d+ \(.*\)$", r"\1", v)
        v = re.sub(r"/(program/definitions|pool|admissions|declarations)/\S*", lambda m: "/" + m.group(1), v); v = re.sub(r'"[^"]*"', lambda m: '"%s"' % ("" if m.group(0) == '""' else "." if "." in m.group(0) else "n"), v)
        v = re.sub(r"\b(in|at|site|local|parameter|member|definition|reference|name|unknown|root|roots?) [\w.⟨⟩(),]+(?= |$)", lambda m: m.group(0) if m.group(0).startswith(("missing", "at least")) or m.group(1) == "at" and m.group(0)[3:] == "position" else m.group(1) + " #", v)
        return "document: " + re.sub(r"\d+", "#", v)
    if k == "report":
        r = v["report"]; return "report: %s, %s, %s" % (r["cause"], r["locus"]["kind"], r.get("operation") or sorted(set(r) - {"category", "cause", "detail", "locus", "phase", "subject"}))
    if k == "count": return "count: " + (" + ".join(sorted(causes)) if causes else str(v))
    return "run"
have = {}
for r in json.load(open(repo + "/compiler/m2/editions/E3/byte-cases.json", encoding="utf-8"))["reports"]:
    raw = json.dumps(r["offer"], ensure_ascii=False, separators=(",", ":")).encode()
    c, o, e = evaluator(ref, raw, r["observer"]); assert o.decode() == r["expected_line"], r["expected_line"]
    have.setdefault(measure(answer(c, o, e)), "byte-cases.json")
sys.path[:0] = [repo + "/compiler/m2/development"]
import e3_offer
for name, d, observer, want in e3_offer.CASES:
    if want[0] != "enter": have.setdefault(measure(answer(*evaluator(ref, json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), observer))), "e3_offer.py")
kept, dropped, taken = [], Counter(), {}
say = lambda m: "a refusal text of its own" if m.startswith("document") else m
def consider(name, raw, observer, pointer, causes, why):
    got = answer(*evaluator(ref, raw, observer)); m = measure(got, causes)
    if m != "run":
        if have.get(m) == "byte-cases.json": dropped["in byte-cases.json"] += 1; return
        if m in taken: dropped["twice in the two lists"] += 1; return
        taken[m] = name
    j = json.loads(raw) if got[0] in ("report", "run", "count") else {}
    g = j.get("grant", {}); r = got[1] if got[0] == "run" else {}
    kept.append(dict(name=name, why=why(m), observer=observer, expected_exit=2 if got[0] in ("document", "count", "screen") else 0, ending=r.get("ending") or dict(document="document error", report="one report", count="count of %s" % got[1], screen="screen")[got[0]],
        result=r.get("result"), message=got[1] if got[0] in ("document", "screen") else None, report=got[1]["report"] if got[0] == "report" else None, W=g.get("W"), C=g.get("C"), paid=r.get("paid"), stop_place=None,
        also_in=have.get(m) if m != "run" else None, document=pointer, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw)))
for r in rows(folder):
    if r["name"] == "no-terminal-lf": dropped["not a document of the evaluator"] += 1; continue
    if r["name"] in ("ordered-declarations", "alias-catalogue-fields", "present-zero-grant", "unicode-normalization-distinct", "empty-tuple-construction", "never-reached-visit", "repeat-primitive-position"): dropped["a run like the frozen starts or gaps"] += 1; continue
    consider(r["name"], bytes.fromhex(r["bad_hex"]), r["observer"], r["at"] + " bad_hex", r["expected"][1] if r["expected"][0] == "multiple" else None, lambda m: say(m) if m != "run" else "admitted: " + (r["note"] or r["name"]))
for n, l in enumerate(open(own, encoding="utf-8"), 1):
    r = json.loads(l)
    if r["name"].startswith(("nine/", "tight/")): continue   # the nine alone are Report16 to Report24
    if r["want"][0] == "count": continue
    consider(r["name"], r["document"].encode(), r["observer"], "OWN.jsonl:%d document" % n, None, say)
stops = {}
with open(out_file, "w", encoding="utf-8") as f:
    for k in kept: f.write(json.dumps({a: b for a, b in k.items() if b is not None}, ensure_ascii=False, separators=(",", ":")) + "\n")
print("kept:", len(kept), dict(Counter(k["ending"].split(" of")[0].split(" construction")[0] for k in kept))); print("of these also in e3_offer.py by this measure:", sum(k["also_in"] == "e3_offer.py" for k in kept)); print("dropped:", dict(dropped))
print("kept, not in e3_offer.py:"); [print("  ", k["name"], "|", (k.get("message") or k["why"])[:140]) for k in kept if not k["also_in"]]
