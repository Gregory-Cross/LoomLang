"""The 434 documents of the sealed set, both observers, against the stored records: ending, result, amounts paid, sample, report, and
for a refusal its kind, the number of grounds and the byte with its place.

  python3 -I -B stored.py TESTS_FOLDER [--plant]    LOOM_RUST names the program. --plant falsifies the program's answers and counts what is noticed.
"""
import collections, concurrent.futures as cf, gzip, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c

folder = sys.argv[1]
rows = [json.loads(x) for x in open(folder + "/expected.jsonl", encoding="utf-8").read().split("\n") if x]
records = {}
for x in gzip.open(folder + "/records.jsonl.gz", "rt", encoding="utf-8", newline="\n").read().split("\n"):
    if x:
        n, o, r = json.loads(x)
        records[n, o] = r
texts = {r["name"]: open("%s/documents/%s.json" % (folder, r["name"]), "rb").read()[:-1] for r in rows}
jobs = [(r["name"], o) for r in rows for o in ("ordinary", "linked-exact")]
with cf.ThreadPoolExecutor(4) as pool:
    got = dict(zip(jobs, pool.map(lambda j: c.rust(texts[j[0]], j[1]), jobs)))

KIND = {"result": "return", "failure": "failure", "work": "cut work", "construction": "cut construction", "interrupted": "stop"}


def due(r, o):
    a = r["answers"][o]
    if a["exit"] == 0:
        text = records[r["name"], o]
        assert hashlib.sha256(text.encode()).hexdigest() == a["sha256"], r["name"]
        x = c.read_record(text)
    else:
        x = c.read_words(a.get("words_on_main", a["words"]))
    kind = x[0] if x[0] == "report" else KIND[x[1]] if x[0] == "run" else {"operand": "analysis as operand", "grounds": "%s grounds" % (x[2],)}.get(x[1], "document error")
    assert a["ending"].startswith(kind) if kind == "stop" else a["ending"] == kind, (r["name"], a["ending"], kind)
    return x


wanted = {(r["name"], o): due(r, o) for r in rows for o in ("ordinary", "linked-exact")}


def compare(got):
    # the reference says "walk" in its words only sometimes; both kinds are document errors on the page
    same = lambda x: ("refused", "document", None) if x[:2] == ("refused", "walk") else x
    return [j for j in jobs if json.dumps(same(got[j])) != json.dumps(same(wanted[j]))]


bad = compare(got)
by = collections.Counter(r["answers"][o]["ending"] for r in rows for o in ("ordinary", "linked-exact"))
print("documents %d, runs %d, endings %s" % (len(rows), len(jobs), dict(by.most_common())))
print("reader refusals with byte and place:", sum(w[:2] == ("refused", "reader") for w in wanted.values()))
print("differences:", len(bad))
for j in bad:
    print(" ", j, "\n    here", str(got[j])[:300], "\n    due ", str(wanted[j])[:300])
if "--plant" in sys.argv:
    def one(change, takes):
        n = 0
        for j in jobs:
            if takes(got[j]):
                n += 1
                if compare({**got, j: change(got[j])}) != [j]:
                    return "NOT NOTICED at %s" % (j,)
        return "noticed in all %d runs" % n
    run = lambda x: x[0] == "run"
    put = lambda i, f: lambda x: x[:i] + (f(x[i]),) + x[i + 1:]
    print("one work more:        ", one(put(2, lambda v: v + 1), run))
    print("one construction more:", one(put(3, lambda v: v + 1), run))
    print("another end:          ", one(put(1, lambda v: "work" if v != "work" else "construction"), run))
    print("another result:       ", one(put(4, lambda v: v + 1 if type(v) is int else v + " "), lambda x: run(x) and x[1] == "result"))
    print("another debit:        ", one(put(5, lambda s: ([s[0][0] + 1, s[0][1]], s[1])), lambda x: run(x) and x[5]))
    print("another cause:        ", one(put(1, lambda r: {**r, "cause": "x"}), lambda x: x[0] == "report"))
    print("one ground more:      ", one(put(2, lambda v: v + 1), lambda x: x[:2] == ("refused", "grounds")))
    print("the next byte:        ", one(put(2, lambda v: (v[0] + 1, v[1])), lambda x: x[:2] == ("refused", "reader")))
    print("run instead of refuse:", one(lambda x: ("run", "result", 2, 0, 1, None), lambda x: x[0] == "refused"))
sys.exit(1 if bad else 0)
