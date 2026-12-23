"""How many bytes does one open call take?   python3 -B frames.py [FILTER]
For the stored starts of all editions, for the contributor's shelf and certificates and for programs.py: the frames of the generated functions, by gcc's
own report, for Linux and for Windows x64, compiled with the repository's flags. Both build modes. Only sizing: nothing runs."""
import collections, concurrent.futures, glob, hashlib, json, re, statistics, sys
from pathlib import Path
import lab, programs


def stored():
    """(profile, name, document) of each start that the repository has; one per program and profile."""
    root, seen = lab.TREE, set()
    whole = lambda x: isinstance(x, dict) and {"program", "context", "pool"} <= set(x)
    for name in sorted(glob.glob(f"{root}/compiler/m2/**/*.json", recursive=True) + glob.glob(f"{root}/reference/ocaml/*.json")):
        try:
            d = json.load(open(name, encoding="utf-8"))
        except (ValueError, UnicodeError):
            continue
        waiting = [([], d)]
        while waiting:
            path, x = waiting.pop()
            if whole(x):
                profile = x["context"].get("descriptors", {}).get("profile") if isinstance(x["context"], dict) else None
                key = (profile, json.dumps(x["program"], sort_keys=True))
                if key not in seen:
                    seen.add(key)
                    yield profile, Path(name).name + "/" + "/".join(map(str, path)), x
            elif isinstance(x, (list, dict)) and len(path) < 3:
                waiting += [([*path, k], y) for k, y in (x.items() if isinstance(x, dict) else enumerate(x)) if isinstance(y, (list, dict))]


def measure(row):
    profile, name, d = row
    out = []
    try:
        data = lab.raw(d)
        calls = lab.a1_bundle.generated(data)
        import calls as C
        cells = {}
        if (tree := C.lowered(data)):
            cells = {("root" if f == 0 else "definition_%d" % f): (len(x.parameters), x.cells) for f, x in enumerate(tree[0])}
            cells["definition_0"] = cells["root"]
        for mode in lab.MODES:
            units, _ = lab.a1_bundle.bundle(data, mode, None, 1 if mode == "development" else 0)
            for system, tool in (("linux", lab.CC), ("windows", lab.WIN)):
                got = lab.sizes({n: re.sub(rb"\bfar\b", b"far_", b) for n, b in units.items()}, tool); got.pop("fill", None)  # see windows.py
                # The frames that can stand on a cycle of calls: only they can be open without end.
                reach = lambda f, met: met if f in met else set().union({*met, f}, *(reach(g, met | {f}) for g in calls.get(f, []))) if len(met) < 12 else met
                round_ = [f for f in got if any(f in reach(g, set()) for g in calls.get(f, []))]
                out.append((mode, system, got, round_))
    except Exception as why:
        return profile, name, type(why).__name__ + " " + str(why)[:100], {}
    return profile, name, out, cells


def main():
    rows = [r for r in stored() if not sys.argv[1:] or sys.argv[1] in str(r[0])]
    rows += [("a3b-pair", "programs.py/" + f, g(5)) for f, g in {**programs.FAMILIES, "tree": programs.tree, "loop": programs.loop, "nothing": programs.nothing}.items()]
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        results = list(pool.map(measure, rows, chunksize=8))
    refused = collections.Counter(r[0] for r in results if type(r[2]) is str)
    print(len(rows), "programs,", sum(refused.values()), "refused by the compiler:", dict(refused))
    table = collections.defaultdict(list)
    fit = collections.defaultdict(list)
    for profile, name, out, cells in results:
        if type(out) is str:
            continue
        for mode, system, got, cyclic in out:
            for f, size in got.items():
                table[profile, system, mode, "all"].append((size, name + ":" + f, cells.get(f)))
                if f in cyclic:
                    table[profile, system, mode, "on a cycle"].append((size, name + ":" + f, cells.get(f)))
                if f != "root" and f in cells:
                    fit[system, mode].append((size, *cells[f]))
    print("%-14s %-8s %-12s %-11s %6s %6s %6s %6s  %s" % ("profile", "system", "mode", "functions", "count", "least", "median", "most", "the largest is"))
    for key, v in sorted(table.items(), key=str):
        v.sort(key=lambda x: x[0]); s = [x[0] for x in v]
        print("%-14s %-8s %-12s %-11s %6d %6d %6d %6d  %s %s" % (*key, len(s), s[0], statistics.median_low(s), s[-1], v[-1][1][-60:], v[-1][2]))
    print("\nframe of a definition minus 24 bytes for each cell: least, median, most")
    for key, v in sorted(fit.items()):
        rest = sorted(size - 24 * cells for size, _, cells in v)
        print("%-8s %-12s %5d functions %5d %5d %5d" % (*key, len(rest), rest[0], statistics.median_low(rest), rest[-1]))


if __name__ == "__main__":
    main()
