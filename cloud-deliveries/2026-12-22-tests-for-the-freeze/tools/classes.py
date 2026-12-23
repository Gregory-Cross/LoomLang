"""Which sentences of EDITION.md a start document can test, first judgement (before any fault or document was looked at).
A sentence not named here is TEST. The code says why the others can't be tested by a start document with an evaluator."""
WHY = {
 "WORD": "explains a word, a table head or how to read the page; it demands nothing of a run",
 "SOURCE": "names a source; what it demands is said by other sentences",
 "OTHER": "speaks of other editions, which this set doesn't run (the suites of run.py do)",
 "BOUND": "speaks of the descriptor file, which is bound outside the document; no start document holds it",
 "FRAME": "speaks of the image's frame, of its transport or of storage; the evaluator has none of these, and a document can't cause such a fault",
 "INSIDE": "orders steps inside one event that no canonical record shows; only a probe or the image's live record could",
 "GUARD": "asks for a check of the evaluator on itself; a sound evaluator never fails it, so no document can bring the case about",
 "JUDGE": "tells the reader of evidence what to bind or compare; it demands nothing of a run",
 "FILES": "speaks of named files of the edition; checked once by tools/facts.py, not by the set",
 "PAST": "historical text that another sentence replaces",
}
CLASS = {}
def put(code, ids):
    for x in ids.split():
        a, _, b = x.partition("-")
        if not b: CLASS[a] = code; continue
        line, n = a.split(".")
        for k in range(int(n), int(b) + 1): CLASS["%s.%d" % (line, k)] = code
put("WORD", "L3.1-3 L3.7-9 L7.5 L11.1 L13.3 L15.22 L15.23 L19.5 L53.6 L65.1 L65.2 L71.7 L75.6 L110.1 L122.13 L128.2")
put("SOURCE", "L7.1-3 L19.1 L19.2 L53.1 L55.1 L59.1 L71.1 L75.1 L110.9")
put("OTHER", "L7.4 L7.6 L100.2 L100.3 L112.7")
put("BOUND", "L9.1-3 L9.5 L9.6 L9.11 L11.26")
put("FRAME", "L11.2-6 L11.24 L55.3 L67.8-10")
put("INSIDE", "L3.6 L13.10 L13.11 L49.6 L49.7 L51.7 L55.2 L55.4 L55.5 L55.7 L55.8 L67.6 L69.9 L69.10 L71.3 L71.6 L122.12")
put("GUARD", "L55.6 L65.10-12 L69.7")
put("JUDGE", "L11.9 L53.9 L116.1 L128.1 L128.4-9 L128.11 L128.12 L132.1-17")
put("FILES", "L134.1-8 L136.1-15 L140.1-7")
put("PAST", "L61.1 L63.1 L63.3 L63.4")
