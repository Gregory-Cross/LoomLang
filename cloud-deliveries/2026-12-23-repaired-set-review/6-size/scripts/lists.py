"""lists.py S WORK OUT : the proposed lists (core, keep, may go) and the table with one row per document."""
import collections, gzip, json, sys
from pathlib import Path
S, W, OUT = map(Path, sys.argv[1:4]); T = S/"placed/E3/tests"
def rows(p): return [json.loads(l) for l in open(p, encoding="utf-8")]
E = rows(T/"expected.jsonl"); names = [r["name"] for r in E]; exp = {r["name"]: r for r in E}; pd = json.load(open(W/"per-document.json")); num = json.load(open(W/"numbers.json")); small = json.load(open(OUT/"small-set.json"))
M = rows(W/"evaluators.jsonl")+rows(W/"compileds.jsonl"); F = [frozenset(r["seen"]) for r in M if r["seen"]]
P = [(x["key"], x["title"], frozenset(x["seen"])) for f in ("probe.jsonl", "probe2.jsonl", "probe3.jsonl") for x in rows(W/f) if x["seen"]]
SEN = [frozenset(set(s.get("tests", ()))|set(s.get("written", ()))) for s in rows(T/"sentences.jsonl") if s.get("tests") or s.get("written")]
comp = json.load(open(T/"compiled.json"))["not_run"]
MAYGO = {   # by hand, each with its reason; the checks below hold the list to the facts
 "a-none-from-a-bare-none-names-its-own-analysis": "its analysis of a bare none stands in the other documents on a bare none",
 "a-refused-call-with-rules-tries-none": "a-refused-call-with-rules-inside-two-subjects shows the same and more",
 "a-rejected-head-leaves-no-binding": "four-heads-fail-and-a-self-call-starts-at-the-first-again and the failures with rejected heads show it",
 "an-unmapped-number-runs-else": "other analyses take the else too",
 "cut-of-construction-gives-the-work-back": "the other cuts of construction give the work back too",
 "names-of-a-length-the-document-has": "a-tuple-dies-with-the-get-or-length-that-takes-it and several others show the names of lengths",
 "names-of-formed-values-in-analysis-and-rules": "large, and six-fields-over-analyses-rules-and-compare shows it",
 "operand-in-the-first-rule-of-variables-is-an-analysis": "the-screen-passes-a-head-that-is-partly-a-variable sees all its faults, and the-screen-ends-after-the-first-head-of-variables holds the other side",
 "selected-site-name-in-two-definitions": "the-selection-names-a-definition-too shows it in a smaller document",
}
KEEP = {    # loses nothing singly, but stays
 "a-call-has-no-argument-too-many": "the plain document beside one on an order of two errors", "a-literal-names-an-entry": "the plain document beside one on an order of two errors",
 "report-head-arity": "the readable report beside seven-grounds-in-heads, which sees it only by a number", "reader-64-open-containers": "the control on the accepted side of the bound",
 "equal-tuples-in-the-pool-are-refused": "one document for each kind of equal value", "a-formed-case-shares-no-name": "the plain document for the decided rule for names on a formed case",
 "prices-of-length": "a row of the price table", "cut-of-construction-in-a-case": "a place of the table of cuts", "cut-of-work-at-a-local": "a place of the table of cuts", "cut-of-work-in-sub-smaller": "the case a<b of the widths of sub",
 "stop-commit-at-call": "a place of the table of stops", "stop-commit-at-local": "a place of the table of stops", "stop-hold-at-a-compare": "a place of the table of stops",
 "the-selection-names-a-definition-too": "the smaller of two documents on the selected definition", "a-case-over-the-empty-tuple-of-the-document": "small, and stands in every smallest set here",
}
psole = collections.defaultdict(list)
for k, t, s in P:
    if len(s) == 1: psole[next(iter(s))].append(k)
lose = [n for n in names if not pd["alone"]["any"].get(n) and not pd["salone"].get(n)]
left = [n for n in lose if n not in MAYGO and n not in KEEP and not psole[n]]
assert not left, left
assert all(n in lose and not psole[n] for n in MAYGO), [n for n in MAYGO if n not in lose or psole[n]]
rest = set(names) - set(MAYGO); lost = sum(not f & rest for f in F), sum(not s & rest for s in SEN), sum(not s & rest for *_, s in P)
print("without the", len(MAYGO), "that may go: faults, sentences, probes lost:", lost)
# core: the greedy order by faults, until a document adds fewer than `least` of them; then one document (the one with most faults) for each kind of ending that is still missing
def gain_order(F):
    left, out = list(F), []
    while left:
        c = collections.Counter(n for f in left for n in f); b = max(c, key=lambda n: (c[n], -pd["size"][n], n)); out.append((b, c[b])); left = [f for f in left if b not in f]
    return out
order = gain_order(F); least = 4; core = [n for n, g in order if g >= least]
kind = lambda n: {exp[n]["decided"][o]["ending"] for o in ("ordinary", "linked-exact")}
kinds = collections.defaultdict(list)
for n in names:
    for k in kind(n): kinds[k].append(n)
added = []
for k in sorted(kinds):
    if not any(k in kind(n) for n in core): b = max(kinds[k], key=lambda n: (pd["sees"]["any"].get(n, 0), -pd["size"][n])); core.append(b); added.append((k, b))
