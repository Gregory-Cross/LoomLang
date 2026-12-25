"""Make an input with a network that sorts N wires: python3 network.py N   (N at least 2)

Batcher's odd-even merge sort (K. E. Batcher, Sorting networks and their applications, 1968). For 2, 4, 8, ... wires: sort
both halves, then merge them. To merge wires that are STEP apart: merge every second one and the others, each by themselves,
then compare the second wire of the row with the third, the fourth with the fifth, and so on. For another N take the network
of the next such size and leave out every comparator with a wire that isn't there: that is as if those wires held numbers
larger than all others, which never move."""
import json, sys

def merge(low, high, step):
    if low + 2 * step >= high: return [[low, low + step]]
    return (merge(low, high, 2 * step) + merge(low + step, high, 2 * step)
            + [[i, i + step] for i in range(low + step, high - step, 2 * step)])

def sort(low, high):
    if high - low < 2: return []
    middle = (low + high) // 2
    return sort(low, middle) + sort(middle, high) + merge(low, high, 1)

if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].isdecimal() or int(sys.argv[1]) < 2: raise SystemExit(__doc__)
    n = int(sys.argv[1]); size = 2
    while size < n: size *= 2
    network = [c for c in sort(0, size) if c[1] < n]
    print('{"data": %s,\n "grant": {"W": 10000000, "C": 10000000}}' % json.dumps([n, network], separators=(",", ":")).replace(",[[", ", [[", 1))
