"""after_stop.py TREE EVALUATOR : what my mend says may follow a program's own stop, against the evaluator's own lines after a stop ordered at that event at `hold`,
for every start of the set, both observers, both words. In TREE (with mend/2) a1_compare.own_end and run.rest_of must both give exactly those bytes."""
import sys, json, lzma, pathlib, subprocess, collections, random
from concurrent.futures import ThreadPoolExecutor
P = pathlib.Path; TREE, EXE = P(sys.argv[1]).resolve(), str(P(sys.argv[2]).resolve()); sys.dont_write_bytecode = True; M2 = TREE / "compiler/m2"; T = M2 / "editions/E4/tests"
sys.path[:0] = [str(M2), str(M2 / "machine"), str(T)]; import a1_compare as A, run
dump = lambda o: json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(); c = collections.Counter(); bad = []; R = random.Random("after")
DOCS = {json.loads(l)["start"]: l + b"\n" for l in (T / "starts.jsonl").read_bytes().split(b"\n")[:-1]}
def one(x):
    n, o, t = x; L = t.encode().splitlines(True); out = []
    if not t or DOCS[n] != dump(json.loads(DOCS[n])) + b"\n": return out
    J = [json.loads(l) for l in L]; ev = [i for i, l in enumerate(J) if l["kind"] == "private-event" and set(l["terminal"]) == {"commit"} and l["event"] != "entry"]
    for i in R.sample(ev, min(3, len(ev))):
        l = J[i]; cause = "stack guard" if l["event"] == "call" else "memory guard"; d = json.loads(DOCS[n]); old = d["context"]["schedule"]
        d["context"]["schedule"] = dict(selection=[l["definition"], l["occurrence"], l["visit"]], after="hold", cause=cause); b = dump(d) + b"\n"
        p = subprocess.run([EXE, d["batch"] + "/" + d["start"], o, "program-stdin", str(len(b))], input=b, capture_output=True); G = p.stdout.replace(b'"schedule":' + dump(json.loads(p.stdout.splitlines()[0])["start_context"]["schedule"]), b'"schedule":' + dump(old)).splitlines(True)
        assert G[:i] == L[:i]; rest = b"".join(G[i + 1:]); s = json.loads(G[i]); line = A.stop_record(l, A.last_debit(b"".join(G[:i]), len(b"".join(G[:i]))), cause)
        out.append((n, o, l["event"], len(G) - i - 2, A.own_end(b"".join(G[:i]), s) == rest, run.rest_of(J[:i], s) == rest, line == G[i]))
    return out
with ThreadPoolExecutor(4) as ex: rows = [q for w in ex.map(one, map(json.loads, lzma.open(T / "records.jsonl.xz", "rt", encoding="utf-8", newline="\n"))) for q in w]
print(len(rows), "stops;", sum(r[3] > 0 for r in rows), "with cuts of analyses; a1_compare right after the stop:", sum(r[4] for r in rows), "; run.py:", sum(r[5] for r in rows)); print("the line of the stop itself as the evaluator writes it, by event:", dict(collections.Counter((r[2], r[6]) for r in rows)))
