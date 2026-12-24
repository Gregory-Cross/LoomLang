"""Every frozen record of editions 3 and 4: the mended tool gives the rows and the ending of the delivered one, both ways. Four processes.
usage: sets.py DELIVERED.py MENDED.py REPOSITORY"""
import collections, gzip, importlib.util, json, lzma, multiprocessing as mp, sys
O, N, R = sys.argv[1:]
def load(p, n): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old, new = load(O, "old"), load(N, "new"); E4, E3 = (f"{R}/compiler/m2/editions/{e}/tests/" for e in ("E4", "E3"))
def rec(t):
    for n, l in enumerate(t.split("\n")[:-1], 1): x = json.loads(l); x["#"] = n; yield x
def corpus():
    st = {}
    for l in open(E4 + "starts.jsonl", "rb"):
        try: x = json.loads(l); st[x["start"]] = x
        except ValueError: pass
    for l in lzma.open(E4 + "records.jsonl.xz", "rt", encoding="utf-8"):
        n, o, t = json.loads(l)
        if t: yield "E4", n, o, st[n], t
    for l in gzip.open(E3 + "records.jsonl.gz", "rt", encoding="utf-8"):
        n, o, t = json.loads(l)
        if t: yield "E3", n, o, json.load(open(E3 + f"documents/{n}.json", encoding="utf-8")), t
def one(j):
    e, n, o, s, t = j; out = []
    for last in ("keep", "go"):
        a, b = (m.Walk(s, rec(t), last=last).run() for m in (old, new)); out.append((e, b.ending.split(":")[0], (a.rows, a.ending) == (b.rows, b.ending)))
    return out
if __name__ == "__main__":
    with mp.Pool(4) as p: c = collections.Counter(x for r in p.imap_unordered(one, corpus(), 8) for x in r)
    for k, v in sorted(c.items()): print(*k[:2], "same" if k[2] else "DIFFERENT", v)
    sys.exit(not c or any(not k[2] for k in c))
