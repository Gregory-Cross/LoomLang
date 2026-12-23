"""300 of the agreeing pairs of 0305 at random, both sides built and run again.
python3 -B repeat_300.py REPO TOOLS REF NEW_FOLDER DOCS.jsonl LOGS SEED COUNT"""
import collections, concurrent.futures as cf, json, random, sys, time
from images import Side
def main():
    repo, tools, ref, folder, docs, logs, seed, count = sys.argv[1:]; t = time.time(); log = {}
    for f in ("normal-results--runs.jsonl", "normal-batch-results--runs.jsonl"):
        for l in open(logs + "/" + f): r = json.loads(l); log[r["n"], r["v"], r["o"]] = r
    text = {(n, v): json.loads(d) for n, v, d in map(json.loads, open(docs))}
    pairs = sorted(k for k, r in log.items() if r["classification"].startswith("agree") and k[:2] in text)
    drawn = random.Random(int(seed)).sample(pairs, int(count)); side = Side(repo, tools, ref, folder); programs = sorted({n for n, _, _ in drawn})
    def one(n):
        image = side.build("n%d" % n, text[n, "funded"]); rows = []
        for k in drawn:
            if k[0] != n: continue
            sort, same, got, _ = side.pair(image, text[k[:2]], k[2]); r = log[k]
            rows.append((sort, same, got[0] == r["native_hash"] == r["ref_hash"] and got[1] == r["bytes"][0], k))
        image.unlink(); return rows
    with cf.ThreadPoolExecutor(2) as pool: rows = [x for y in pool.map(one, programs) for x in y]
    print("agreeing pairs to draw from", len(pairs), "seed", seed, "drawn", len(rows), "programs", len(programs))
    for k, c in sorted(collections.Counter((s, "both sides equal" if a else "DIFFERENT", "digest and length as recorded" if b else "NOT AS RECORDED") for s, a, b, _ in rows).items()): print("%4d" % c, *k, sep="  ")
    print("variants", dict(sorted(collections.Counter(k[1] for *_, k in rows).items())), "observers", dict(collections.Counter(k[2] for *_, k in rows)))
    print("different", [k for _, a, b, k in rows if not (a and b)][:5], "seconds %.0f" % (time.time() - t))
main()
