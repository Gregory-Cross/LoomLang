"""Tables from faults.py and cover.py. python3 -B tables.py SCRATCH RESULT_DIR BANK_DIR
Groups: bank 1,315 · kept 1,122 · quick 138 · dropped 193 · own = the own files (954 documents of edition 3 and the 51 of B8 that stand whole in compiler/m2 and
reference/ocaml, without three whose records exceed 20 MB). A fault is found by a group if one of its documents shows it."""
import glob, json, sys
from collections import Counter, defaultdict
import faults
S, RES, BANK = sys.argv[1:4]
K = json.load(open(S + "/kills.json")); C = json.load(open(S + "/cover.json"))
keep = [json.loads(l) for f in sorted(glob.glob(RES + "/KEEP-*.jsonl")) for l in open(f)]
bank = {n for n in C if n.startswith("bank/")}; kept = {"bank/" + k["id"] for k in keep}; quick = {"bank/" + e["id"] for e in json.load(open(RES + "/QUICK-SUITE.json"))["entries"]}
own = set(C) - bank; G = {"bank": bank, "kept": kept, "quick": quick, "dropped": bank - kept, "own": own}
print({k: len(v) for k, v in G.items()})
print("\nFAULTS: documents that show it, visibly / in the record"); print("%-4s %-52s %s" % ("", "", " ".join("%-11s" % g for g in G)))
found = {g: [set(), set()] for g in G}
for f in faults.F:
    if f not in K: print(f, "NOT RUN"); continue
    v, r = map(set, K[f]); row = []
    for g, D in G.items():
        a, b = len(v & D), len(r & D); row.append("%d/%d" % (a, b)); found[g][0] |= {f} if a else set(); found[g][1] |= {f} if b else set()
    print("%-4s %-52s %s" % (f, faults.F[f][0], " ".join("%-11s" % x for x in row)))
print("found of", len(K), {g: "%d visibly, %d in the record" % (len(a), len(b)) for g, (a, b) in found.items()})
for a, b in (("bank", "kept"), ("kept", "quick"), ("quick", "own"), ("bank", "own"), ("own", "bank")):
    print("found by %s, not by %s: visibly %s, in the record %s" % (a, b, sorted(found[a][0] - found[b][0]), sorted(found[a][1] - found[b][1])))
P = {g: set().union(*(C[n][0] for n in D)) for g, D in G.items()}; T = {g: set().union(*(C[n][1] for n in D)) for g, D in G.items()}
for title, X in (("POINTS of the evaluator reached", P), ("FEATURES", T)):
    print("\n" + title, {g: len(x) for g, x in X.items()}, "bank not own", len(X["bank"] - X["own"]), "own not bank", len(X["own"] - X["bank"]), "bank not kept", len(X["bank"] - X["kept"]), "kept not quick", len(X["kept"] - X["quick"]))
print("points of the bank that no own file reaches", sorted(P["bank"] - P["own"]))
def cover(universe, D, has):
    left, out = set(universe), []
    while left:
        n = min(D, key=lambda n: (-len(has[n] & left), n)); 
        if not has[n] & left: break
        out.append(n); left -= has[n]
    return out
has = {n: set(C[n][0]) for n in C}; print("greedy cover of the bank's points:", len(cover(P["bank"], sorted(bank), has)), "starts")
new = T["bank"] - T["own"]; byk = defaultdict(set)
for f in new: byk[f.split(" | ")[0]].add(f)
print("features only the bank has:", {k: len(v) for k, v in sorted(byk.items())})
pairs = lambda g: {f for f in T[g] if f.startswith("pair")}; print("pairs (place, form): bank %d, own %d, only bank %d, only own %d" % (len(pairs("bank")), len(pairs("own")), len(pairs("bank") - pairs("own")), len(pairs("own") - pairs("bank"))))
for k, v in sorted(byk.items()):
    if k != "pair" and k != "stop at": print("  ", *sorted(v), sep="\n    ")
kinds = defaultdict(list)
for k in keep:
    i = k["id"]; s = k["signature"]
    kinds[("0281 matrix, return" if i[0] == "P" else "0281 triples" if i[0] == "T" else "0281 same site twice" if i[0] == "S" else "0281 same site while open") if k["kind"] == "0281-pair-full" else
          "0281 refused before entry" if "B14" in k["kind"] else "0281 stop, work" if k["kind"] == "0281-stop" and s[1] == "work" else "0281 stop, construction" if k["kind"] == "0281-stop" else "0282 " + s[1]].append("bank/" + i)
of = {n: set(C[n][1]) & new for n in bank}; rk = {n: {f for f in K if n in set(K[f][1])} for n in bank}; ownk = found["own"][1]
print("\nCLASSES OF KEPT TESTS: number; with a feature no own file has; of those not only a new pair; with a point no own file reaches; showing a fault no own file shows")
for k, v in sorted(kinds.items()):
    print("%-28s %4d %4d %4d %4d %4d" % (k, len(v), sum(bool(of[n]) for n in v), sum(any(not f.startswith(("pair", "stop at")) for f in of[n]) for n in v), sum(bool(has[n] - P["own"]) for n in v), sum(bool(rk[n] - ownk) for n in v)))
want = {n: of[n] | {("point", p) for p in has[n] - P["own"]} | {("fault", f) for f in rk[n] - ownk} for n in bank}
strong = {n: {x for x in w if type(x) is tuple or not x.startswith("pair | ") and not x.startswith("stop at | ")} for n, w in want.items()}
for title, w in (("without new pairs and stop places", strong), ("with them", want)):
    c = cover(set().union(*w.values()), sorted(bank), w); print("\nSMALL SET that has everything the bank adds to the own files, %s: %d starts (greedy), %d of them kept, %d quick" % (title, len(c), len(set(c) & kept), len(set(c) & quick))); print("  ", " ".join(n[5:] for n in c))
    if title.startswith("without"):
        for n in c: print("  ", n[5:], sorted(map(str, w[n]))[:7])
import random
r = random.Random(308); D = sorted(bank); score = lambda s: (len({f for f in K if set(K[f][1]) & s}), len(set().union(*(C[n][0] for n in s))))
draws = sorted(score(set(r.sample(D, 138))) for _ in range(200)); q = score(quick)
print("\n138 starts drawn at random, 200 times: faults found in the record, points reached: least %s middle %s most %s; the quick suite %s" % (draws[0], draws[100], draws[-1], q))
fk = {n: {f for f in K if n in set(K[f][1])} for n in bank}; print("starts of the bank that find all faults the bank finds (greedy):", len(cover(found["bank"][1], D, fk)), cover(found["bank"][1], D, fk))
only = [f for f in K if set(K[f][1]) & bank and set(K[f][1]) & bank <= {n for n in bank if n[5:].endswith(("-W", "-C"))}]; print("faults that only stops of the bank show:", only)
vals = {n for n in bank if n[5] in "SF" and "-" not in n[5:]}; print("rule starts dropped whose faults the kept rule starts miss:", sorted(set().union(*(fk[n] for n in vals - kept)) - set().union(*(fk[n] for n in vals & kept))))
grp = lambda pre: {n for n in own if n.startswith(pre)}
for t, g in (("E3 folder", grp("compiler/m2/editions")), ("a1_, e3_ files", grp("compiler/m2/development")), ("a3b suite", grp("reference/"))): print("own files,", t, len(g), "faults", score(g)[0], "points", score(g)[1])
