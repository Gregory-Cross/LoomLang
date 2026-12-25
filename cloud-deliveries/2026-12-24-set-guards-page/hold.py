#!/usr/bin/env python3
"""Hold ev.py against the whole set of edition 4: python3 hold.py FOLDER-OF-THE-SET"""
import json, lzma, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ev
def load(folder):
    docs = [l + b"\n" for l in open(os.path.join(folder, "starts.jsonl"), "rb").read().split(b"\n")[:-1]]
    names = [l.split("\t")[0] for l in open(os.path.join(folder, "SET.tsv"), encoding="utf-8").read().split("\n")[1:-1]]
    exits = {tuple(l.split("\t")[:2]): int(l.split("\t")[2]) for l in open(os.path.join(folder, "expected.tsv"), encoding="utf-8").read().split("\n")[1:-1]}
    rec = {}
    for l in lzma.open(os.path.join(folder, "records.jsonl.xz")).read().split(b"\n")[:-1]: n, o, t = json.loads(l); rec[n, o] = t
    return docs, names, exits, rec
if __name__ == "__main__":
    docs, names, exits, rec = load(sys.argv[1]); t0 = time.time(); bad = 0
    for raw in docs:
        n = json.loads(raw)["start"]
        for o in ("ordinary", "linked-exact"):
            try: code, out = ev.record(raw, o)
            except Exception as e: code, out = 1, repr(e)
            want = rec[n, o]
            if code != exits[n, o] or (code == 0 and out != want) :
                bad += 1
                if bad <= 12:
                    a, b = (out or "").split("\n"), want.split("\n"); i = next((i for i, (p, q) in enumerate(zip(a, b)) if p != q), min(len(a), len(b)))
                    p, q = (a + [""] * 9999)[i], (b + [""] * 9999)[i]; j = next((j for j, (r, s) in enumerate(zip(p, q)) if r != s), 0)
                    print(n, o, "exit", code, exits[n, o], "line", i, "\n  mine", p[max(0, j - 80):j + 120], "\n  want", q[max(0, j - 80):j + 120])
    print(f"{2 * len(docs)} runs of {len(docs)} starts, {bad} differ, {time.time() - t0:.1f} s, {sum(map(len, rec.values())) / 1e6:.1f} MB")
    sys.exit(bool(bad))
