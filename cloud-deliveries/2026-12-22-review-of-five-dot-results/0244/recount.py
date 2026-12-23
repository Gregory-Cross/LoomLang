"""Recount of the report's table. Own code: the generator is rebuilt from a reading of model.py (same order of random draws),
the two arms are written anew: the scan as a loop over flat lines, the path side as a set of already read places.
If all is equal the three digests of the delivery come out as well."""
import collections, hashlib, itertools, json, random, sys

T = [("A", 2, 0), ("A", 2, 1), ("B", 2, 0), ("B", 2, 1)]
E = ("tuple", ())
J = lambda x: json.dumps(x, separators=(",", ":"), sort_keys=True)


def val(g, d=4):
    if d and g.randrange(4):
        t = g.choice(T)
        return ("case", t, val(g, d - 1))
    # all three leaves are drawn before the choice
    leaves = [("nat", g.randrange(8)), E, ("tuple", (("nat", g.randrange(8)),))]
    return g.choice(leaves)


def pat(g, name, d=3):
    """A pattern as (tags, name or None if it ends in an empty child). In model.py the child is drawn before its tag."""
    if d == 0 or g.randrange(4) == 0:
        return (), name
    if g.randrange(4) == 0:
        return (g.choice(T),), None
    tags, end = pat(g, name, d - 1)
    return (g.choice(T),) + tags, end


def nested(p):
    tags, name = p
    x = None if name is None else ("var", name)
    for t in reversed(tags):
        x = ("con", t, x)
    return x


def fit(g, p, d=4):
    tags, name = p
    v = E if name is None else val(g, d - len(tags))
    for t in reversed(tags):
        v = ("case", t, v)
    return v


def head_of(v):
    return v[1] if v[0] == "case" else (v[0], len(v[1])) if v[0] == "tuple" else ("nat",)


def scan(heads, args):
    trace, failures, ops = [], [], collections.Counter()
    for i, h in enumerate(heads):
        ops["heads"] += 1
        got, bad = [], None
        for pos, (tags, name) in enumerate(h, 1):
            v = args[pos - 1]
            for d, t in enumerate(tags):
                trace.append(("header", pos, d))
                if v[0] != "case":
                    bad = (pos, d, "non-case"); break
                if v[1] != t:
                    bad = (pos, d, "other-choice" if v[1][:2] != t[:2] else "other-alternative"); break
                trace.append(("slot", pos, d))
                v = v[2]
            if bad:
                break
            if name is None:
                trace.append(("empty", pos, len(tags)))
                if head_of(v) != ("tuple", 0):
                    bad = (pos, len(tags), "nonempty-payload"); break
            else:
                got.append((name, pos, len(tags), v))
        if bad is None:
            return (i, got, failures, trace), ops
        failures.append((i, bad, got))
    return (None, [], failures, trace), ops


def counts(rec, r, heads):
    """Operation counts of both arms, derived from the scan's list of places alone."""
    trace = rec[3]
    kinds = collections.Counter("slot" if k == "slot" else "header" for k, _, _ in trace)
    places = {("slot" if k == "slot" else "header", p, d) for k, p, d in trace}
    distinct = collections.Counter(k for k, _, _ in places)
    tried = len(rec[2]) + (rec[0] is not None)
    binds = len(rec[1]) + sum(len(b) for _, _, b in rec[2])
    s = dict(heads=tried, predicates=kinds["header"], fresh_header=kinds["header"], fresh_slot=kinds["slot"])
    p = dict(heads=tried, template_steps=len(trace) + binds, cache_lookups=len(trace), predicates=kinds["header"],
             fresh_header=distinct["header"], node_table_reads=binds, fresh_slot=distinct["slot"], cache_hits=len(trace) - len(places))
    # the author's counters never create an entry that stays zero
    return {k: v for k, v in s.items() if v}, {k: v for k, v in p.items() if v}


def winner_only(heads, args, rec):
    """Fewest header reads that prove the winner (or that none matches): the winner's own places and one failing place of every
    earlier head, a place costing all places above it on its line. Exact minimum by trying depths per position."""
    need = [0] * len(args)
    if rec[0] is not None:
        for p, (tags, name) in enumerate(heads[rec[0]]):
            need[p] = len(tags) + (name is None)
    earlier = heads[:rec[0]] if rec[0] is not None else heads
    options = []
    for h in earlier:
        o = []
        for p, (tags, name) in enumerate(h):
            v = args[p]
            for d, t in enumerate(tags):
                if v[0] != "case" or v[1] != t:
                    o.append((p, d + 1)); break
                v = v[2]
            else:
                if name is None and v != E:
                    o.append((p, len(tags) + 1))
        options.append(o)
    top = [max([need[p]] + [d for o in options for q, d in o if q == p]) for p in range(len(args))]
    best = min(sum(c) for c in itertools.product(*[range(need[p], top[p] + 1) for p in range(len(args))])
               if all(any(c[p] >= d for p, d in o) for o in options))
    return best


