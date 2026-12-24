"""tell.py DIR GROUP...: are the answers of the old reader, of the delivered one (his) and of the mended one (new) the same, how many of which kind, and the times."""
import collections, re, statistics, sys
from pathlib import Path
d, bad = Path(sys.argv[1]), 0
for g in sys.argv[2:]:
    o, h, n = ((d / f"out/{g}.{x}").read_bytes().split(b"\n")[:-1] for x in ("old1", "his1", "new1"))
    names = (d / f"docs/{g}.tsv").read_text().split("\n")[:-1]; assert len(o) == len(h) == len(n) == len(names) > 0
    diff = [a for a, x, y, z in zip(names, o, h, n) if not x == y == z]; bad += len(diff)
    def kind(l):
        l = l.decode()
        if l.startswith("refused"): return "document error"
        head = re.split(r" (?:no start|start) ", l, maxsplit=1)
        if re.match(r'document \("(?:[^"\\]|\\.)*",\s+\(\{[^}]*\}, \d+\),\s+\[\s*"', l): return "grounds against entry"
        return "no start: " + l.rsplit(" no start ", 1)[1][:60] if " no start " in l else "a start"
    why = collections.Counter(re.sub(r"(site|binder|entry|definition|operation|member|parameter|label|scope at|node at|arity at|branch at|named as a site in) \S+", r"\1 …", l.decode()[8:]) for l in o if l.startswith(b"refused"))
    print(f"{g}: {len(o)} documents, {len(diff)} differ {diff[:3]}\n   {dict(collections.Counter(map(kind, o)))}; {len(why)} texts of refusal")
    print("   answers that name a used-up bound:", sum(b"reader fuel" in x for x in h), sum(b"no round left" in x for x in n))
    t = {x: [int(v) for v in (d / f"out/{g}.{x}.ns").read_text().split()] for x in ("old1", "old2", "his1", "his2", "new1", "new2")}
    print("   ms in all, twice each: " + ", ".join(f"{x} {sum(t[x+'1'])/1e6:.0f} {sum(t[x+'2'])/1e6:.0f}" for x in ("old", "his", "new")))
sys.exit(bad != 0)
