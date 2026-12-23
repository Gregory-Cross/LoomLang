"""delivered_rows.py DELIVERY [step]: rebuild all 10,000 documents and compare digests; run every step-th program on the evaluator; compare price, both bounds, status; remake both proofs and compare their digests; recount the report's numbers from the rows."""
from common import *
import base64, gzip, collections, re
from fractions import Fraction
from ten_shapes import doc
D = sys.argv[1]; step = int(sys.argv[2]) if len(sys.argv) > 2 else 20
def rows(n): return [json.loads(l) for i in range(20) for l in gzip.decompress(base64.b64decode(open("%s/archives/%s-%03d.gz.b64" % (D, n, i), "rb").read())).splitlines()]
M, N = rows("MODEL"), rows("NATIVE"); docs = [doc(i) for i in range(10000)]
print("rows", len(M), len(N), "digests equal", sum(guard_io.sha(x) == m["sha"] == n["input_sha"] for x, m, n in zip(docs, M, N)))
# diversity: the graph with names of the start and literal numbers taken away
def skel(x):
    d = json.loads(x); p = d["pool"]
    def v(l): y = p[l]; return "n" if type(y) is int or y[0] == "natural" else [y[0], [v(a) for a in y[1]]] if y[0] == "tuple" else [y[0], y[1], y[3], v(y[4])]
    df = {f: [q["parameters"], q.get("root"), q.get("rules"), {o: ["literal", v(s[1])] if s[0] == "literal" else s for o, s in q["sites"].items()}] for f, q in d["program"]["definitions"].items()}
    return json.dumps(df, sort_keys=True)
def noseed(x): d = json.loads(x); s = d["program"]["definitions"]["main"]; seed = s["sites"][s["root"]][1]; l = s["sites"][seed][1]; d["pool"][l] = 0; d["start"] = d["context"]["program"] = ""; return json.dumps([d["pool"], d["program"], d["admissions"], d["grant"]], sort_keys=True)
sk = collections.Counter(map(skel, docs)); print("different programs with the numbers left out:", len(sk), "| different starts without the extra seed literal:", len(set(map(noseed, docs))))
per = collections.defaultdict(set)
for i, x in enumerate(docs): per[M[i]["shape"]].add((skel(x), json.dumps(M[i]["a"]["bounds"]), json.dumps(N[i]["paid"])))
print("different (skeleton, bound, price) by shape", {k: len(s) for k, s in per.items()}, "all", sum(map(len, per.values())))
# recount
print("status", dict(collections.Counter(n["status"] for n in N)), "stdout bytes", sum(n["stdout_bytes"] for n in N))
ins = lambda b, n: judge(b, (n["status"], n["paid"], n["width"]))
print("inside a/b", sum(ins(m["a"]["bounds"], n) for m, n in zip(M, N)), sum(ins(m["b"]["bounds"], n) for m, n in zip(M, N)), "model agrees", sum(m["model"] == [n["status"], n["paid"], n["width"]] for m, n in zip(M, N)))
print("verdicts", dict(collections.Counter((w, k, m[w][k][0]) for m in M for w in "ab" for k in ("check_a", "check_b"))))
diff = [i for i, m in enumerate(M) if m["b"]["check_a"][0] != "CONDITIONAL"]; print("A refuses B's proof:", len(diff), collections.Counter(M[i]["shape"] for i in diff), "rows where bounds differ", sum(m["a"]["bounds"] != m["b"]["bounds"] for m in M))
ex = {}; ret = [i for i in range(10000) if N[i]["status"] == "return"]
for w in "ab":
    P = [(m[w]["bounds"]["prefix"], n["paid"]) for m, n in zip(M, N)]
    print(w, "exact triples", sum(p[0] == p[1] == q for p, q in P), "upper exact", sum(p[1] == q for p, q in P), "exact widths", sum(M[i][w]["bounds"]["result_width"] == [N[i]["width"]] * 2 for i in ret), "/", len(ret),
          "upper excess", [sum(p[1][k] - q[k] for p, q in P) for k in range(3)], "lower gap W", sum(q[0] - p[0][0] for p, q in P), "zero C with positive upper", sum(q[1] == 0 < p[1][1] for p, q in P), "max ratio", [str(max(Fraction(p[1][k], q[k]) for p, q in P if q[k])) for k in range(3)])
cut = [i for i in range(10000) if M[i]["shape"] == "cut"]; print("cut shape excess W", sum(M[i]["a"]["bounds"]["prefix"][1][0] - N[i]["paid"][0] for i in cut), "exact", sum(M[i]["a"]["bounds"]["prefix"] == [N[i]["paid"]] * 2 for i in cut), "status", dict(collections.Counter(N[i]["status"] for i in cut)))
print("rows with an interval (low<high)", sum(m["a"]["bounds"]["prefix"][0] != m["a"]["bounds"]["prefix"][1] for m in M), "p04809", M[4809]["a"]["bounds"], N[4809]["paid"], "p06865", M[6865]["a"]["bounds"], N[6865]["paid"], N[6865]["width"], "p00022", M[22]["a"]["bounds"]["prefix"], M[22]["b"]["bounds"]["prefix"], N[22]["paid"])
# evaluator sample
c = collections.Counter(); sh = collections.Counter()
for i in range(3, 10000, step):
    m, n, x = M[i], N[i], docs[i]; r = actual(x); s = {"cut-W": "work", "cut-C": "construction"}.get(r[0], r[0]); sh[m["shape"]] += 1
    c["same run"] += [s, list(r[1]), r[2]] == [n["status"], n["paid"], n["width"]]
    for w in "ab":
        p, _ = proof(x, w); c["proof %s same digest" % w] += guard_io.sha(guard_io.compact(p)) == m[w]["cert_sha"]; c["run inside %s" % w] += judge(p["bounds"], r); c["planted (upper W -1) inside %s" % w] += judge({"prefix": [p["bounds"]["prefix"][0], [r[1][0] - 1] + p["bounds"]["prefix"][1][1:]], "result_width": p["bounds"]["result_width"]}, r)
        c["%s: A %s B %s" % (w, A(x, p)[0], B(x, p)[0])] += 1
    c["sample"] += 1
print("sample", dict(c), dict(sh))
