"""Re-scores the stored evaluator results of rand_diff.py (no new evaluator run) against a planted oracle fault or meter fault,
to show that the random test can fail; also tallies the wrong-shape classes covered.
Run: python3 -B rescore.py PROGRAM.json RAND.jsonl N SEED"""
import sys, json, random, collections
import rand_diff as R
from e3model import *
if __name__ == "__main__":
    t = json.load(open(sys.argv[1])); pool = literal_pool(t)
    rows = [json.loads(l) for l in open(sys.argv[2])]
    r = random.Random(int(sys.argv[4])); cases = [R.make(r) for _ in range(int(sys.argv[3]))]
    assert all((show(x) if not isinstance(x, int) else x) == row["arg"] and op == row["op"] for (op, x, cl), row in zip(cases, rows))
    tally = collections.Counter(c for _, _, cl in cases for c in cl)
    print("argument classes:", dict(sorted(tally.items())))
    succ = collections.Counter()
    for (op, x, cl), row in zip(cases, rows):
        if any(c.startswith("W") for c in cl) and row["ref"].startswith("qout.0"): succ[(op, tuple(c for c in cl if c != "ok"))] += 1
    print("success answers (qout.0) on a wrong-shaped argument:", dict(succ))
    for fault in ("read-rejects-unreduced", "status-ignores-gcd", "checker-skips-bezout"):
        R.FAULT = fault; bad = 0
        for (op, x, cl), row in zip(cases, rows):
            o = R.oracle(op, x); want = str(o) if isinstance(o, int) else show(o)
            bad += want != row["ref"]
        print("planted oracle fault %-24s -> mismatches %d" % (fault, bad))
    R.FAULT = None
    for fault in ("compare-no-scan", "tuple-no-plus1"):
        bad = 0
        for (op, x, cl), row in list(zip(cases, rows))[:400]:
            m = Meter(t["program"], fault); m.run("main", Case("qcmd", R.OPS.index(op), x), pool)
            bad += [m.W, m.C] != row["ref_pair"]
        print("planted meter fault %-16s on first 400 -> price mismatches %d" % (fault, bad))
