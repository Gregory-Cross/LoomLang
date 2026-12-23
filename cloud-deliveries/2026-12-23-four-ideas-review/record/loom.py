"""Builds starts of edition 3 and runs them on a built reference evaluator (path in LOOM_IMAGE). Records are streamed: only sizes and a few members stay."""
import json, os, subprocess, sys
sys.set_int_max_str_digits(0)
IMG = os.environ["LOOM_IMAGE"]
def start(defs, entry, pool, offered, W, C, decl=(), builtin=(), profile="a3b-pair", sel=None):
    for n, f in defs.items():       # a binder is written with its definition: d.p
        for x in f["sites"].values():
            if x[0] == "local" and "." not in x[1]: x[1] = n + "." + x[1]
    d = {"admissions": {"h0": offered}, "batch": "B", "builtin_pool": list(builtin), "context": {"admission": "A0", "admission_map": "M",
         "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b", "program": "P",
         "schedule": "no-external-interruption", "scope": "serial-root"}, "declarations": [list(x) for x in decl], "grant": {"C": C, "W": W},
         "offered": ["h0"], "pool": pool, "program": {"definitions": defs, "entry": entry},
         "selection": sel or [entry, "entry", 1], "start": "S"}
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
def run(doc, limit=600_000_000):
    """-> sizes: per line kind bytes and count, longest event line, last committed pair, projection"""
    p = subprocess.Popen([IMG, "B/S", "ordinary", "program-stdin", str(len(doc))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(doc); p.stdin.close()
    r = {"start": len(doc), "total": 0, "events": 0, "longest": 0, "kinds": {}, "pair": None, "proj": None}
    for l in p.stdout:
        r["total"] += len(l)
        if r["total"] > limit: p.kill(); r["capped"] = True; break
        k = "public-projection" if b'"kind":"public-projection"' in l else "private-event" if b'"kind":"private-event"' in l else "other"
        a = r["kinds"].setdefault(k, [0, 0]); a[0] += 1; a[1] += len(l)
        if k == "private-event":
            r["events"] += 1; r["longest"] = max(r["longest"], len(l))
            i = l.find(b'"committed_pair":['); r["pair"] = json.loads(l[i+17:l.find(b"]", i)+1])
        if k == "public-projection" and len(l) < 30_000_000: r["proj"] = json.loads(l)
    e = p.stderr.read(400); r["exit"] = p.wait()
    if r["exit"]: r["err"] = e.decode(errors="replace")
    return r
