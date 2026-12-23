"""The writer's text that certify.py accepts, run at 6 starts of each of COUNT drawn programs, both observers.  python same.py FIRST COUNT"""
import collections, random, sys
import lab, mutants, programs, random_starts, certify


def one(s):
    d = programs.ALL[s % 4](s % 9) if s % 5 == 0 else random_starts.make(s, ["add", "sub", "compare"], "a3b-pair")
    try:
        c = lab.text(lab.raw(d))
    except ValueError:
        return []
    assert certify.check(d, c)[0]
    return [v for e in mutants.variants(d, random.Random(s), 6) for v in lab.judge(lab.raw(e), c).values()]


if __name__ == "__main__":
    a, n = map(int, sys.argv[1:3]); sys.argv = sys.argv[:1]
    with lab.pool() as p:
        print(dict(collections.Counter(v for r in p.map(one, range(a, a + n), chunksize=8) for v in r)))
