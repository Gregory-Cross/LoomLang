"""python3 refusals.py MUTANTS.jsonl MUTANTS-OF-THE-REPAIRED-COPY.jsonl    the table of results/refusals.txt"""
import collections, json, sys
R, F = [[json.loads(x) for x in open(p)] for p in sys.argv[1:3]]
table = collections.defaultdict(collections.Counter)
for r in R:
    table[r["kind"]][r["answer"].split(":")[0]] += 1
why = lambda rows: dict(collections.Counter("F1" if "Admission shape" in r["why"] else "the limit of frames" if "limit of frames" in r["why"] else r["why"] for r in rows if r["answer"] == "DIFFERENCE"))
print(len(R), "starts of edition 3 with a change (tools/mutants.py): kind of change | answers of evaluator and compiler")
for k, v in sorted(table.items()):
    print(k, "|", ", ".join(f"{a} {n}" for a, n in v.most_common()))
print("\ntotals", dict(collections.Counter(r["answer"] for r in R)), "\nthe differences are", why(R))
print("causes of the reports", dict(collections.Counter(r["cause"] for r in R if r["cause"])))
print("against the copy with both repairs:", len(F), "starts,", dict(collections.Counter(r["answer"] for r in F)), "\nthe differences are", why(F))
