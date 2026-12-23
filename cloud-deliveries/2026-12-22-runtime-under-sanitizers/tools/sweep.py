"""A refusal at every step.  python sweep.py CONFIG [--mode M] [--shard i/n] [--what grants,alloc,write] [--set own|repo|FILE...]

For each start, first with a grant that is large enough, to learn the whole price (w,c) and the number of allocations and writes. Then
  grants  every W in 0..w+1 with a full C, every C in 0..c+1 with a full W, and a grid of pairs, which is every pair if both are at most GRID
  alloc   the n-th allocation gives NULL, for every n, and again with every later one refused too
  write   the n-th write to stdout fails, and again takes half, for every n
Each run must pass lab.verdict. The number of paid events must also never decrease when W or C grows.
"""
import argparse, collections, json, random, sys, time
from concurrent.futures import ThreadPoolExecutor
import lab

LINE, GRID, ALLOC, WRITE = 120, 20, 400, 200  # the most points for each axis; below that number every one is taken


def tally(out):
    return sum(b'"debit_attempted":true' in x for x in out.splitlines())


def points(n, most):
    """0..n+1, or if that is too long the ends and an even choice between them."""
    if n + 2 <= most:
        return list(range(n + 2))
    return sorted({*range(most // 3), *range(n - most // 3, n + 2), *(k * n // (most // 3) for k in range(most // 3))})


def full(image, raw, observer, grant):
    count = lab.SCRATCH / f"count-{id(raw)}-{observer}-{random.random()}"
    got = lab.run(image, lab.offer_of(raw, observer, True, grant), most=30_000_000, LOOM_COUNT=count)
    allocations, writes = map(int, count.read_text().split()) if count.exists() else (0, 0)
    count.unlink(missing_ok=True)
    return got, allocations, writes


def sweep(name, raw, config, mode, what, observers=("ordinary",), edits=()):
    kinds, bad, runs = collections.Counter(), [], 0
    image, _ = lab.build(raw, config, mode, edits=edits)
    big = dict(W=10**15, C=10**15)

    def one(offer, tag, **env):
        nonlocal runs
        runs += 1
        got = lab.run(image, offer, **env)
        v = lab.verdict(got)
        kinds[f"{tag.split()[0]} exit {got[0]}" + ("" if got[0] else " " + ("cut" if b'"stop":{"axis"' in got[1] else "whole"))] += 1
        if v:
            bad.append((name, tag, v))
        return got

    for observer in observers:
        got, allocations, writes = full(image, raw, observer, big)
        if got[0] in ("long", "timeout"):  # it never ends, or nearly so: then its own grant is the large one
            big = json.loads(raw)["grant"]
            got, allocations, writes = full(image, raw, observer, big)
        if v := lab.verdict(got):
            bad.append((name, "whole", v)); continue
        pairs = [json.loads(x)["committed_pair"] for x in got[1].splitlines() if b'"kind":"private-event"' in x]
        if "grants" in what and pairs:
            w, c = pairs[-1]
            ws, cs = points(w, LINE), points(c, LINE)
            paid = [tally(one(lab.offer_of(raw, observer, True, dict(big, W=x)), f"W {x}")[1]) for x in ws]
            also = [tally(one(lab.offer_of(raw, observer, True, dict(big, C=x)), f"C {x}")[1]) for x in cs]
            if paid != sorted(paid) or also != sorted(also):
                bad.append((name, "not monotone", str(paid[:20]) + str(also[:20])))
            grid = [(x, y) for x in points(w, GRID) for y in points(c, GRID)]
            for x, y in grid:
                one(lab.offer_of(raw, observer, True, dict(W=x, C=y)), f"WC {x} {y}")
        offer = lab.offer_of(raw, observer, True, big)
        if "alloc" in what:
            for k in points(allocations, ALLOC)[1:]:
                one(offer, f"alloc {k}", LOOM_FAIL_ALLOC=k)
                one(offer, f"allocs {k}", LOOM_FAIL_ALLOC=k, LOOM_FAIL_ALLOC_ON=1)
        if "write" in what:
            for k in points(writes, WRITE)[1:]:
                one(offer, f"write {k}", LOOM_FAIL_WRITE=k)
                one(offer, f"short {k}", LOOM_SHORT_WRITE=k)
    return runs, kinds, bad


def chosen(which):
    if which == "repo":
        from corpus import starts
        for p, raw in starts():
            if len(raw) < 20000:
                yield str(p.relative_to(lab.REPO / "compiler/m2")), raw
    elif which == "own":
        import own
        yield from own.programs()
    else:
        yield which, open(which, "rb").read()


def main():
    a = argparse.ArgumentParser(); a.add_argument("config"); a.add_argument("--mode", default="production"); a.add_argument("--shard", default="0/1")
    a.add_argument("--what", default="grants,alloc,write"); a.add_argument("--set", default="own"); a.add_argument("--jobs", type=int, default=2)
    a.add_argument("--short", action="store_true", help="fewer points for each start: for the repository's many starts")
    a = a.parse_args(); i, n = map(int, a.shard.split("/")); t0 = time.time()
    global LINE, GRID, ALLOC, WRITE
    if a.short: LINE, GRID, ALLOC, WRITE = 24, 5, 30, 10
    total, kinds, bad = 0, collections.Counter(), []

    def job(x):
        try:
            return sweep(*x, a.config, a.mode, a.what)
        except (ValueError, RuntimeError) as e:
            return 0, collections.Counter({"not built": 1}), [(x[0], "build", str(e)[:300])] if isinstance(e, RuntimeError) else []
    todo = [x for k, x in enumerate(chosen(a.set)) if k % n == i]
    with ThreadPoolExecutor(a.jobs) as pool:
        for runs, k, b in pool.map(job, todo):
            total += runs; kinds += k; bad += b
    seen = collections.Counter()
    for b in bad:
        key = b[2].split(": ", 2)[-1][:90]
        seen[key] += 1
        if seen[key] <= 3:
            print(b)
    print(a.config, a.mode, a.set, a.shard, a.what, f"{len(todo)} starts, {total} runs, {len(bad)} bad", dict(sorted(kinds.items())), f"{time.time()-t0:.0f} s")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
