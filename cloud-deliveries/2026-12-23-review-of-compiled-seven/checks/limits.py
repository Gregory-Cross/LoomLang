"""The places where the image may end otherwise than the evaluator: is a wrong line ever written there?   python3 -B limits.py [NAME ..]
With names: those cases alone, one observer, and up to 25 minutes for the evaluator, whose time grows with the square of the length (200,000 digits: 7 seconds).
Asked of each run: the records are equal; or the image ends with exit 3, names a limit, has closed its account, and what it has written is whole lines, the
first ones of the evaluator's record, without the last line (the projection)."""
import collections, json, sys
from concurrent.futures import ProcessPoolExecutor
import both, programs


def shifts(name, x, y, W, C, op="shl", stop=None):
    d = programs.start(name, programs.numbers([x, y]), {"r": ["prim", op, ["g0", "g1"]], **programs.slot(0), **programs.slot(1)}, grant={"W": W, "C": C})
    if stop: d["context"]["schedule"] = {"selection": ["d", "r", 1], "after": stop, "cause": "timer"}
    return name, d


def chain(name, x, y, times, W, C):
    """((x << y) << y) .. : what is already spent grows"""
    sites = {}
    for k in range(times):
        g, h = f"a{k}", f"b{k}"
        sites["r" if k == 0 else f"m{k}"] = ["prim", "shl", [f"m{k+1}" if k + 1 < times else "x0", h]]; sites[h] = ["get", h + "l", h + "c"]; sites[h + "l"] = ["local", "d.p"]; sites[h + "c"] = ["literal", "i1"]
    sites |= {"x0": ["get", "x1", "x2"], "x1": ["local", "d.p"], "x2": ["literal", "i0"]}
    return name, programs.start(name, programs.numbers([x, y]), sites, grant={"W": W, "C": C})


def twice(name, x, y, op, z, W, C):
    """(x << y) op z: the long number becomes an operand"""
    s = {"r": ["prim", op, ["m", "g2"]], "m": ["prim", "shl", ["g0", "g1"]], **programs.slot(0), **programs.slot(1), **programs.slot(2)}
    return name, programs.start(name, programs.numbers([x, y, z]), s, grant={"W": W, "C": C})


def cases():
    big = 2**80
    for b in (61, 62, 63, 64, 65, 66, 90):
        y = 2**(b - 1)
        for W in (2**(b - 3), 2**(b - 2) + 2, 2**(b - 2) + 3, 2**(b - 2) + 4, 2**(b - 1) + 3, 2**b, 2**(b + 2), big):
            for x in (0, 1, 5): yield shifts(f"amount-{b}-{x}-{W}", x, y, W, 7)
        yield shifts(f"amount-{b}-far-right", 5, y, big, 7, "shr")
        for stop in ("before-quote", "hold", "commit"): yield shifts(f"amount-{b}-{stop}", 0, y, big, 7, stop=stop)
    for k in (1, 2, 3, 4, 5): yield chain(f"spent-{k}", 0, 2**61, k, big, 9)
    for y in (1999997, 1999998, 1999999, 2000000, 2000001, 3000000):
        yield shifts(f"length-{y}", 1, y, 10**8, 10**8); yield shifts(f"length-{y}-short", 1, y, 10**8, 100)
        for stop in ("before-quote", "hold", "commit"): yield shifts(f"length-{y}-{stop}", 1, y, 10**8, 10**8, stop=stop)
    for y in (100000, 1000000, 1500000, 1536000, 1537000, 1540000, 1600000): yield shifts(f"length-{y}", 1, y, 10**8, 10**8)
    yield twice("half-million-divided", 3, 500000, "divmod", 2**70 + 1, 10**10, 10**8)
    yield twice("million-by-one", 3, 1000000, "divmod", 1, 10**10, 10**8)
    yield twice("million-and", 3, 1000000, "and", 7, 10**10, 10**8)
    yield twice("million-times", 3, 1200000, "mul", 2**900001 - 1, 10**14, 10**9)
    yield shifts("exit-four", 1, 9 * 10**6, 10**9, 10**9)


NAMES = sys.argv[1:]


def look(case):
    name, d = case; out = []
    for m, o in list(zip(both.MODES, both.OBSERVERS))[:1 if NAMES else 2]:
        e, c = both.evaluated(d, o, 1500 if NAMES else 3), both.compiled(both.image(d, m), d, o, 25)
        f = both.difference(e, c); l = c[3]
        if not f: out.append((name, o, "equal, exit %s" % c[0], "")); continue
        if e[0] == "time": out.append((name, o, f"not judged, the evaluator takes too long; the image: exit {c[0]} {c[2].strip()}", "")); continue
        whole = c[1].endswith(b"\n") or not c[1]; first = e[1].startswith(c[1])
        last = b'"projection"' not in c[1]
        ok = c[0] == 3 and c[2].strip() and whole and first and last and l and l["blocks_allocated"] == l["blocks_freed"]
        out.append((name, o, f"exit {e[0]} there, exit 3 here: {c[2].strip()}" if ok else "WRONG", "" if ok else f"{e[0]} {e[2][:80]} / {c[0]} {c[2][:80]} {whole} {first} {last} {f[:300]}"))
    return out


if __name__ == "__main__":
    total, names, wrong = collections.Counter(), collections.defaultdict(list), []
    with ProcessPoolExecutor(3) as ex:
        for rows in ex.map(look, [c for c in cases() if not NAMES or c[0] in NAMES]):
            for n, o, how, why in rows:
                total[how] += 1; names[how].append(n)
                if why: wrong.append((n, o, why))
    for k, n in total.most_common(): print(f"{n:5} {k}\n      ", " ".join(dict.fromkeys(names[k]))[:900])
    print("WRONG:", len(wrong)); [print("  ", *w) for w in wrong[:6]]
