"""Lead reviewer's own start, not made with lib.py: the shared tree in the input, main(x) = x. Usage: lead_check.py EVALUATOR"""
import json, subprocess, sys
for d in (8, 14, 15, 16):
    pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v0": 1} | {f"v{i}": ["tuple", [f"v{i-1}"] * 2] for i in range(1, d + 1)}
    doc = {"admissions": {"h0": f"v{d}"}, "batch": "E3", "builtin_pool": ["e", "none"], "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "declarations": [], "grant": {"C": 0, "W": 2}, "offered": ["h0"], "pool": pool, "program": {"definitions": {"m": {"parameters": ["x"], "root": "n", "sites": {"n": ["local", "m.x"]}}}, "entry": "m"}, "selection": ["m", "n", 1], "start": "T"}
    t = json.dumps(doc, ensure_ascii=False, separators=(",", ":")); r = subprocess.run([sys.argv[1], "E3/T", "ordinary", "program", t.encode().hex()], capture_output=True, timeout=60)
    last = json.loads(r.stdout.splitlines()[-1]) if r.stdout else {}
    n = r.stdout.count(b'"construction-slot"') + r.stdout.count(b'"construction-header"') + r.stdout.count(b'"natural-payload"')
    print("d", d, "start", len(t), "bytes; exit", r.returncode, "; output", len(r.stdout), "bytes; accesses", n, "expected", 4 * 2 ** d - 3, "; grant [2,0]", "; stop" if b'"stop":{' in r.stdout else "", r.stderr[:120].decode())