def main(plant=""):
    seen, all_rows, kept, registry, groups = set(), hashlib.sha256(), hashlib.sha256(), hashlib.sha256(), []
    for r, base in zip((2, 4, 8, 16, 32), (244000, 245000, 246000, 247000, 248000)):
        c, ss, pp = collections.Counter(), collections.Counter(), collections.Counter()
        for ix in range(40):
            g = random.Random(base + ix)
            k = g.randrange(2, 5)
            while True:
                heads = [[pat(g, f"v{j}") for j in range(k)] for _ in range(r)]
                if ix % 2 == 0:
                    heads[-1] = [((), f"v{j}") for j in range(k)]
                shown = [[nested(p) for p in h] for h in heads]
                if J(shown) not in seen:
                    seen.add(J(shown)); break
            steps = sum(2 * len(t) + 1 for h in heads for t, _ in h)
            c["steps"] += steps
            registry.update((J(dict(seed=base + ix, rules=r, arity=k, heads=shown, template_steps=steps)) + "\n").encode())
            for j in range(100):
                args = [val(g) for _ in range(k)] if j < 50 else [fit(g, p) for p in heads[g.randrange(r)]]
                rec, _ = scan(heads, args)
                s, p = counts(rec, r, heads)
                if plant == "count" and r == 8 and ix == 3 and j == 7:
                    p["fresh_header"] += 1
                hits = [i for i in range(r) if scan([heads[i]], args)[0][0] == 0]
                line = (J(dict(seed=base + ix, pair=j, args=args, record=rec, sequential_ops=s, prepared_ops=p,
                               matching_heads_diagnostic=hits)) + "\n").encode()
                all_rows.update(line)
                if j < 12:
                    kept.update(line)
                c["overlap"] += len(hits) > 1
                c["unmatched"] += not hits
                c["rejected"] += len(rec[2])
                c["discarded"] += sum(len(b) for _, _, b in rec[2])
                c["selected"] += len(rec[1])
                c["not reached"] += r - s["heads"]
                c["pairs with hit"] += "cache_hits" in p
                for _, (_, _, why), _ in rec[2]:
                    c[why] += 1
                c["pairs"] += 1
                c["winner only, headers"] += winner_only(heads, args, rec)
                ss.update(s); pp.update(p)
        groups.append((r, c, ss, pp))
    total = collections.Counter()
    print("rules pairs overlap unmatched  S-fresh  P-fresh  saved   pct   ratio(H+N)/S  ratio H/S  least headers for the winner alone")
    for r, c, s, p in groups:
        S, P = s["fresh_header"] + s["fresh_slot"], p["fresh_header"] + p["fresh_slot"]
        H, N = p["cache_lookups"], p["node_table_reads"]
        c["S"], c["P"], c["H"] = S, P, H
        c["P headers"] = p["fresh_header"]
        total.update(c)
        print(f"{r:5} {c['pairs']} {c['overlap']:6} {c['unmatched']:8} {S:9} {P:8} {S-P:7} {100*(S-P)/S:6.2f} {(H+N)/(S-P):9.2f} {H/(S-P):9.2f}"
              f"      {c['winner only, headers']} of {p['fresh_header']}")
    S, P = total["S"], total["P"]
    print("all", {k: total[k] for k in sorted(total)}, "saved", S - P, f"{100*(S-P)/S:.2f}")
    print("matched", total["pairs"] - total["unmatched"], "distinct rule sets", len(seen))
    print("all-pair digest ", all_rows.hexdigest(), all_rows.hexdigest() == "fb2052246d3ded2e77be2226720854c3926eada27520b97ad8d21d3c85866aec")
    print("kept 2400 digest", kept.hexdigest(), kept.hexdigest() == "67452638ee49d327e79e753f4dc15fc262ba98d08bbf84097ea5afa009fa1ce0")
    print("rule set digest ", registry.hexdigest(), registry.hexdigest() == "85e145a84deb10bfa99bb0841e4ac82fb0452e0a3c9598ffa804529c54f47e22")


if __name__ == "__main__":
    main(*sys.argv[1:])
