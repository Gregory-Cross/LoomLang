"""usage: measure.py SET      sizes, what a reader must read, names against endings, labels inside, documents per sentence"""
import collections, gzip, json, sys
from pathlib import Path
H = Path(sys.argv[1])
rows = lambda b: [json.loads(l) for l in b.decode().split("\n") if l]
E = rows((H / "expected.jsonl").read_bytes()); S = rows((H / "sentences.jsonl").read_bytes())
rec = {(n, o): t for n, o, t in rows(gzip.decompress((H / "records-decided.jsonl.gz").read_bytes()))}
old = {(n, o): t for n, o, t in rows(gzip.decompress((H / "records-today.jsonl.gz").read_bytes()))}
size = [(H / "documents" / (r["name"] + ".json")).stat().st_size for r in E]
q = lambda v: "n %d, middle %d, largest %d, sum %d" % (len(v), sorted(v)[len(v) // 2], max(v), sum(v))
print("document bytes:", q(size))
for o in ("ordinary", "linked-exact"):
    t = {n: x for (n, p), x in rec.items() if p == o}
    print(o, "record bytes:", q([len(x.encode()) for x in t.values()]), "| lines:", q([x.count("\n") for x in t.values()]))
same = kept = whole = diff_lines = 0
context = 0
for (n, o), t in rec.items():
    for l in t.split("\n"):
        if l:
            d = json.loads(l); whole += len(l); 
            context += len(json.dumps(d.get("start_context", ""), separators=(",", ":"), ensure_ascii=False))
    if o == "ordinary" and (n, "linked-exact") in rec:
        a, b = t.replace('"observer":"ordinary"', "OBS").split("\n"), rec[n, "linked-exact"].replace('"observer":"linked-exact"', "OBS").split("\n")
        k = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b)); diff_lines += k; same += k <= 1
print("bytes of all records %d, of them start_context %d (%.0f %%)" % (whole, context, 100 * context / whole))
print("lines in which linked-exact differs from ordinary by more than the observer's name: %d; documents with at most one such line: %d" % (diff_lines, same))
print("runs with equal records under decided and today: %d of %d" % (sum(rec[k] == old.get(k) for k in rec), len(rec)))
tests = collections.Counter(n for s in S for n in s.get("tests", ()))
print("sentences per document:", q(list(tests.values())), "| not named, only counted (and_more):", sum(s.get("and_more", 0) for s in S), "in", sum("and_more" in s for s in S), "sentences")
inside = collections.Counter()
for r in E:
    try: d = json.loads((H / "documents" / (r["name"] + ".json")).read_bytes())
    except ValueError: print("not read by json:", r["name"]); continue
    inside["same" if d.get("start") == r["name"] else "B/S" if (d.get("batch"), d.get("start")) == ("B", "S") else "another label"] += 1
    if r["name"].startswith("compare-") and r["name"].split("-")[1].isdigit():
        a, b = [v if isinstance(v, int) else sum(int(c) << i for i, c in enumerate(v[2])) for v in d["pool"].values() if isinstance(v, int) or v[0] == "natural"][:2]
        print(r["name"], "| digits", a.bit_length(), b.bit_length(), "| highest digit that differs, counted from 0:", (a ^ b).bit_length() - 1)
    word = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "seven": 7}
    p, ends = r["name"].split("-"), {r["decided"][o]["ending"] for o in ("ordinary", "linked-exact")}
    if len(p) > 1 and p[1] == "grounds" and ends != {"%d grounds" % word[p[0]]}: print("the name says otherwise:", r["name"], ends)
    if p[0] == "report" and "report" not in ends: print("the name says otherwise:", r["name"], ends)
print("label inside:", dict(inside))
print("bytes of one row of expected.jsonl:", q([len(json.dumps(r)) for r in E]))
