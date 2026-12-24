"""Every suite of run.py on its own, so that one that fails hides no other. python3 -B suites.py TREE EVALUATOR"""
import hashlib, runpy, subprocess, sys
r = runpy.run_path(sys.argv[1] + "/reference/ocaml/run.py"); bad = 0
for suite, (gen, count) in r["SUITES"].items():
    b = b""; n = 0
    for name, observers, *a in gen({}):
        for o in observers:
            data = None
            if a[0] == "program" and len(a[1]) >= 120000: data = bytes.fromhex(a[1]); a = ["program-stdin", str(len(data))]
            b += subprocess.run([sys.argv[2], name, o, *a], input=data, capture_output=True).stdout; n += 1
    ok = (len(b), hashlib.sha256(b).hexdigest()) == r["REFERENCE_RECORDS"][suite][None] and n == count; bad += not ok
    print(suite, n, len(b), "PASS" if ok else "DIFFERENT, bound are %d bytes" % r["REFERENCE_RECORDS"][suite][None][0])
print("suites that differ:", bad)
