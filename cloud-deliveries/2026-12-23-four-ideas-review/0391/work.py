"""Question 4: steps of the writer, equal bodies with different names, depth 100,000. Usage: work.py STUDY_DIR"""
import resource, sys, time
sys.path.insert(0, sys.argv[1])
import answer, own
resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))

def steps(st, roots):
    n = [0]
    def look(name, back): n[0] += 1 if st[name][0] == "n" else 1 + len(st[name][1]) if st[name][0] == "t" else 2
    own.rows_of(st, roots, look); return n[0]
def cells(st): return sum(len(b[1]) if b[0] == "n" else 1 + len(b[1]) if b[0] == "t" else 2 for b in st.values())
def copies(k, j):       # k equal tuples of j fields, k names, one tuple over them
    return {0: ("n", "1"), **{i: ("t", [0] * j) for i in range(1, k + 1)}, k + 1: ("t", list(range(1, k + 1)))}, [k + 1]
def deep(n, w): return {0: ("n", "1"), **{i: ("t", [i - 1] * w) for i in range(1, n + 1)}}, [n]
def tree_walk(st, roots, stop):   # planted: no memory of finished bodies
    n, todo = 0, list(roots)
    while todo and n <= stop: b = st[todo.pop()]; n += 1; todo += [] if b[0] == "n" else b[1]
    return n
nodes = lambda st: [["n", b[1]] if b[0] == "n" else ["t", b[1]] for _, b in sorted(st.items())]

for name, (st, rs) in {"1000 equal tuples of 100": copies(1000, 100), "2000 equal tuples of 100": copies(2000, 100), "4000 equal tuples of 100": copies(4000, 100),
                       "chain 100000": deep(100000, 1), "doubling 100000": deep(100000, 2), "doubling 200000": deep(200000, 2)}.items():
    c, s = cells(st), steps(st, rs); assert s <= 2 * c
    ns = nodes(st); t = time.time(); a = answer.canonical(ns, rs); b = answer.wire(a); t1 = time.time(); answer.check(b); t2 = time.time()
    assert b == own.table(st, rs); own.read(b)
    print("%-26s bodies=%d cells=%d own steps=%d rows=%d bytes=%d answer.py write %.2fs read %.2fs" % (name, len(st), c, s, len(a[2]), len(b), t1 - t, t2 - t1))
    if name.startswith(("chain", "doubling")):
        try: r = "%d bytes" % len(answer.expand(a))
        except ValueError as e: r = "refused: %s" % e
        except MemoryError: r = "OUT OF MEMORY at 1 GiB"
        print("     answer.expand with its 8,000,000 limit:", r, "(%.1fs)" % (time.time() - t2))
st, rs = deep(30, 2); n = tree_walk(st, rs, 10**6)
print("planted: walk as a tree, depth 30:", "caught" if n > 2 * cells(st) else "NOT caught", n, "steps >", 2 * cells(st))
