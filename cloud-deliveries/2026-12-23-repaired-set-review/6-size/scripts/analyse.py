"""analyse.py S WORK OUT : everything after the runs. Reads evaluators.jsonl and compileds.jsonl, writes matrix.jsonl.gz, small-set.json, documents.tsv, numbers.json."""
import collections, gzip, json, random, statistics, sys, hashlib
from pathlib import Path
from cover import solve
S, W, OUT = map(Path, sys.argv[1:4]); T = S/"placed/E3/tests"; OUT.mkdir(parents=True, exist_ok=True)
def rows(p): return [json.loads(l) for l in open(p, encoding="utf-8")]
names = [r["name"] for r in rows(T/"expected.jsonl")]; exp = {r["name"]: r for r in rows(T/"expected.jsonl")}
M = [r for r in rows(W/"evaluators.jsonl") + rows(W/"compileds.jsonl")]
num = {}
size = {n: (T/"documents"/(n+".json")).stat().st_size for n in names}
pretty = {}
for n in names:
    try: pretty[n] = json.dumps(json.loads((T/"documents"/(n+".json")).read_bytes()), indent=2, ensure_ascii=False).count("\n")+1
    except ValueError: pretty[n] = 1
rec = collections.Counter(); recb = collections.Counter()
for l in gzip.open(T/"records-decided.jsonl.gz", "rt", encoding="utf-8"):
    n, o, t = json.loads(l); rec[n] += t.count("\n"); recb[n] += len(t.encode())
nb = [r for r in M if "not_built" in r]; ok = [r for r in M if "not_built" not in r]
def some(r): return "not one compiles" if r.get("doesnt_compile", 0) else None
RANK = {"r": 3, "n": 2, "w": 1, "-": 0}
def docs(r, least): return frozenset(n for n, m in r["seen"].items() if max(RANK[c] for c in m) >= least)
with gzip.open(OUT/"matrix.jsonl.gz", "wt", encoding="utf-8") as g:
    for r in M: g.write(json.dumps({k: v for k, v in r.items() if k not in ("seconds", "first", "counts")}, ensure_ascii=False)+"\n")
S3 = rows(T/"sentences.jsonl"); sent = []
for s in S3:
    t = set(s.get("tests", ())) | set(s.get("written", ()))
    if t: sent.append((s["section"], s["words"], frozenset(t), s.get("and_more", 0)))
num["planted"] = len(M); num["not_built"] = [r["key"] for r in nb]; num["sides"] = collections.Counter(r["side"] for r in ok)
for k, least in (("any notice", 1), ("exit, record or fixed number", 2), ("exit or record", 3)): num["noticed: "+k] = collections.Counter(r["side"] for r in ok if docs(r, least))
unseen = [r for r in ok if not r["seen"]]; num["unseen"] = [[r["key"], r["side"], r["given"], r["title"]] for r in unseen]
num["words only"] = [[r["key"], r["side"], r["given"], r["title"], sorted(r["seen"])] for r in ok if r["seen"] and not docs(r, 2)]
num["number only"] = [[r["key"], r["side"], r["given"], r["title"], sorted(r["seen"])] for r in ok if docs(r, 2) and not docs(r, 3)]
given = [g for g in json.load(open(W/"given.json")) if g.get("key") in {r["key"] for r in M} or not g["planted"]]; bykey = {r["key"]: r for r in M}; au = [g for g in given if g["list"] == "author"]
num["author"] = dict(rows=len(au), seen=sum(bool(bykey[g["key"]].get("seen")) for g in au if g["planted"]), missed=[[g["id"], g["title"], bykey[g["key"]].get("not_built", "")] for g in au if g["planted"] and not bykey[g["key"]].get("seen")], not_planted=[g["id"] for g in au if not g["planted"]],
   different=len({g["key"] for g in au}))
num["equal pairs of rows"] = [r["given"] for r in M if len({x for x in r["given"] if not x.startswith("patch/")}) > 1]
F = {k: [(r["key"], docs(r, l)) for r in ok if docs(r, l)] for k, l in (("any", 1), ("fixed", 2), ("record", 3))}
fk = {k: sorted({d for _, d in v}, key=sorted) for k, v in F.items()}
ss = [t for *_, t, _ in sent]
wt = lambda c: size[c]
def cov(rs): return solve(list(rs), wt)
variants = {"a: faults, any notice": fk["any"], "b: faults by exit or record": fk["record"], "b2: exit, record, number of grounds or byte": fk["fixed"], "s: sentences alone": ss,
            "c-a: faults any notice, and sentences": fk["any"]+ss, "c-b: faults by exit or record, and sentences": fk["record"]+ss}
