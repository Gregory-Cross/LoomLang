"""The price by hand: every event of every new document, priced from the two tables (E3-b, E4-b) and from nothing else, with the sum written out.
    python3 hand.py STARTS.jsonl RECORDS.jsonl [draft|c12] > by-hand.md
It walks the document by itself: values, order of events, prices, the allowance left, the refusal, the stop. It doesn't look at the record until the end, where
both must agree on: each event's site, visit and price, how the run ends, and the printed answer. It makes no record line, so it is a source for prices and answers only."""
import json, sys
sys.set_int_max_str_digits(0); sys.setrecursionlimit(20000)
bits = lambda n: max(1, n.bit_length())
NONE = ("case", "option", 0, ("tuple", ()))
h = lambda v: bits(v) if isinstance(v, int) else 1


class End(Exception): pass


def show(v, count={}):
    if isinstance(v, int): return str(v)
    if v[0] == "tuple": return "⟨" + ",".join(map(show, v[1])) + "⟩"
    return f"{v[1]}.{v[2]}({show(v[3])})"


def price(op, x, y, variant):
    """(row, w, c, the sum in words, sized?) of an operation on x and y"""
    a, b = h(x), h(y)
    if not (isinstance(x, int) and isinstance(y, int)):
        if op == "get" and not isinstance(x, int) and x[0] == "tuple" and isinstance(y, int):
            return ("get.inside", 2 + b, 0, f"2+{b}", 0) if y < len(x[1]) else ("get.outside", a + b + 1, 0, f"{a}+{b}+1", 0)
        return f"{op}.wrong-kind", a + b + 1, 0, f"{a}+{b}+1", 0
    if op == "get": return "get.wrong-kind", a + b + 1, 0, f"{a}+{b}+1", 0
    m, p = max(a, b), bits(2 * (a + b + 2)); new = variant == "c12"
    def total(row, R, T, g, c, sized=1): return row, a + b + R + T + g, c, f"{a}+{b}+{R}+{T}+{g}", sized
    if op == "add": return total("add.natural", m + 1, 4 * p, 2 * (m + 1), bits(x + y))
    if op == "sub": return total("sub.natural", a, 4 * p, 2 * (m + 1), bits(max(x - y, 0)))
    if op == "compare": return total("compare.same-width" if a == b else "compare.different-width", 3, 4 * p, 1 + (2 * m if a == b else 0), 2, 0)
    if op == "mul": R = a + b; return total("mul.natural", R, 8 * p + (R if new else 0), a * b + 2 * R if new else 2 * (a * b + R), bits(x * y))
    if op == "divmod":
        if y == 0: return total("divmod.zero", 3, 0, 1, 3, 0)
        if a < b: return total("divmod.short", a + 4, 8 * p, a + 4, a + 4, 0)
        B, K, R = b + 1, a - b + 1, a + 4; q, r = divmod(x, y)
        return total("divmod.funded", R, B + 8 * p + (K if new else 0), B + K * (B + 1) + b + R if new else 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3, 3 + bits(q) + bits(r))
    if op == "shl":
        if x == 0: return total("shl.zero", 1, 4 * bits(2 * (1 + 2)), 1, 1, 0)
        u = 2 ** b - 1; R = a + u; return total("shl.natural", R, 4 * bits(2 * (R + 2)), b + R, a + y)
    if op == "shr":
        q = bits(2 * (a + 2))
        if b > bits(a): return total("shr.natural", 1, 4 * q, 1, 1, 2)
        l = 0 if b == 1 else 2 ** (b - 1); R = max(1, a - l); return total("shr.natural", R, 4 * q, b + R, max(1, a - y))
    R = min(a, b) if op == "and" else m; z = {"and": x & y, "or": x | y, "xor": x ^ y}[op]
    return total(op + ".natural", R, 4 * p, R + 1, bits(z))


def give(op, x, y):
    if op == "get": return x[1][y] if not isinstance(x, int) and x[0] == "tuple" and isinstance(y, int) and y < len(x[1]) else NONE
    if not (isinstance(x, int) and isinstance(y, int)): return NONE
    if op == "compare": return "case", "order", (x > y) - (x < y) + 1, ("tuple", ())
    if op == "divmod": return "tuple", divmod(x, y) if y else (0, x)
    return {"add": lambda: x + y, "sub": lambda: max(x - y, 0), "mul": lambda: x * y, "shl": lambda: x << y, "shr": lambda: x >> y if y < 10 ** 7 else 0, "and": lambda: x & y, "or": lambda: x | y, "xor": lambda: x ^ y}[op]()


