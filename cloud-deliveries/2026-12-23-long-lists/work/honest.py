"""honest.py: does the price of put and get cover what a build has to do, whoever holds the old tuples?
A build is played here that keeps a tuple as a Braun tree, lazily over a flat one. Its steps and cells are counted.
Beside it a build that writes in place when it is alone and copies otherwise."""
import random, sys
bits = lambda n: max(1, n.bit_length())
FAULT = sys.argv[1] if len(sys.argv) > 1 else ""
class Node:
    __slots__ = "member left right".split()
    def __init__(s, m, l, r): s.member, s.left, s.right = m, l, r
class Tup:                      # length and a branch: None, a Node, or (flat tuple, q, s) for its members at q, q+s, q+2s, ...
    def __init__(s, j, top): s.j, s.top = j, top
def flat(xs): return Tup(len(xs), (tuple(xs), 0, 1) if xs else None)
def open_(b):                   # one look at a branch: member, left, right
    if type(b) is Node: return b.member, b.left, b.right
    xs, q, s = b; f = lambda k: (xs, k, 2 * s) if k < len(xs) else None
    return xs[q], f(q + s), f(q + 2 * s)
def get(t, i):
    steps, b, k = 1, t.top, i + 1          # the header
    for _ in range(bits(k) - 1):
        _, l, r = open_(b); steps += 1; b = r if k & 1 else l; k >>= 1
    return open_(b)[0], steps + 1
def put(t, i, v):
    way, b, k, steps = [], t.top, i + 1, 1
    if FAULT == "copy":                      # the planted fault: always copy the whole tuple
        xs = members(t); xs[i:i + 1] = [v]; return flat(xs), 2 + len(xs), 1 + len(xs)
    for _ in range(bits(k) - 1):
        m, l, r = open_(b); way.append((m, l, r, k & 1)); steps += 3; b = r if k & 1 else l; k >>= 1
    _, l, r = open_(b) if b is not None else (None, None, None)
    new = Node(v, l, r); steps += 3; cells = 4  # the last node and the header
    for m, l, r, right in reversed(way): new = Node(m, l, new) if right else Node(m, new, r); cells += 3
    return Tup(max(t.j, i + 1), new), steps + 1, cells
def members(t): return [get(t, i)[0] for i in range(t.j)]
def width(v): return bits(v) if type(v) is int else 1
def trial(seed, ops):
    r = random.Random(seed); start = [r.randrange(99) for _ in range(r.choice([0, 1, 2, 5, 31, 200]))]
    versions = [(flat(start), start)]; worst = [0, 0, 0]
    for _ in range(ops):
        t, xs = r.choice(versions) if r.random() < .5 else versions[-1]
        if r.random() < .5 and xs:
            i = r.randrange(len(xs)); v, s = get(t, i); assert v == xs[i]; worst[2] = max(worst[2], s / (2 + bits(i)))
        else:
            i = r.randrange(len(xs) + 1) if r.random() < .6 else len(xs); v = r.randrange(1000)
            n, s, c = put(t, i, v); ys = xs[:i] + [v] + xs[i + 1:]; versions.append((n, ys))
            worst[0] = max(worst[0], s / (4 * bits(i) + width(v) + 5)); worst[1] = max(worst[1], c / (1 + 3 * bits(i + 1)))
    for t, xs in versions[::max(1, len(versions) // 20)]: assert members(t) == xs and t.j == len(xs)
    return worst
w = [max(x) for x in zip(*(trial(s, 400) for s in range(300)))]
print("300 random histories of 400 steps, half of them from an old version: worst steps/work of put, cells/construction of put, steps/work of get:", [round(x, 3) for x in w])
def in_place(n, k, held):       # cells written by the build that reuses memory when it is alone
    return sum(n + 1 if held else 1 for _ in range(k))
print("k = n changes to one tuple of n places: cells of the in-place build if alone / if the old one is held, and cells of the tree, the same for both, with the construction paid")
for n in (16, 256, 4096, 65536):
    t = flat(range(n)); c = p = 0
    for i in range(n): _, _, x = put(t, i, 0); c += x; p += 1 + 3 * bits(i + 1)
    print(f"  n={n:6}  alone {in_place(n, n, 0):8}  held {in_place(n, n, 1):12}  tree {c:9}  paid {p:9}")
sys.exit(any(x > 1 for x in w))