def cost(x): return dict(documents=len(x), bytes=sum(size[n] for n in x), lines=sum(pretty[n] for n in x), record_lines=sum(rec[n] for n in x), record_bytes=sum(recb[n] for n in x))
small = {}
for k, r in variants.items():
    best, proved, low, nodes = cov(r); small[k] = dict(cost(best), proved=proved, lower_bound=low, nodes=nodes, names=sorted(best))
    print(k, len(best), "proved" if proved else "NOT proved, lower bound %d" % low, nodes, "nodes", len(set(r)), "different conditions", flush=True)
small["whole"] = cost(names); json.dump(small, open(OUT/"small-set.json", "w"), indent=1, ensure_ascii=False)
alone = {k: collections.Counter(next(iter(d)) for _, d in F[k] if len(d) == 1) for k in F}; salone = collections.Counter(next(iter(t)) for *_, t, more in sent if len(t) == 1 and not more)
num["sentences"] = dict(rows=len(S3), tested=len(sent), one_document=sum(len(t) == 1 and not m for *_, t, m in sent), and_more=sum(bool(m) for *_, m in sent), documents_named=len(set().union(*ss)), not_named=sorted(set(names)-set().union(*ss)), sole_documents=len(salone))
lose = [n for n in names if not alone["any"][n] and not salone[n]]; num["lose nothing"] = lose
num["lose no fault"] = {k: sorted(n for n in names if not alone[k][n]) for k in alone}
sees = {k: collections.Counter(n for _, d in F[k] for n in d) for k in F}; num["see no fault at all"] = [n for n in names if not sees["any"][n]]
num["times"] = {f: dict(collections.Counter(min(len(d), 6) for _, d in F[f])) for f in F}
# held-out
rnd = random.Random(20261223); held = {}
def test(rs, label, rounds=200):
    a, b, z = [], [], []
    for _ in range(rounds):
        q = rs[:]; rnd.shuffle(q); h = len(q)//2; best = cov({d for _, d in q[:h]})[0]; two = second({d for _, d in q[:h]}, best)
        miss = sum(not d & best for _, d in q[h:]); a.append(len(best)); b.append(miss/(len(q)-h)); z.append((len(two), sum(not d & two for _, d in q[h:])/(len(q)-h)))
    held[label] = dict(rounds=rounds, faults=len(rs), size=[min(a), statistics.mean(a), max(a)], missed_share=[min(b), statistics.mean(b), max(b)], doubled_size=statistics.mean(x for x, _ in z), doubled_missed=statistics.mean(y for _, y in z))
def second(rs, best):
    """each fault noticed by two documents where two notice it: a second cover from what the first leaves over"""
    more = [d - best for d in rs if len(d & best) == 1 and d - best]
    return best | (solve(more, wt)[0] if more else set())
ROUNDS = int(sys.argv[4]) if len(sys.argv) > 4 else 200
for k in ("any", "record"): test(F[k], k, ROUNDS)
groups = collections.defaultdict(set)
for r in ok:
    for g in r["given"]:
        l = g.split("/")[0]
        if l != "patch": groups[l].add(r["key"])
for k in ("any", "record"):
    d = dict(F[k])
    for l, ks in groups.items():
        if l == "here": continue
        inn = {d[x] for x in d if x not in ks}; out = [x for x in d if x in ks]; best = cov(inn)[0]; held["%s: chosen without the list %s" % (k, l)] = dict(size=len(best), held_out=len(out), missed=sum(not d[x] & best for x in out))
    au_ = {x for x in d if x in groups["author"]}; best = cov({d[x] for x in au_})[0]; rest = [x for x in d if x not in au_]
    held[k+": chosen on the author's faults alone, tested on the review's"] = dict(size=len(best), held_out=len(rest), missed=sum(not d[x] & best for x in rest))
    n163 = {n for n in names if not exp[n]["source"].startswith("review of the test set")}
    held[k+": the author's 163 documents, tested on the review's"] = dict(size=len(n163), held_out=len(rest), missed=sum(not d[x] & n163 for x in rest))