def fits(p, v, at):
    if p[0] == "var": at[p[1]] = v; return True
    return not isinstance(v, int) and v[0] == "case" and v[1:3] == (p[1], p[2]) and (fits(p[3][0], v[3], at) if p[3] else v[3] == ("tuple", ()))      # without a child: the empty payload (E3-c)


def walk(d, variant):
    """[(site, visit, row, w, c, sum, end or '')], ending, answer"""
    W, C = d["grant"]["W"], d["grant"]["C"]; pool, defs, out, visits = d["pool"], d["program"]["definitions"], [], {}; s = d["context"]["schedule"]; s = s if isinstance(s, dict) else None

    def value(label):
        v = pool[label]
        if isinstance(v, int): return v
        return int(v[2][::-1], 2) if v[0] == "natural" else ("tuple", tuple(map(value, v[1]))) if v[0] == "tuple" else ("case", v[1], v[3], value(v[4]))

    def pay(name, occ, row, w, c, words, sized=0, a=1):
        nonlocal W, C
        k = visits[name, occ] = visits.get((name, occ), 0) + 1; when = s["after"] if s and s["selection"] == [name, occ, k] else None
        def end(what): out.append((f"{name}.{occ}", k, row, w, c, words, what)); raise End(what)
        if when == "before-quote": end("stopped before its quote")
        if w > W: end(f"refused for work: {w} of {W}")
        if c > C: end(f"refused for construction: {c} of {C}")
        if when == "hold": end("stopped at hold")
        W -= w; C -= c
        if when == "commit": end("paid, then stopped")
        out.append((f"{name}.{occ}", k, row, w, c, words, ""))

    def call(name, args):
        f = defs[name]
        if "root" in f: return go(name, f["root"], {f"{name}.{x}": v for x, v in zip(f["parameters"], args)})
        for i, r in enumerate(f["rules"]):
            at = {}
            if all(fits(p, v, at) for p, v in zip(r["patterns"], args)): return go(name, r["body"], {f"{name}.r{i}.{x}": v for x, v in at.items()})
        raise End("no rule fits")

    def go(name, occ, env):
        n = defs[name]["sites"][occ]; k = n[0]
        if k == "local": pay(name, occ, "local.read", 1, 0, "1"); return env[n[1]]
        if k == "literal": pay(name, occ, "literal.read", 1, 0, "1"); return value(n[1])
        if k == "let": v = go(name, n[1], env); return go(name, n[2], {**env, f"{name}.{occ}": v})
        if k == "case_of":
            v = go(name, n[1], env)
            if isinstance(v, int) or v[0] != "case" or v[1] != n[2]: return NONE          # outside the choice: none, also if there is an else (E3-b)
            for i, (j, body) in enumerate(n[3]):
                if v[2] == j: return go(name, body, {**env, f"{name}.{occ}.b{i}": v[3]})
            return go(name, n[4], env) if n[4] is not None else NONE
        if k == "call": args = [go(name, x, env) for x in n[2]]; pay(name, occ, "call.ordinary", 1, 0, "1"); return call(n[1], args)
        if k == "tuple": v = [go(name, x, env) for x in n[1]]; j = len(v); pay(name, occ, "tuple.form", sum(map(h, v)) + j + 1, j + 1, "+".join([*map(str, map(h, v)), str(j + 1)])); return "tuple", tuple(v)
        if k == "case": v = go(name, n[3], env); pay(name, occ, "case.form", h(v) + 2, 2, f"{h(v)}+2"); return "case", n[1], n[2], v
        if k == "length":
            v = go(name, n[1], env)
            if isinstance(v, int) or v[0] == "case": pay(name, occ, "length.wrong-kind", h(v) + 1, 0, f"{h(v)}+1"); return NONE
            j = len(v[1]); pay(name, occ, "length.tuple", 1 + bits(j), bits(j), f"1+{bits(j)}"); return j
        op, (l, r) = ("get", n[1:3]) if k == "get" else n[1:3]
        x = go(name, l, env); y = go(name, r, env)
        # a shift so far that nobody writes its price out: the page certifies the refusal at b >= bits(W)+2 (E4-b)
        if op == "shl" and isinstance(x, int) and isinstance(y, int) and x and bits(y) >= bits(W) + 2 and not (s and s["selection"] == [name, occ, visits.get((name, occ), 0) + 1] and s["after"] == "before-quote"):
            visits[name, occ] = visits.get((name, occ), 0) + 1; out.append((f"{name}.{occ}", visits[name, occ], "shl.natural", None, None, f"b = {bits(y)} ≥ bits({W})+2", "refused for work: certified")); raise End("refused for work: certified")
        pay(name, occ, *price(op, x, y, variant)); return give(op, x, y)
    e = d["program"]["entry"]
    try: pay(e, "entry", "top.entry", 1, 0, "1"); return out, "return", show(call(e, [value(d["admissions"][d["offered"][0]])]))
    except End as x: return out, str(x), None