print("core", len(core), "added for an ending", added, "faults seen by core: %d of %d" % (sum(bool(f & set(core)) for f in F), len(F)), "sentences: %d of %d" % (sum(bool(f & set(core)) for f in SEN), len(SEN)), "kinds of ending", len(kinds))
rank = {n: i for i, (n, _) in enumerate(order, 1)}
def group(n):
    w = exp[n]["decided"]["ordinary"].get("words", ""); e = exp[n]["decided"]["ordinary"]["ending"]; raw = (T/"documents"/(n+".json")).read_bytes()
    try: d = json.loads(raw)
    except ValueError: return "1 bytes of the document"
    if "start document" in w or n.startswith("reader-") or "white-space" in n: return "1 bytes of the document"
    if e == "document error": return "2 document errors"
    if "grounds" in e: return "3 grounds and reports"
    if e == "report": return "3 grounds and reports"
    if e.startswith("analysis as"): return "4 screen for operands"
    if e.startswith("cut"): return "6 cuts"
    if e.startswith("stop"): return "7 stops"
    t = json.dumps(d["program"]); an, ru = '"case_of"' in t, '"rules"' in t
    return "9 runs with rules" if ru else "8 runs with analysis" if an else "5 plain runs"
G = {n: group(n) for n in names}
place = {n: "core" if n in core else "may go" if n in MAYGO else "keep" for n in names}
def why(n):
    a, b, p = pd["alone"]["any"].get(n, 0), pd["salone"].get(n, 0), psole[n]; w = []
    if n in MAYGO: return MAYGO[n]
    if a: w.append("only test of %d known fault%s" % (a, "s"*(a > 1)))
    if b: w.append("only test of %d sentence%s" % (b, "s"*(b > 1)))
    if p: w.append("only one to see probe "+", ".join(p))
    if n in KEEP: w.append(KEEP[n])
    return "; ".join(w)
Fs = [set(f) for f in F]
def near(n):
    c = collections.Counter(m for f in Fs if n in f for m in f if m != n); s = pd["sees"]["any"].get(n, 0)
    if not c: return ""
    m, k = max(c.items(), key=lambda x: (x[1], -pd["size"][x[0]], x[0])); return "%s %d/%d" % (m, k, s)
cs = {k[0:3].strip(": "): set(v["names"]) for k, v in small.items() if "names" in v}
side = {x: collections.Counter(n for r in M if r["side"] == x for n in r["seen"]) for x in ("evaluator", "compiled")}
with open(OUT/"documents.tsv", "w", encoding="utf-8") as g:
    g.write("\t".join("name place group order ending bytes lines record_lines evaluator_faults compiled_faults only_test_of_faults only_test_of_faults_by_exit_or_record sentences only_test_of_sentences in_a in_b in_c-a in_c-b compiled_runs_it nearest_document_sees_of_its_faults reason".split())+"\n")
    for n in names:
        e = exp[n]["decided"]; e = e["ordinary"]["ending"] if len(kind(n)) == 1 else e["ordinary"]["ending"]+" / "+e["linked-exact"]["ending"]
        g.write("\t".join(map(str, [n, place[n], G[n], rank.get(n, ""), e, pd["size"][n], pd["pretty"][n], pd["rec"].get(n, 0), side["evaluator"][n], side["compiled"][n], pd["alone"]["any"].get(n, 0), pd["alone"]["record"].get(n, 0), pd["insent"].get(n, 0), pd["salone"].get(n, 0), int(n in cs["a"]), int(n in cs["b"]), int(n in cs["c-a"]), int(n in cs["c-b"]), int(n not in comp), near(n), why(n)]))+"\n")
def cost(x): return "%d documents, %d bytes, %d lines when written out, %d lines and %d bytes of records" % (len(x), sum(pd["size"][n] for n in x), sum(pd["pretty"][n] for n in x), sum(pd["rec"].get(n, 0) for n in x), sum(pd["recb"].get(n, 0) for n in x))
for k in ("core", "keep", "may go"): print(k, cost([n for n in names if place[n] == k]))
print("may go in core?", set(core) & set(MAYGO)); print(collections.Counter(G.values()))
json.dump(dict(core=core, may_go=MAYGO, order=[n for n, _ in order]+sorted(set(names)-{n for n, _ in order}), keep=[n for n in names if place[n] == "keep"]), open(OUT/"proposed-lists.json", "w"), indent=1)
h = rows(W/"held-e.jsonl")+rows(W/"held-c.jsonl"); print("core misses of the thirty:", [x["key"] for x in h if not set(x["seen"]) & set(core)])
for n in MAYGO: print(n, pd["size"][n], near(n), "in", [k for k in cs if n in cs[k]], "compiled runs it" if n not in comp else "NOT RUN compiled")
for i in (10, 20, 30, 40, 50, 75, 100, 150, 200, 247): x = {n for n, _ in order[:i]}; print(i, "%.1f %%" % (100*sum(bool(f & x) for f in F)/len(F)), end="; ")
import statistics; print("\nmedian bytes", statistics.median(pd["size"].values()), "largest", max(pd["size"].values()))
