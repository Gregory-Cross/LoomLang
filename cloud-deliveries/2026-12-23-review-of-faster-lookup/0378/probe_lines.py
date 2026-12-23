"""The probe image: do a patch's diagnostics equal the base's, once the lines of the retired reads are taken out and the numbering is ignored?
usage: probe_lines.py REPO BASE_IMAGE IMAGE...     (images built by stage.py ... probe)"""
import collections, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, sys.argv[1] + "/reference/ocaml"); import run
plan = [(s, [n, o, *a]) for s in sorted(run.SUITES) for n, os, *a in run.SUITES[s][0]({}) for o in os]
def lines(im, a): return subprocess.run([im + "/ref", *a], capture_output=True, stdin=subprocess.DEVNULL).stderr.splitlines()
def strip(l): return re.sub(rb'"seq":\d+,?|"count":\d+', b"", l)
def site(l):
    m = re.search(rb'"operation":"source-[a-z]+".*?"site":(\d+)|"site":(\d+),.*"operation":"source-', l); return int(m[1] or m[2]) if m else None
def base_of(p): return lines(sys.argv[2], p[1])
with ThreadPoolExecutor(3) as ex: base = list(ex.map(base_of, plan))
for im in sys.argv[3:]:
    r = json.load(open(im + "/retired.json")); gone = {s["id"] for s in r["reads"]}; guards = [b"\"check\":\"" + g.encode() + b"\"" for g in r["guards"]]; changed = same = 0; lost = collections.Counter(); suites = set(); left = []
    with ThreadPoolExecutor(3) as ex: new = list(ex.map(lambda p: lines(im, p[1]), plan))
    for (s, a), b, n in zip(plan, base, new):
        if b == n: continue
        changed += 1; suites.add(s); drop = lambda l: site(l) in gone or any(g in l for g in guards); want = [strip(l) for l in b if not drop(l)]; got = [strip(l) for l in n]
        lost.update(site(l) for l in b if site(l) in gone)
        if want == got: same += 1
        else: left.append((s, a[0], a[1], len(want), len(got), next(((x[:200], y[:200]) for x, y in zip(want, got) if x != y), "length only")))
    print("%s: %d reads retired in the table (%d of them with lines in the suites), %d guard names lost; streams of %d of %d runs change, in %d suites; %d of these equal the base's without the retired lines and lost guards"
        % (im, len(gone), len(lost), len(r["guards"]), changed, len(plan), len(suites), same)); print("   lines that vanish:", sum(lost.values()), dict(lost.most_common(6)))
    for x in left[:3]: print("   LEFT", x)
