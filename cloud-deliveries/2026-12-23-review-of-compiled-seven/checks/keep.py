"""Makes a4_compared.py and .json (the test that patch 5 adds to the repository): python3 -B keep.py TEMPLATE OUT_DIR
Chooses the starts out of programs.py. Every ending of every row once, the smallest; the borders by name; and for each of the twelve faults the smallest start that sees it."""
import hashlib, json, random, sys
import both, faults, programs


def name(d, n): return {**d, "start": n}


def main():
    template, out = sys.argv[1:3]; r = random.Random(11); rows, got, taken = [], set(), set()
    def add(d, n):
        d = name(d, n); streams = {}
        if n in taken: return
        for o in both.OBSERVERS:
            e = both.evaluated(d, o); assert e[0] == 0, (n, e[2]); assert not both.difference(e, both.compiled(both.image(d, "development"), d, o)), n
            streams[o] = {"sha256": hashlib.sha256(e[1]).hexdigest()}
        taken.add(n); rows.append({"name": n, "start": d, "streams": streams})
    pairs = {"mul": [(45, 6), (2**64 - 1, 2**64 - 1)], "divmod": [(45, 6), (6, 45), (45, 0), (1, 1), (256811940123195797558, 68719476760)], "shl": [(45, 6), (0, 6), (1, 9), (1, 1)],
             "shr": [(45, 5), (45, 45), (2**64 + 1, 33), (1, 0)], "and": [(45, 6), (7, 2)], "or": [(45, 6)], "xor": [(45, 45), (2**33, 6)]}
    for op, xy in pairs.items():
        for k, (x, y) in enumerate([*xy, ("pair", 5)]):
            d = programs.start("x", programs.numbers([x, y]), {"r": ["prim", op, ["g0", "g1"]], **programs.slot(0), **programs.slot(1)})
            ev = [json.loads(l) for l in both.evaluated(d, "ordinary")[1].splitlines()][:-1]; at = ev[-1]; w, c = (programs.PLENTY[a] - at["balances_before"][i] for i, a in enumerate("WC")); dw, dc = at["event_debit"]
            label = f"{op}-{x if x == 'pair' else x % 1000}-{y % 1000}"
            exact = {**d, "grant": {"W": w + dw, "C": c + dc}}; add(exact, label)
            if k == 0 or op == "divmod" and k < 3:
                add({**d, "grant": {"W": w + dw - 1, "C": c + dc}}, label + "-w"); add({**d, "grant": {"W": w + dw, "C": c + dc - 1}}, label + "-c")
                for a in ("before-quote", "hold", "commit"): add({**exact, "context": {**d["context"], "schedule": {"selection": ["d", "r", 1], "after": a, "cause": "timer"}}}, label + "-" + a)
    for d in programs.hand():
        if d["start"] in ("euclid-48-36", "power-3-13", "zero-9", "zero-0", "bare-9", "twice-or"): add({**d, "grant": {"W": 20000, "C": 2000}}, d["start"])
    border = {d["start"]: d for d in programs.borders()}
    for n in ("border-3-5-32-7", "border-3-5-33-7", "border-1-5-32-14", "border-1-5-17-7", "border-1-5-2-14", "border-0-6-0-7", "border-shr-45-3-40-0", "point-1-40", "other-zero-9"): add(border[n], n)
    starts = [x["start"] for x in rows]; twins = []
    for text, unit, old, new in faults.FAULTS:
        for d in sorted(starts, key=lambda d: len(json.dumps(d))):
            good = both.evaluated(d, "ordinary"); bad = both.compiled(both.image(d, "production", (unit, old, new)), d, "ordinary")
            if both.difference(good, bad):
                a, b = good[1].splitlines(), bad[1].splitlines(); k = next(i for i, (p, q) in enumerate(zip(a, b)) if p != q); line = json.loads(a[k]); kind = line.get("event") or line["kind"]
                nth = sum(kind in (x["kind"], x.get("transition"), x.get("event")) for x in map(json.loads, a[:k]))
                twins.append(f"    ({json.dumps(text)}, [({'EVENT' if unit == faults.EVENT else 'NAT'}, {old!r},\n      {new!r})],\n     {d['start']!r}, ({kind!r}, {nth}), {bad[0]}, {bad[2]!r}, OTHER, {{}}),\n"); break
        else: print("NOT SEEN by the kept starts:", text)
    text = open(template).read(); assert text.count("@TWINS@") == 1
    open(out + "/a4_compared.py", "w").write(text.replace("@TWINS@", "".join(twins)))
    open(out + "/a4_compared.json", "w").write("[\n" + ",\n".join(json.dumps(x, separators=(",", ":")) for x in rows) + "\n]\n")
    print(len(rows), "starts,", len(twins), "twins")
main()
