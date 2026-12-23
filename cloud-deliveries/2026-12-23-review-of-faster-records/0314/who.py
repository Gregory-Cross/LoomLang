"""python3 -B who.py S x : which bank sees which of the 150 keys (from marks.json, one run of every document with all marks, and t2marks.jsonl)."""
from banks import *
b = banks(); M = json.loads((S / "marks.json").read_text()); d, F, c = author(); K = [i for i in F if i[0] == "K"]; see = {}
for k in b:
    see[k] = {}
    for n, t in b[k].items():
        for i in {x for v in M.get(hashlib.sha256(t).hexdigest(), {}).values() for x in v}: see[k].setdefault(i, []).append(n)
for l in open(S / "t2marks.jsonl"): r = json.loads(l); see["T2 " + r["check"]] = {k: [r["first"][k], n] for k, n in r["keys"].items()}
T2 = [k for k in see if k.startswith("T2")]; un = lambda *ks: set().union(*(see[k] for k in ks)); E3 = un("T1", "T3a", "T3b", "T3c", "A17")
print("keys seen:", {k: len(v) for k, v in see.items()}, "T2 together:", len(un(*T2)) if T2 else 0); miss = [i for i in K if i not in see["T1"]]
print("T1 misses", len(miss))
for i in miss: print(" ", i, F[i]["old"], "in", F[i]["function"], {k: see[k][i][:3] for k in see if k != "T1" and i in see[k]})
for name, ks in (("T1+T2", ["T1", *T2]), ("T1+132", ["T1", "T3b"]), ("T1+T2+52+132", ["T1", *T2, "T3a", "T3b"]), ("132 alone", ["T3b"]), ("T2 alone", T2)): print(name, "misses of the", len(E3), "keys of the author's 274:", " ".join(sorted(E3 - un(*ks))) or "none")
print("no document of any bank of edition 3 shows:", " ".join(sorted(set(K) - E3)))
