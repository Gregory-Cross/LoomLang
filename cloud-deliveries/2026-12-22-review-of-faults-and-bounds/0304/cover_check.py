"""cover_check.py DELIVERY : own check of the cover and of its lower bound from FINAL-MEASURED-MATRIX.tsv; then plants faults into the claims, which must be rejected."""
import csv, json, sys
from collections import Counter
D = sys.argv[1]
rows = list(csv.reader(open(D+"/FINAL-MEASURED-MATRIX.tsv"), delimiter="\t")); docs = rows[0][1:]
assert len(set(docs)) == len(docs) and len({r[0] for r in rows[1:]}) == len(rows) - 1
codes = Counter(c for r in rows[1:] for c in "".join(r[1:]))
det = {r[0]: {d for d, c in zip(docs, r[1:]) if set(c) & set("PRDEF")} for r in rows[1:]}
chosen = json.load(open(D+"/CHOSEN.json"))["selected"]; low = json.load(open(D+"/COVER-LOWER-BOUND.json"))["pairwise_disjoint_mutants"]
def cover(ch): return {m for m in det if det[m] & set(ch)}
def bound(ids): return len(ids) == len(set(ids)) and all(det[m] for m in ids) and all(not det[a] & det[b] for i, a in enumerate(ids) for b in ids[:i])
print(len(det), "faults,", len(docs), "documents, observer cells", dict(codes))
print("noticed by all", sum(1 for m in det if det[m]), "; by the chosen", len(chosen), ":", len(cover(chosen)), "; survivors", sorted(m for m in det if not det[m]))
ids = [x["id"] for x in low]
print("lower bound holds:", bound(ids), len(ids), "; listed detector sets equal mine:", all(set(x["all_detectors"]) == det[x["id"]] for x in low),
      "; of these faults with one noticing document only:", sum(len(det[m]) == 1 for m in ids))
full = len(cover(docs))
print("planted: every 51 of the 52 fail to cover:", all(len(cover([c for c in chosen if c != x])) < full for x in chosen),
      "; repeated fault rejected:", not bound(ids + ids[:1]), "; any 53rd fault rejected:", not any(bound(ids + [m]) for m in det if m not in ids))
e3 = [d for d in docs if d.startswith("E3-")]; miss = [m for m in det if det[m] and not det[m] & set(e3)]
print("edition 3's", len(e3), "notice", len(cover(e3)), "; missed by it and noticed by the chosen:", len(miss), "; documents of the chosen that notice one of those:", len({d for m in miss for d in det[m]} & set(chosen)))
left, pick = set(miss), []
while left:
    b = max(sorted(chosen), key=lambda d: sum(d in det[m] for m in left)); pick.append(b); left -= {m for m in left if b in det[m]}
print("greedy choice from the chosen that with edition 3's own set notices all", full, ":", len(pick), " ".join(sorted(pick)))
low2 = []
for m in sorted(miss, key=lambda m: len(det[m])):
    if all(not det[m] & det[k] for k in low2): low2.append(m)
print("at least", len(low2), "documents are needed beside edition 3's own (pairwise disjoint faults)")
