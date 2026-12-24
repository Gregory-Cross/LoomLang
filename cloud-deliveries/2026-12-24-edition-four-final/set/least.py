"""The least number of documents that show all keys, exactly: least({name: keys}) -> set of names. Forced choices, dominated rows and columns first, then branch and bound with a bound from keys that share no document."""
def least(shows):
    shows = {n: frozenset(k) for n, k in shows.items()}
    def bound(cols, rows):      # keys no two of which one document shows: each needs its own document
        used, n = set(), 0
        for k in sorted(rows, key=lambda k: len(rows[k])):
            if not rows[k] & used: used |= rows[k]; n += 1
        return n
    def solve(cols, best):      # best = the size that must be beaten, or None
        chosen = set(); cols = dict(cols)
        while True:
            rows = {}
            for n, ks in cols.items():
                for k in ks: rows.setdefault(k, set()).add(n)
            if not rows: return chosen if best is None or len(chosen) < best else None
            one = {next(iter(v)) for v in rows.values() if len(v) == 1}
            if one:
                gone = frozenset().union(*(cols[n] for n in one)); chosen |= one
                cols = {n: ks - gone for n, ks in cols.items() if n not in one and ks - gone}; continue
            drop = set(); seen = {}      # a key whose documents include all those of another key is shown with it
            for k, v in sorted(rows.items(), key=lambda r: (len(r[1]), r[0])):
                if frozenset(v) in seen: drop.add(k); continue
                seen[frozenset(v)] = k
            keep = sorted((k for k in rows if k not in drop), key=lambda k: len(rows[k]))
            for i, k in enumerate(keep):
                if any(rows[j] < rows[k] for j in keep[:i]): drop.add(k)
            if drop: cols = {n: ks - drop for n, ks in cols.items() if ks - drop}; continue
            names = sorted(cols, key=lambda n: (-len(cols[n]), n)); out = set()      # a document that shows no more than another one isn't needed
            for i, n in enumerate(names):
                if any(m not in out and cols[n] <= cols[m] for m in names[:i]): out.add(n)
            if out: cols = {n: ks for n, ks in cols.items() if n not in out}; continue
            break
        if best is not None and len(chosen) + bound(cols, rows) >= best: return None
        k = min(rows, key=lambda k: (len(rows[k]), k)); found = None
        for n in sorted(rows[k], key=lambda n: (-len(cols[n]), n)):
            r = solve({m: ks - cols[n] for m, ks in cols.items() if m != n and ks - cols[n]}, None if best is None else best - len(chosen) - 1)
            if r is not None: found = chosen | {n} | r; best = len(found)
        return found
    return solve(shows, None)
