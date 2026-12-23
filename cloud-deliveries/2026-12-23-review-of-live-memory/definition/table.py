from lib import *; from programs import P
cols = [("S/room/with", {}), ("a=read", dict(hold="read")), ("a=wait", dict(hold="wait")), ("last-place names go", dict(tail="names")), ("last-place jumps", dict(tail="all")),
        ("b=none", dict(rooms="none")), ("b=one", dict(rooms="one")), ("b=site", dict(rooms="site")), ("c=without", dict(check="without")),
        ("read+without", dict(hold="read", check="without")), ("read+site", dict(hold="read", rooms="site")), ("read+site+without", dict(hold="read", rooms="site", check="without"))]
print("program | evaluator | W | C | " + " | ".join(c for c, _ in cols))
for name, (d, v) in P.items():
    o = official(d, "main", v); m = [model(d, "main", v, **k) for _, k in cols]
    assert o["largest"] == m[0], (name, o["largest"], m[0])
    p = [l["committed_pair"] for l in o["lines"] if "committed_pair" in l][-1]
    N = o["largest"]; low = official(d, "main", v, L=N - 1); ok = official(d, "main", v, L=N, W=p[0], C=p[1])
    assert low["out"] == {**low["out"], "stop": {"axis": "live"}} and ok["out"] == o["out"], name
    print(name, "|", N, "|", p[0], "|", p[1], "|", " | ".join(map(str, m)), "| rooms", {k: room(x) for k, x in d.items()}, str(o["out"].get("result"))[:40])
