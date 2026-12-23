"""python3 check.py [FOLDER OF A SET]    Is the set whole? Records are written anew and compared, each document shows the key for which it is here,
and the small set shows every key that the large one shows. With --keys FILE it writes the keys of each document."""
import hashlib, json, lzma, os, sys
from multiprocessing import Pool
from writer import write, CHOICES
from show import show
from sentences import sentence
args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] != "--keys"]; HERE = os.path.dirname(os.path.abspath(__file__))
SET = args[0] if args else os.path.join(os.path.dirname(HERE), "set"); CH = json.load(open(os.path.join(SET, "choices.json"))) if os.path.exists(os.path.join(SET, "choices.json")) else CHOICES
def one(d): return json.loads(d)["start"], sorted(show(d, CH)), {o: write(d, o, CH)[:2] for o in ("ordinary", "linked-exact")}
if __name__ == "__main__":
    lines = open(os.path.join(SET, "starts.jsonl"), encoding="utf-8").read().splitlines(); bad = []
    rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(SET, "SET.tsv"), encoding="utf-8")][1:]
    exp = {tuple(l.split("\t")[:2]): l.rstrip("\n").split("\t")[2:] for l in open(os.path.join(SET, "expected.tsv"), encoding="utf-8")}
    rec = {(n, o): t for n, o, t in map(json.loads, lzma.open(os.path.join(SET, "records.jsonl.xz"), "rt", encoding="utf-8"))}
    with Pool() as p: got = p.map(one, lines, 8)
    keys = {n: set(k) for n, k, _ in got}
    if [r[0] for r in rows] != [n for n, _, _ in got] or len(set(keys)) != len(rows) or len(rec) != 2 * len(rows) or len(exp) != 2 * len(rows) + 1: bad.append("the files don't hold the same documents")
    for n, _, a in got:
        for o, (x, t) in a.items():
            b = t.encode()
            if rec[n, o] != t or exp[n, o] != [str(x), str(len(b)), hashlib.sha256(b).hexdigest()]: bad.append(f"{n} {o}: another record")
    for r in rows:
        if r[3] not in keys[r[0]]: bad.append(f"{r[0]} doesn't show {r[3]}")
        if list(sentence(r[3])) != r[4:6]: bad.append(f"{r[0]}: another sentence")
    large = set().union(*keys.values()); small = set().union(*(keys[r[0]] for r in rows if r[1] == "small"))
    if large != small: bad.append(f"the small set doesn't show {sorted(large - small)}")
    if "--keys" in sys.argv: json.dump({n: sorted(k) for n, k in keys.items()}, open(sys.argv[sys.argv.index("--keys") + 1], "w"))
    print(len(rows), "documents,", sum(r[1] == "small" for r in rows), "small,", len(large), "keys;", "; ".join(bad[:8]) or "all is as it should be"); sys.exit(bool(bad))
