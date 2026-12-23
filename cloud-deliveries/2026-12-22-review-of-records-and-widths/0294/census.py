"""Census of all member paths that the evaluator writes over the E3 starts.

usage: python3 -B census.py REPOSITORY EVALUATOR AUTHOR_FOLDER OUT.tsv
One row a path: kind, path, how many, sorts of value, null, absent in n of m parents, up to three values, one start.
A data name (choice, definition with rules, grant axis) is written <name>. Two runs at a time. A run over 4 s or 400 kB is counted and not walked."""
import collections, concurrent.futures, json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import starts
repo, exe, author, out = sys.argv[1:5]
def run(job):
    label, d, o = job; raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    try: r = subprocess.run([exe, d["batch"] + "/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=4)
    except subprocess.TimeoutExpired: return label + ":" + d["start"], o, "over 4 s, not walked", b"", b""
    if len(r.stdout) > 400000: return label + ":" + d["start"], o, "over 400 kB, not walked", b"", b""
    return label + ":" + d["start"], o, r.returncode, r.stdout, r.stderr
jobs = [(l, d, o) for l, d in starts.load(repo, author) for o in ("ordinary", "linked-exact")]
P = collections.defaultdict(lambda: dict(n=0, sorts=collections.Counter(), ex={}, first="", events=set())); parents = collections.Counter(); order = collections.Counter(); exits = collections.Counter(); kinds = collections.Counter()
DATA = ("choices", "head_coverage", "grant")
def walk(x, path, tag, ev, where):
    s = P[tag, path]; s["n"] += 1; s["first"] = s["first"] or where; s["events"].add(ev)
    sort = "null" if x is None else "truth" if isinstance(x, bool) else "natural" if isinstance(x, int) else "string" if isinstance(x, str) else "array" if isinstance(x, list) else "object"
    s["sorts"][sort] += 1
    if not isinstance(x, (dict, list)) and len(s["ex"]) < 40: s["ex"][json.dumps(x, ensure_ascii=False)] = 1
    if isinstance(x, dict):
        order["objects"] += 1; order["sorted by UTF-8 bytes"] += list(x) == sorted(x, key=lambda k: k.encode())
        for k, v in x.items(): walk(v, path + "." + ("<name>" if path.rsplit(".", 1)[-1] in DATA else k), tag, ev, where)
    if isinstance(x, list):
        pair = len(x) == 2 and all(y is None or isinstance(y, int) and not isinstance(y, bool) for y in x); ref = len(x) == 2 and x[0] in ("formed", "builtin", "canonical")
        if pair or ref: s["sorts"]["pair" if pair else "compound name"] += 1; return
        for v in x: walk(v, path + "[]", tag, ev, where)
def tag(r):
    k = r["kind"]
    return k + ("/" + r["transition"] if k == "private-structure" else "")
with concurrent.futures.ThreadPoolExecutor(2) as pool:
    for where, o, code, raw, err in pool.map(run, jobs):
        exits[code] += 1
        for l in raw.splitlines():
            r = json.loads(l); order["lines"] += 1
            order["lines equal to compact sorted JSON"] += json.dumps(r, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode() == l
            t = tag(r); kinds[t] += 1
            stop = r.get("terminal", {}).get("stop", {}); walk(r, "", t, r.get("event", ""), where)
            if code == 0 and stop: kinds["event " + r["event"] + " ends " + stop["phase"] + (" " + stop.get("after", "") + stop.get("axis", ""))] += 1
rows = []
for (t, path), s in sorted(P.items()):
    if not path: continue
    up = path[:-2] if path.endswith("[]") else path.rsplit(".", 1)[0]; m = P[t, up]["n"]; full = P[t, up]["sorts"]["object"] or m
    rows.append("\t".join([t, path[1:], str(s["n"]), ",".join(sorted(s["sorts"])), "-" if path.endswith("[]") or s["n"] == full else f"absent in {full - s['n']} of {full}", " ".join(list(s["ex"])[:8])[:160], " ".join(sorted(s["events"]))[:90], s["first"].split("/")[-1]]))
pathlib.Path(out).write_text("\n".join(rows) + "\n", encoding="utf-8")
print("runs", len(jobs), "exits", dict(exits), dict(order)); print("member paths by kind and path", len(rows))
for k, v in sorted(kinds.items()): print(v, k)
print(collections.Counter(r.split("\t")[0] for r in rows))
