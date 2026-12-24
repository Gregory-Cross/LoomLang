"""The test set of edition 4 with the prices of a variant: same documents, same keys, new grants where a price decides, records by the second writer.
usage: setbuild.py TREE VARIANT"""
import csv, hashlib, json, lzma, sys
from collections import Counter
from multiprocessing import Pool
import os
S = os.environ["LOOM_WORKDIR"]          # holds second/writer (the folder second/writer of this delivery)
sys.path[:0] = [S+"/second/writer", os.path.dirname(os.path.abspath(__file__))]; sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
import facts, show, regrant; import writer as W
from pathlib import Path
tree, v = sys.argv[1:3]; T = Path(tree)/"compiler/m2/editions/E4/tests"; OBS = ("ordinary", "linked-exact"); CH = regrant.CH
rows = {r["name"]: r for r in csv.DictReader((T/"SET.tsv").open(encoding="utf-8", newline=""), delimiter="\t", quoting=csv.QUOTE_NONE)}
stored = {tuple(l.split("\t")[:2]): l.split("\t")[2:] for l in (T/"expected.tsv").read_text(encoding="utf-8").splitlines()[1:]}
oldkeys = {l.split("\t")[0]: l.split("\t")[1].split(" ") for l in (T/"KEYS.tsv").read_text(encoding="utf-8").splitlines()[1:]}
def said(key, i, L):
    try: return facts.fact(key, i, L, 0)
    except Exception: return "-"
def one(t):
    n = json.loads(t)["start"]; refused = stored[n, "ordinary"][0] == "2"
    if refused:                                          # nothing of a price is in a document that isn't run
        return n, t, None, {o: (2, "") for o in OBS}, None
    new = regrant.fit(t, v)
    def keys(t, var):
        try: return dict(show.show(t, CH(var)))
        except Exception as e: return {"!"+repr(e)[:80]: None}
    return n, new, (keys(t, "draft"), keys(new, v)), {o: W.write(new, o, CH(v))[:2] for o in OBS}, W.write(t, "ordinary", CH("draft"))[1]
if __name__ == "__main__":
    lines = (T/"starts.jsonl").read_bytes().decode().split("\n")[:-1]
    with Pool(4) as P: got = P.map(one, lines, 8)
    keys, small, table, exp, rec, full, moved, lost, gained = {}, set(), ["\t".join(rows[next(iter(rows))].keys())], ["name\tobserver\texit\tbytes\tsha256"], [], ["name\tkeys"], [], Counter(), Counter()
    head = list(rows[next(iter(rows))].keys())
    for (n, t, k, r, was), l in zip(got, lines):
        o = dict(rows[n]); have = set(oldkeys[n])
        if k:
            a, b = k; extra = have-set(a)                # forced keys, which show.py doesn't know
            now = have if have == {o["key"]} and o["key"][0] == "T" else {x for x in b} | extra
            lost.update(have-now); gained.update(now-have)
            if o["key"] not in now:
                cand = sorted((x for x in now-have if x[0] == o["key"][0]), key=lambda x: (not x.startswith(o["key"]), x)) or sorted(now); print("another key for", n, o["key"], "->", cand[0]); o["key"] = cand[0]
            L = [json.loads(x) for x in r["ordinary"][1].splitlines()]; oldL = [json.loads(x) for x in was.splitlines()]; key = o["key"]
            line = b.get(key); pre = "linked-exact: " if o["fact"].startswith("linked-exact: ") else ""
            if pre: L = [json.loads(x) for x in r["linked-exact"][1].splitlines()]; oldL = [json.loads(x) for x in W.write(l, "linked-exact", CH("draft"))[1].splitlines()]; line = None
            if key in extra:                             # the line that the old fact spoke of
                line = next((i for i in [None, *range(len(oldL))] if pre+said(key, i, oldL) == o["fact"]), "?")
                if line == "?": raise SystemExit(("fact not found again", n, key, o["fact"]))
            o["fact"] = pre+facts.fact(key, line, L, 0)
        else: now = have
        if t != l: moved.append((n, json.loads(l)["grant"]["W"], json.loads(t)["grant"]["W"]))
        o["keys"], o["sha256"] = str(len(now)), hashlib.sha256((t+"\n").encode()).hexdigest(); keys[n] = now
        if o["set"] == "small": small.add(n)
        table.append("\t".join(o[h] for h in head)); full.append(n+"\t"+" ".join(sorted(now)))
        for ob in OBS:
            b = r[ob][1].encode(); exp.append("%s\t%s\t%d\t%d\t%s" % (n, ob, r[ob][0], len(b), hashlib.sha256(b).hexdigest())); rec.append(json.dumps([n, ob, r[ob][1]], ensure_ascii=False))
    everything = set().union(*keys.values()); before = set(x for k in oldkeys.values() for x in k); cov = set().union(*(keys[n] for n in small))
    print(len(got), "documents;", len(everything), "keys, before", len(before), "; gone", sorted(before-everything), "; new", sorted(everything-before), "; not in the small set", sorted(everything-cov))
    print("other grants:", len(moved), moved[:80])
    w = lambda name, ls: (T/name).write_bytes(("\n".join(ls)+"\n").encode())
    w("SET.tsv", table); w("KEYS.tsv", full); w("expected.tsv", exp); w("starts.jsonl", [t for _, t, *_ in got])
    (T/"records.jsonl.xz").write_bytes(lzma.compress(("\n".join(rec)+"\n").encode(), preset=9 | lzma.PRESET_EXTREME))
    names = "KEYS.tsv README.md SET.tsv expected.tsv records.jsonl.xz run.py run_test.py starts.jsonl".split()
    (T/"SHA256SUMS").write_bytes("".join(hashlib.sha256((T/n).read_bytes()).hexdigest()+"  "+n+"\n" for n in names).encode())
