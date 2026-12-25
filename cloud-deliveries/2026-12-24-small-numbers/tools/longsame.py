"""The long starts again with the programs that bench.py times: allowances drawn at random, today's note beside them. env S. argv: name, cuts, modes (comma)"""
import json, os, pathlib, random, subprocess, sys, collections; S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/"d/2026-12-24-bare-time/tools")); import run as R
n, cuts, modes = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","); p = dict(R.rows("long.tsv"))[n]; doc = json.loads(pathlib.Path(p).read_bytes()); t = collections.Counter(); g0 = doc["grant"]
def note(g): d = dict(doc, grant={"W": g[0], "C": g[1]}); s = R.run([str(S/"exe/quick"/n/"program")], R.a1_emit.prepare(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), "ordinary")[1])[3]; return sorted(l[10:] for l in s.decode().splitlines() if l.startswith("loom note ") and l[10:].split()[0] in ("ending", "answer", "paid", "place", "missing"))
full = note((g0["W"], g0["C"])); w, c = [int(x) for x in [l for l in full if l.startswith("paid")][0].split()[1:3]]; rnd = random.Random(n)
for k in range(cuts + 1):
    g = (g0["W"], g0["C"]) if not k else (rnd.randint(0, w), g0["C"]) if k % 2 else (g0["W"], rnd.randint(0, c)); want = note(g)
    for m in modes:
        f = S/"trial"/n/m.replace(" ", "_"); got = sorted(subprocess.run([str(f/"p"), str(f/"input"), str(g[0]), str(g[1])], capture_output=True, text=True).stdout.splitlines()); t[m, "same " + want[1 if want[0].startswith("answer") else 0] if got == want else "DIFFERENT"] += 1
print(n, dict(t))