def folds(rs, k, label, rounds=10):
    got = []; sizes = []
    for _ in range(rounds):
        q = rs[:]; rnd.shuffle(q)
        for i in range(k):
            out = q[i::k]; best = cov({d for j, (_, d) in enumerate(q) if j % k != i})[0]; sizes.append(len(best)); got.append(sum(not d & best for _, d in out)/len(out))
    held[label] = dict(folds=k, rounds=rounds, size=statistics.mean(sizes), missed_share=[min(got), statistics.mean(got), max(got)])
for k in ("any", "record"): folds(F[k], 10, k+": chosen on nine tenths of the faults, tested on the tenth", max(1, ROUNDS//20))
def chance(rs, n, rounds=200):
    m = []
    for _ in range(rounds): x = set(rnd.sample(names, n)); m.append(sum(not d & x for _, d in rs)/len(rs))
    return statistics.mean(m)
for n in sorted({round(held["any"]["size"][1]), 200, small["a: faults, any notice"]["documents"], small["c-a: faults any notice, and sentences"]["documents"]}): held["any: %d documents drawn by lot, tested on all" % n] = dict(missed_share=chance(F["any"], n))
# faults that nobody of the lists above planted: the thirty of the reader of part 5, and this reader's probes
def later(files):
    r = [x for f in files if (W/f).exists() for x in rows(W/f)]; return [(x["key"], x["side"], x["given"][0], x["title"], docs(x, 1), docs(x, 3)) for x in r if "not_built" not in x]
th = later(("held-e.jsonl", "held-c.jsonl")); pr = later(("probe.jsonl", "probe2.jsonl", "probe3.jsonl")); res5 = OUT.parent/"5-faults/results.jsonl"
listed = {x["id"]: x["in_the_lists"] for x in rows(res5)} if res5.exists() else {}
if th: held["the thirty of part 5"] = {k: dict(size=v["documents"], missed=[t[0] for t in th if not t[4] & set(v.get("names", names))], missed_by_exit_or_record=[t[0] for t in th if not t[5] & set(v.get("names", names))]) for k, v in small.items()}
num["thirty"] = [dict(id=t[0], side=t[1], listed=listed.get(t[0]), seen=sorted(t[4])) for t in th]; num["probes"] = [dict(id=t[0], aimed_at=t[2][6:], title=t[3], seen=sorted(t[4])) for t in pr]
held["the probes of this reader (aimed, no fair sample)"] = {k: dict(missed=sum(bool(t[4]) and not t[4] & set(v.get("names", names)) for t in pr), of=sum(bool(t[4]) for t in pr)) for k, v in small.items()}
num["held out"] = held
def greedy(rs):
    left, order, curve = [d for _, d in rs], [], []
    while left:
        c = collections.Counter(n for d in left for n in d); b = max(c, key=lambda n: (c[n], -size[n], n)); order.append(b); left = [d for d in left if b not in d]; curve.append(1-len(left)/len(rs))
    return order, curve
for k in ("any", "record"):
    o, c = greedy(F[k]); num["greedy "+k] = dict(size=len(o), curve={i: round(c[i-1], 3) for i in (5, 10, 20, 30, 50, 75, 100, 125, 150) if i <= len(c)}, order=o)
json.dump(num, open(W/"numbers.json", "w"), indent=1, ensure_ascii=False)
ca, cb = set(small["c-a: faults any notice, and sentences"]["names"]), set(small["a: faults, any notice"]["names"])
json.dump(dict(size=size, pretty=pretty, rec=rec, recb=recb, sees=sees, alone=alone, salone=salone, insent=collections.Counter(n for t in ss for n in t)), open(W/"per-document.json", "w"))
for k in ("planted", "sides", "noticed: any notice", "noticed: exit, record or fixed number", "noticed: exit or record", "author", "sentences", "times"): print(k, str(num[k])[:3000])
print("lose nothing", len(lose), "| unseen", len(unseen), "| words only", len(num["words only"]), "| number only", len(num["number only"]), "| not built", len(nb))
for k, v in held.items(): print(k, v)
