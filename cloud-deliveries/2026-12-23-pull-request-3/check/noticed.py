"""Which planted faults do the drawn programs notice? python3 -I -B noticed.py PROGRAMS PROGRAM...   (the first PROGRAM should be the unchanged one)"""
import json, multiprocessing, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c, drawn

kept = []


def gather(seed):
    out, real = [], c.reference
    def reference(t, o, *more):
        a = real(t, o, *more)
        out.append((t, o, json.dumps(a[0])))
        return a
    c.reference = reference
    try:
        drawn.judge(seed)
    finally:
        c.reference = real
    return out


def ask(job):
    p, (t, o, due) = job
    return json.dumps(c.rust(t, o, p)) != due


if __name__ == "__main__":
    with multiprocessing.Pool(int(os.environ.get("JOBS", "4"))) as pool:
        cases = [x for some in pool.imap(gather, range(int(sys.argv[1])), 8) for x in some]
        print(len(cases), "runs")
        for p in sys.argv[2:]:
            print("%6d differ  %s" % (sum(pool.imap_unordered(ask, ((p, x) for x in cases), 64)), p.split("/")[-1]))
