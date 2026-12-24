"""The same starts with the evaluator's real numbers, on the real evaluator. python3 -I -B real_numbers.py LIMITS.py EVALUATOR"""
import concurrent.futures as cf, runpy, sys, time
from pathlib import Path
L = runpy.run_path(sys.argv[1]); REAL = {4096: 8_000_000, 14: 64, 24: 100_000, 8: 4_004, 30: 200_000, 9: 128}
SLOW = {"contexts of argument forms": "100,000 definitions need more than 8,000,000 bytes", "places on b8-pair": "the run at the limit takes longer than a minute"}
def one(x):
    name, n = x; t = time.monotonic()
    try: code, out, err = L["ask"](Path(sys.argv[2]).resolve(), L["CASES"][name][1](n), "ordinary")
    except Exception as e: return name, n, type(e).__name__, "", "", 0
    return name, n, code, len(out), (err.strip()[-150:] or ("CAPPED" if b"CAPPED" in out else out.splitlines()[-1][:0].decode() + "no word")), round(time.monotonic() - t, 1)
for name, why in SLOW.items(): print(name, "| NOT RUN:", why)
with cf.ThreadPoolExecutor(4) as p:
    for r in p.map(one, [(n, REAL[c[0]] + j) for n, c in L["CASES"].items() if n not in SLOW for j in (-1, 0, 1)]): print(*r, sep=" | ")
