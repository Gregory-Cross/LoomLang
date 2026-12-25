"""The trial's programs beside today's compiled ones: answer, price, number of steps; for a stop its cause, place, visit and missing amount.
env S. argv: list, part, parts, cuts, modes (; between), [planted fault]. For each start: the allowance as it is and `cuts` smaller ones, drawn by a fixed seed."""
import collections, json, os, pathlib, random, re, shutil, subprocess, sys; S = pathlib.Path(os.environ["S"]); sys.path[:0] = [str(S/"w"), str(S/"d/2026-12-24-bare-time/tools")]
import run as R, small
lst, part, parts, cuts, modes = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5].split(";"); plant = sys.argv[6] if len(sys.argv) > 6 else ""
tally = collections.Counter(); bad = []
def note(s):
    s = [l[10:] for l in s.decode().splitlines() if l.startswith("loom note ")]; return sorted(l for l in s if l.split()[0] in ("ending", "answer", "paid", "place", "missing"))
for i, (n, p) in enumerate(R.rows(lst)):
    if i % parts != part: continue
    f = S/"exe/note"/n.replace("/", "+"); raw = pathlib.Path(p).read_bytes(); doc = json.loads(raw)
    if not (f/"program").exists(): tally["today's compiler doesn't take it"] += 1; continue
    if isinstance(doc["context"]["schedule"], dict): tally["planned stop, not in the trial"] += 1; continue
    def today(W, C):
        d = dict(doc, grant={"W": W, "C": C}); o = R.a1_emit.prepare(json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode(), "ordinary")[1]
        t, c, e, s = R.run([str(f/"program")], o); return e, note(s)
    try: W, C = doc["grant"]["W"], doc["grant"]["C"]; e, first = today(W, C)
    except Exception as x: tally["no run: " + type(x).__name__] += 1; continue
    if e != 5 or any(l.startswith("ending not-entered") for l in first): tally["no run (report, refusal or limit), exit %d" % e] += 1; continue
    paid = [int(x) for l in first if l.startswith("paid") for x in l.split()[1:]]; rnd = random.Random(n); sets = [(W, C)]
    for _ in range(cuts):
        w, c = rnd.randint(0, paid[0]), rnd.randint(0, paid[1]); sets.append((w, C) if rnd.random() < .5 else (W, c) if rnd.random() < .8 else (w, c))
    want = {g: today(*g)[1] for g in sets}
    for m in modes:
        o = S/"tmp"/("%s-%d" % (lst, part)); shutil.rmtree(o, ignore_errors=True)
        try: small.compile_(doc, o, **dict(a.split("=", 1) for a in m.split()), plant=plant)
        except AssertionError as x: tally["trial refuses: " + str(x)[:40]] += 1; continue
        except BaseException as x: tally["trial FAILS"] += 1; bad.append((n, m, type(x).__name__, str(x)[:300])); continue
        for g in sets:
            q = subprocess.run([str(o/"p"), str(o/"input"), str(g[0]), str(g[1])], capture_output=True, text=True, timeout=20); got = sorted(q.stdout.splitlines()); end = [l for l in want[g] if l.startswith("ending")][0]
            left = re.search(r"left (-?\d+)", q.stderr)
            if got == want[g] and (end != "ending result" or left and int(left[1]) == 0): tally["same: " + end] += 1
            else: tally["DIFFERENT"] += 1; bad.append((n, m, g, got, want[g], q.stderr[-200:], q.returncode))
json.dump({"tally": tally, "bad": bad}, open(S/("same-%s-%d%s.json" % (lst, part, "-planted" if plant else "")), "w"), indent=1); print(dict(tally)); [print(x) for x in bad[:4]]
