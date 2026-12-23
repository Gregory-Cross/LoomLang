"""a4_nat.c against judge.py, in all builds. Run: python3 -B compare.py SCRATCH_FOLDER [--quick]"""
from multiprocessing import Pool
from pathlib import Path
import collections
import subprocess
import sys

import build
import judge


def one(job):
    k, folder, quick = job
    name, D, command, prices = build.VARIANTS[k]
    corpus, _ = judge.corpus(D, quick)
    if prices:
        corpus = [t for t in corpus if t[0].startswith("price")]
    place = Path(folder) / ("build-%d" % k)
    driver = build.program(place, command, build.objects(place, command))
    got, end = build.ask(driver, [t[1] for t in corpus])
    wrong = []
    for t, g in zip(corpus, got):
        field = judge.differs(t[1], g, t[2], build.WATCH in command)
        if field:
            wrong.append("%s, %s\n    in   %.300s\n    C    %.600s\n    want %.600s" % (t[0], field, t[1], g, t[2]))
    if end or len(got) != len(corpus):
        wrong.append("%s after %d of %d lines" % (end, len(got), len(corpus)))
    return name, D, len(corpus), wrong


def main():
    folder, quick = sys.argv[1], "--quick" in sys.argv
    for c in ("gcc", "clang"):
        print(subprocess.run([c, "--version"], capture_output=True, text=True).stdout.split("\n")[0])
    with Pool(4) as pool:
        waiting = pool.imap(one, [(k, folder, quick) for k in range(len(build.VARIANTS))], chunksize=1)
        corpora = pool.starmap_async(count, [(64, quick), (32, quick)])
        bad = 0
        for name, D, n, wrong in waiting:
            print("%-40s size_t %d: %7d questions, %s" % (name, D, n, "all agree" if not wrong else "%d DIFFER" % len(wrong)), flush=True)
            for w in wrong[:3]:
                print("  " + w)
            bad += len(wrong)
        print("%-40s NOT RUN: this machine's clang has no address checker" % "clang, address")
        (families, ends, steps), (families32, _, _) = corpora.get()
    print("\nQuestions by family (size_t 64, size_t 32):")
    for f in families:
        print("  %-44s %7d %7d" % (f, families[f], families32[f]))
    print("Answers by kind (size_t 64):")
    for f, n in sorted(ends.items()):
        print("  %-44s %7d" % (f, n))
    print("Steps of the add-back family by kind, counted by a model in Python:")
    for f, n in sorted(steps.items()):
        print("  %-44s %7d" % (f, n))
    assert all(steps[s] > (20 if quick else 1000) for s in ("estimate plain, lowered", "estimate plain, added back", "estimate capped")), "the family misses a branch"
    known(quick)
    sys.exit(bad > 0)


def count(D, quick):
    corpus, steps = judge.corpus(D, quick)
    ends = collections.Counter()
    for _, line, want in corpus:
        kind, op = line.split()[:2]
        head = want.split(" ;")[0].split()
        ends[{"p": "price", "v": "whole operation", "m": "misuse"}[kind] + ", " + judge.NAMES[int(op)] + ", " +
             ("beyond the limits" if head[0] == "LIMIT" else "certified" if head[0] == "CERTIFIED" else "row " + ("one", "zero divisor", "short", "funded")[int(head[0])])] += 1
    return collections.Counter(t[0] for t in corpus), ends, steps


def known(quick):
    """Two checks of the judge itself: prices printed in the division report, and the sets of widths against all small operands."""
    for (a, b), (T, gamma, w) in {(100, 100): (173, 1013, 1490), (100, 99): (172, 1605, 2080), (100, 50): (123, 15913, 16290), (100, 1): (66, 1409, 1680), (1000, 999): (1096, 16005, 20104)}.items():
        line = judge.price(judge.DIVMOD, a, b, 0, 9, 64).split()
        assert (int(line[6]), int(line[7]), int(line[8])) == (T, gamma, w), (a, b)
    print("The judge gives the five prices of the division report's table.")
    n, loose = judge.sets_against_values(4 if quick else 6)
    print("Sets of widths against every pair of operands below 2^%d (shift amounts below 32), %d rows of widths: every width that occurs is in its set." % (4 if quick else 6, n))
    print("Sets with members that never occur: " + "; ".join("%s (%d,%d) %s" % (op, a, b, ",".join(map(str, s))) for op, a, b, s in loose))


if __name__ == "__main__":
    main()
