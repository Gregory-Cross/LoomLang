"""The words of the program without a record against the record of the program with one, read here by lines of my own. argv: KIND PART PARTS NOTES RECORDS [refuse]
refuse: each request for storage of the first is refused in turn (programs made with ask.h): it must then say what it says otherwise, or claim nothing with exit 3."""
import collections, sys, os; sys.path.insert(0, os.environ["S"] + "/t"); from turn import *
kind, part, parts, one, two = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; total = collections.Counter(); bad = []
def due(out):
    """The words that a record demands."""
    last = json.loads(out.split(b"\n")[-2]); say = []
    if last["kind"] == "pre-entry": return ["ending not-entered " + last["report"]["cause"]]
    e = json.loads([l for l in out.split(b"\n") if b'"kind":"private-event"' in l][-1]); p = last["projection"]; paid = "paid %d %d %d" % (*e["committed_pair"], e["committed_prefix_after"])
    if "result" in p: raw = out.split(b"\n")[-2].decode(); return ["ending result", "answer " + json.dumps(p["result"], ensure_ascii=False), paid]
    place = "place %d %s" % (e["visit"], e["site"]); s = p["stop"]
    if "axis" in s: m = e["deficits"][("work", "construction").index(s["axis"])]; return ["ending " + s["axis"], place, "missing " + ("null" if m is None else str(m)), paid]
    return ["ending " + e["terminal"]["stop"]["after"], place, paid]
for i, l in enumerate(open(S/"starts"/(kind + ".tsv"))):
    name, path = l.rstrip("\n").split("\t"); p, q = (S/"exe"/("%s-gcc-%s" % (t, kind))/str(i)/"program" for t in (one, two))
    if i % parts != part or not p.exists() or not q.exists(): total["no program"] += i % parts == part; continue
    for obs in ("ordinary", "linked-exact"):
        offer = a1_emit.prepare(pathlib.Path(path).read_bytes(), obs)[1]; a, b = run(p, offer, LIST=1), run(q, offer); total["starts"] += 1; words = a[2].decode().split("\n")
        if a[1]: bad.append((name, "bytes on standard output"))
        if b[0] == 0:
            want = ["loom note: NOT A RECORD, a claim that nobody has checked", *("loom note " + w for w in due(b[1])), "loom note end", ""]; total[want[1].split(" ")[3]] += 1
            if a[0] != 5 or words != want: bad.append((name, obs, a[0], words, want))
        elif a[0] != b[0] or any("ending" in w and "none" not in w for w in words): bad.append((name, obs, a[0], b[0], words))
        else: total["exit %d in both" % a[0]] += 1
        if "refuse" in sys.argv:
            for all_ in (0, 1):
                for n in range(1, int(a[4].split("requests ")[1].split()[0]) + 1):
                    c = run(p, offer, N=n, ALL=all_); total["refused, exit %d" % c[0]] += 1; claim = b"loom note ending" in c[2] and b"loom note ending none" not in c[2]
                    if c[1] or claim and c[:3] != a[:3] or (not claim and c[0] != 3) or not close(c): bad.append((name, obs, n, all_, c[0], c[2][-200:], c[4]))
print(json.dumps(dict(total)), "bad", len(bad))
for b in bad[:8]: print("  ", b)
