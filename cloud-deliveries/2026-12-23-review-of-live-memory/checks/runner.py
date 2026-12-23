"""Runs one start document on an evaluator image. Author: the reviewer."""
import json, subprocess
def text(doc): return json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
def run(image, doc, observer="ordinary", timeout=60):
    data = text(doc)
    key = doc.get("batch", "E3") + "/" + doc["start"]
    p = subprocess.run([image, key, observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=timeout)
    lines = [json.loads(l) for l in p.stdout.splitlines()]
    return p.returncode, lines, p.stderr.decode(errors="replace"), p.stdout
def envelope(d, profile="a4-live", batch="E3", start="S"):
    """Completes a short document {pool,declarations,admissions,offered,grant,program,selection,context.schedule}."""
    d = json.loads(json.dumps(d))
    pool = d["pool"]
    def label(name, content):  # the pool holds each value once
        for k, v in pool.items():
            if v == content: return k
        assert name not in pool; pool[name] = content; return name
    e = label("e", ["tuple", []]); none = label("none", ["case", "option", 2, 0, e])
    sched = d.get("context", {}).get("schedule", "no-external-interruption")
    entry = d["program"]["entry"]
    return {"admissions": d["admissions"], "batch": batch, "builtin_pool": [e, none], "declarations": d.get("declarations", []),
        "grant": d["grant"], "offered": d["offered"], "pool": pool, "selection": d.get("selection") or [entry, "entry", 1], "start": start,
        "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
                    "export": "b", "program": "P", "schedule": sched, "scope": "serial-root"}, "program": d["program"]}
