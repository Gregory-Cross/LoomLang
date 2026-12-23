"""Unsigned wraps and narrowing conversions, which C defines but which can still be a lost number.  python wraps.py
Runs a part of the starts in the build clang-int and lists each text of a line once, with the number of starts that reach it."""
import collections, re, time
from concurrent.futures import ThreadPoolExecutor
import lab, own, corpus


def main():
    t0, places = time.time(), collections.Counter()
    jobs = [x for k, x in enumerate((p.name, r) for p, r in corpus.starts()) if k % 6 == 0] + list(own.programs())
    jobs += [x for x in own.large() if any(w in x[0] for w in ("1000 digits", "beyond 64", "in a word", "grant"))]

    def one(x):
        try:
            image, _ = lab.build(x[1], "clang-int")
            offer = lab.offer_of(x[1], "linked-exact", True)
        except ValueError:
            return set()
        err = lab.run(image, offer)[2].decode(errors="replace")
        found = set()
        for m in re.finditer(r"(/\S+/([a-z0-9_]+\.[ch])):(\d+):\d+: runtime error: (.*)", err):
            line = open(m[1]).read().splitlines()[int(m[3]) - 1].strip()
            found.add((m[2], re.sub(r"\d+", "#", line) if m[2] == "program.c" else line, "product" if " * " in m[4] else "difference" if " - " in m[4] else m[4]))
        return found
    with ThreadPoolExecutor(2) as pool:
        for found in pool.map(one, jobs):
            places.update(found)
    for (where, line, what), n in sorted(places.items()):
        print(n, where, what, '|', line[:150])
    print(len(jobs), "starts", f"{time.time()-t0:.0f} s")


main()
