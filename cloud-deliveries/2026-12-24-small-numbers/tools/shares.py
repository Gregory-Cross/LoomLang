"""Shares of the time by the reason that keeps a number small. env S. argv: list, out.json"""
import json, os, pathlib, subprocess, sys, collections; S = pathlib.Path(os.environ["S"]); sys.path[:0] = [str(S/"w"), str(S/"d/2026-12-24-bare-time/tools")]
import run as R, bounds
NAT = {"add","sub","mul","divmod","shl","shr","and","or","xor","length"}
from concurrent.futures import ThreadPoolExecutor
def one(row):
    n, p = row; f = S/"exe/tick"/n.replace("/", "+")
    if not (f/"program").exists(): return n, None
    out = f/"ticks"; r, w = os.pipe()
    q = subprocess.run([str(f/"program")], input=R.offer(p), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env={"LOOM_M1_READY": str(w), "LOOM_TICKS": str(out)}, pass_fds=(w,)); os.close(r); os.close(w)
    assert q.returncode == 5, q
    b = bounds.Bounds(json.loads(pathlib.Path(p).read_bytes())); t = collections.Counter(); c = collections.Counter(); wide = collections.defaultdict(int); bad = []; sites = {}
    for l in out.read_text().splitlines():
        site, ticks, k, a0, a1, a2 = l.split(); d, o = site.rsplit(".", 1); ticks, k = int(ticks), int(k); a = [int(a0), int(a1), int(a2)]
        if o == "entry" and (d, o) not in b.reached: t["entry"] += ticks; c["entry"] += k; continue
        e = b.defs[d]["sites"][o]; op = e[1] if e[0] == "prim" else e[0]
        if op in NAT:
            if op == "divmod": vs = [("F", site, 0), ("F", site, 1)]; ws = a[1:]
            else: vs = [("S", d, o)]; ws = a[:1]
            why = max(b.reason(v) for v in vs); top = max(ws)
            for v, x in zip(vs, ws):
                u = b.ub.get(v, (-1, 0))[0]
                if u is not None and x > max(u, 0).bit_length() and x > 1: bad.append((site, x, u))
            cls = why if why != "D" else "D small" if top <= 63 else "D large"; wide[cls] = max(wide[cls], top)
        elif op == "compare":
            ks = [b.reason(("S", d, x)) for x in e[2]]; cls = "compare " + ("known" if "D" not in ks else "unknown")
        else: cls = op
        t[cls] += ticks; c[cls] += k; sites[site] = (cls, op, ticks, k, a)
    assert not bad, (n, bad[:5])
    return n, {"ticks": t, "count": c, "wide": dict(wide), "sites": sites}
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as x: got = dict(x.map(one, R.rows(sys.argv[1])))
    json.dump(got, open(sys.argv[2], "w")); show = ["A","B","C","D small","D large","compare known","compare unknown","call","local","literal","get","tuple","case"]
    print("| run | " + " | ".join(show) + " |"); 
    for n, g in got.items():
        if not g: print("|", n, "| not compiled |"); continue
        s = sum(g["ticks"].values()); m = sum(g["count"].values()); print("|", n, m, "|", " | ".join("%.0f / %.0f" % (100 * g["count"].get(k, 0) / m, 100 * g["ticks"].get(k, 0) / s) for k in show), "|", g["wide"])
