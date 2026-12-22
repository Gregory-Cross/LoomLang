"""Independent finite H4/H6 value-oracle; no Loom evaluator or model imports."""
from itertools import combinations, permutations
import json

def xor_truth_table(table):
    return isinstance(table, (tuple, list)) and len(table) == 2 and all(
        isinstance(row, (tuple, list)) and len(row) == 2
        and all(type(cell) is int and cell == (i + j) % 2 for j, cell in enumerate(row))
        for i, row in enumerate(table)
    )

def edges_matching(n):
    # Distinct unordered edge sets selected by a complete one-use endpoint check.
    E = list(combinations(range(n), 2))
    return [m for m in combinations(E, n // 2)
            if len({v for edge in m for v in edge}) == n]

def compatible(n, a, b):
    # Append every edge from both matchings, not their set union.
    adj = [[] for _ in range(n)]
    for u, v in a + b:
        adj[u].append(v)
        adj[v].append(u)
    assert all(len(ns) == 2 for ns in adj)
    reached = {0}
    todo = [0]
    while todo:
        u = todo.pop()
        for v in adj[u]:
            if v not in reached:
                reached.add(v)
                todo.append(v)
    return len(reached) == n

def via_tours(n, ms):
    # Each cycle starts at 0 in its canonical orientation (not its reversal).
    idx = {m: i for i, m in enumerate(ms)}
    out = [[0] * len(ms) for _ in ms]
    tours = 0
    for rest in permutations(range(1, n)):
        if rest[0] > rest[-1]:
            continue
        ring = (0,) + rest
        seq = tuple(tuple(sorted((ring[j], ring[(j+1) % n]))) for j in range(n))
        i = idx[tuple(sorted(seq[0::2]))]
        j = idx[tuple(sorted(seq[1::2]))]
        assert i != j and not out[i][j]
        tours += 1
        out[i][j] = out[j][i] = 1
    return out, tours

def finite_certificate(matrix):
    # Verify row vector space by enumerating every sum of a tiny row basis.
    rows = [sum(x << col for col, x in enumerate(r)) for r in matrix]
    basis = []
    span = {0: ()}
    for i, x in enumerate(rows):
        if x not in span:
            basis.append(i)
            previous = list(span.items())
            assert all(v ^ x not in span for v, _ in previous)
            if len(basis) > 4:
                raise ValueError("outside this H4/H6 verification bound")
            span.update({v ^ x: w + (i,) for v, w in previous})
    witnesses = [span[r] for r in rows]
    assert len(span) == 1 << len(basis)
    assert all(r == vector_sum(rows, w) for r, w in zip(rows, witnesses, strict=True))

    # Independently certify the same lower bound by a nonzero square minor.
    cols = next(cols for cols in combinations(range(len(rows)), len(basis))
                if sum(all(matrix[i][j] for i, j in zip(basis, pp, strict=True))
                       for pp in permutations(cols)) % 2 == 1)
    return {"rank":len(basis), "basis_rows":basis, "minor_columns":cols,
            "row_span_size":len(span), "row_witness_rows":witnesses}

def vector_sum(rows, indices):
    r = 0
    for i in indices:
        r ^= rows[i]
    return r

def oracle():
    result = {}
    for n in (4, 6):
        ms = edges_matching(n)
        mat = [[int(compatible(n, a, b)) for b in ms] for a in ms]
        second, tours = via_tours(n, ms)
        assert mat == second
        cert = finite_certificate(mat)
        assert cert["rank"] == {4:2, 6:4}[n]
        result[n] = {"matchings":ms, "matrix":mat, "tours":tours,
                     "directed_entries":len(ms)**2,
                     "row_ones":[sum(r) for r in mat], **cert}
    healthy = [[0,1],[1,0]]
    assert xor_truth_table(healthy)
    for i in range(2):
        for j in range(2):
            bad = [r[:] for r in healthy]
            bad[i][j] = 1 - bad[i][j]
            assert not xor_truth_table(bad)
    return result

if __name__ == "__main__":
    print(json.dumps(oracle(), indent=2))
