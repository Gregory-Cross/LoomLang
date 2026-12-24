"""image16.py FIRST LAST: the check of the image on the assembly text that WINGCC makes of draw.py's programs, at -O0. How many are taken, and why not. Also the
largest frame of a driver, from GCC's own report."""
import collections, concurrent.futures as cf, json, sys
import draw, lab


def one(seed):
    data = lab.data_of(draw.make(seed))
    try:
        said = lab.checked(data)
    except Exception as e:
        return seed, "%s: %s" % (type(e).__name__, str(e)[:120])
    return seed, "; ".join(sorted({x.split(" [")[0] for x in said.values()})) or "taken"


if __name__ == "__main__":
    with cf.ProcessPoolExecutor(3) as pool:
        rows = list(pool.map(one, range(int(sys.argv[1]), int(sys.argv[2]) + 1), chunksize=4))
    print(json.dumps(dict(tree=lab.TREE.name, programs=len(rows), said=collections.Counter(x for _, x in rows), first=[r for r in rows if r[1] != "taken"][:3])))