def held(d, record, variant):
    """walk and record side by side: '' or what differs"""
    L = [json.loads(x) for x in record.splitlines()]; ev = [l for l in L if l["kind"] == "private-event"]; p = L[-1].get("projection")
    if p is None: return "no run: a report before entry", [], "", None
    out, how, answer = walk(d, variant)
    for i, (o, e) in enumerate(zip(out, ev)):
        site, k, row, w, c, _, end = o
        if (site, k) != (e["site"], e["visit"]): return f"event {i+1}: {site} {k} against {e['site']} {e['visit']}", out, how, answer
        if e["phase"] == "Commit" and [w, c] != e["event_debit"]: return f"event {i+1}, {site}: {[w, c]} against {e['event_debit']}", out, how, answer
        if e["phase"] in ("WorkCheck", "PairCheck", "ConstructionCheck") and e["requested"] and e["requested"][0] not in (w, None): return f"event {i+1}, {site}: work {w} against {e['requested']}", out, how, answer
    if len(out) != len(ev): return f"{len(out)} events against {len(ev)}", out, how, answer
    due = "return" if "result" in p else "no rule fits" if "failure" in p else "refused for " + p["stop"]["axis"] if "axis" in p["stop"] else "stopped"
    if not (how.startswith(due) or due == "stopped" and "stopped" in how): return f"{how} against {due}", out, how, answer
    r = p.get("result")
    if answer is not None and answer != (str(r) if isinstance(r, int) else r): return f"answer {answer[:60]} against {str(r)[:60]}", out, how, answer
    return "", out, how, answer


if __name__ == "__main__":
    variant = sys.argv[3] if len(sys.argv) > 3 else "draft"; docs = {json.loads(l)["start"]: json.loads(l) for l in open(sys.argv[1], "rb").read().split(b"\n")[:-1]}; bad = same = other = 0
    print("# Prices by hand\n\nMade by `tools/hand.py` from tables E3-b and E4-b" + (" with the two new prices" if variant == "c12" else "") + ". A sum a+b+R+T+γ is written in this order. *Agrees*: the record has the same events, prices, end and answer.\n")
    for n, o, code, text in map(json.loads, open(sys.argv[2], "rb")):
        if o != "ordinary": continue
        if code == 2: print(f"- **{n}**: refused, no price"); other += 1; continue
        no, out, how, answer = held(docs[n], text, variant)
        if no.startswith("no run"): print(f"- **{n}**: a report before entry, no price"); other += 1; continue
        bad += bool(no); same += not no; reads = sum(x[2] in ("top.entry", "local.read", "literal.read", "call.ordinary") and not x[6] for x in out); g = docs[n]["grant"]
        cost = "; ".join(f"{x[0].split('.', 1)[-1]} {x[2].split('.')[0] if x[3] is None or x[2].endswith(('natural', 'form')) else x[2]} {x[5]} = {x[3]}, {x[4]}" + (f" ({x[6]})" if x[6] else "") for x in out if x[2] not in ("top.entry", "local.read", "literal.read", "call.ordinary") or x[6])
        paid = [sum(x[k] for x in out if not x[6] or x[6].startswith("paid")) for k in (3, 4)]
        many = cost if len(cost) < 900 else cost[:900] + " …"
        print(f"- **{n}**: {reads} events at 1; {many}. Paid {paid[0]}, {paid[1]} of {g['W']}, {g['C']}. {how}" + (f", {answer if len(answer) < 80 else answer[:80] + '…'}" if answer else "") + f". {'Agrees' if not no else '**DIFFERS**: ' + no}")
    print(f"\n{same} agree, {bad} differ, {other} have no price.")
    sys.exit(bad > 0 or not same)
