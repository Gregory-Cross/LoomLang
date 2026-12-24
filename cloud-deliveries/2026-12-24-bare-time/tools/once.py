"""One run of each long start, up to a limit of seconds. argv: build, seconds"""
import sys, subprocess, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import run as R
from concurrent.futures import ThreadPoolExecutor
def go(x):
    n, p = x
    try: t, c, e, said = R.run(["timeout", sys.argv[2], str(R.S/"exe"/sys.argv[1]/n/"program")], R.offer(p))
    except Exception as x: return n, repr(x)
    return n, round(t, 3), e, said.decode()[-400:].replace("\n", " | ")
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(go, R.rows("long.tsv")): print(*r, flush=True)
