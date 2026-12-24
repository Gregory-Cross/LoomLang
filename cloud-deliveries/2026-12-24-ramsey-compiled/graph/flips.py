"""Change one pair of the 42-point graph and say which five points are then all joined or all apart. Own check, by bit masks; B's program isn't used.
  python3 flips.py GRAPHS.json      prints a table of all 861 changes in short, and the first five in increasing order"""
import json, sys
from itertools import combinations
def fives(rows, n=42, k=5):
    """All sets of k points that are pairwise joined, in lexicographic order."""
    out = []
    def go(chosen, left):
        if len(chosen) == k: out.append(tuple(chosen)); return
        while left:
            v = (left & -left).bit_length() - 1; left &= left - 1; go(chosen + [v], left & rows[v])
    go([], (1 << n) - 1); return out
def other(rows, n=42): return [((1 << n) - 1) ^ r ^ (1 << i) for i, r in enumerate(rows)]
def change(rows, a, b):
    r = list(rows); r[a] ^= 1 << b; r[b] ^= 1 << a; return r
def really(rows, points, joined):   # the plain definition, pair by pair
    return len(set(points)) == 5 and all((rows[a] >> b & 1) == (rows[b] >> a & 1) == joined for a, b in combinations(points, 2))
def predict(rows):
    red, blue = fives(rows), fives(other(rows))
    for f in red: assert really(rows, f, 1)
    for f in blue: assert really(rows, f, 0)
    first = (1, red[0]) if red else (2, blue[0]) if blue else (0, ())
    return first, len(red), len(blue)
if __name__ == "__main__":
    rows = next(g["input"][3] for g in json.load(open(sys.argv[1])) if g["name"] == "n42-healthy")
    print("unchanged", predict(rows))
    table = {}
    for a, b in combinations(range(42), 2):
        first, r, l = predict(change(rows, a, b)); table["%d-%d" % (a, b)] = (rows[a] >> b & 1, first[0], first[1], r, l)
    bad = {k: v for k, v in table.items() if v[1]}
    print("changes", len(table), "that spoil the graph", len(bad), "harmless", len(table) - len(bad), "| by adding", sum(v[1] == 1 for v in bad.values()), "by taking away", sum(v[1] == 2 for v in bad.values()))
    json.dump(table, open("flips.json", "w"))
    for k in ("10-31",): print(k, table[k])
    last = max(bad.items(), key=lambda kv: (kv[1][1], kv[1][2])); print("latest found", last)
