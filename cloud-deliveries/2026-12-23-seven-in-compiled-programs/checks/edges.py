"""Shifts at the edges of the certificate and of this build's limits.   python3 -B edges.py
`shl` x n after a sum that spends some of both allowances, or as the first event with a price. The work left is chosen so that the stop is certified or
just not; the construction left lies around both ends of the set of widths, at nothing, at 9..9, and far beyond a machine word. Then the runs that no
allowance cuts: there the evaluator ends with exit 4 and the image with exit 3, each naming its limit, and both print the same lines before.
Then divisions that ask for each correction of a guessed quotient digit, and products and divisions at small and at word edges."""
import collections, json, random, sys
import rig

BASE = dict(batch="E4", builtin_pool=["e", "none"], admissions=dict(h="x"), offered=["h"], declarations=[], selection=["d", "s", 1],
            context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"),
                         export="b", program="P", schedule="no-external-interruption", scope="serial-root"))
SUM = 5 + 5  # the sum forms 10, of 4 digits


def start(x, n, spend, W, C, op="shl"):
    pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "x": x}
    if n != x:
        pool["n"] = n
    sites = dict(s=["prim", op, ["a", "b"]], a=["local", "d.p"], b=["literal", "n" if n != x else "x"])
    root = "s"
    if spend:
        five = next((k for k, v in pool.items() if v == 5), "five")
        pool[five] = 5
        sites.update(l=["let", "t", "s"], t=["prim", "add", ["u", "v"]], u=["literal", five], v=["literal", five]); root = "l"
    return dict(BASE, start=f"{op}-{W}-{C}"[:80], pool=pool, grant=dict(W=W, C=C), program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root=root, sites=sites))))


def paid(d):
    """What is spent when the shift is reached."""
    code, out, _ = rig.reference(rig.raw(dict(d, grant=dict(W=10**4, C=10**4))), "ordinary")
    e = next(x for x in map(json.loads, out.splitlines()) if x.get("event") in ("shl", "shr"))
    return 10**4 - e["balances_before"][0], 10**4 - e["balances_before"][1]


def groups():
    for spend in (0, 1):
        for x in (0, 1, 2, 9, 2**33 - 1):
            for b in (3, 4, 5, 8, 33, 63, 64, 65, 70, 130):
                n, a = 2**(b - 1) + 1, max(1, x.bit_length())
                w, c = paid(start(x, n, spend, 0, 0))
                low, high = 2**(b - 1) + a, 2**b + a - 1
                Cs = {0, 1, 2, a, low - 1, low, low + 1, high - 1, high, high + 1, 9, 99, 10**25 - 1, 2**64 - 1, 2**64, 2**64 + 1, 10**60}
                Ws = {0, 1, 2**(b - 2) - 1, 2**(b - 2), 2**(b - 2) + 1, 3}
                yield [start(x, n, spend, w + W, c + C) for W in sorted(Ws) for C in sorted(Cs)]


def divisions():
    """Pairs that ask for the two corrections of a guessed quotient digit (functions/compare.py makes them), in divisors of two to five words."""
    sys.path.insert(0, str(rig.HERE.parent / "functions"))
    import compare
    made = [(x, y) for x, y in compare.divisions() if y.bit_length() <= 160]
    for k, (x, y) in enumerate(random.Random("pairs").sample(made, 120)):
        yield [start(x, y, k % 2, 10**6, 10**5, "divmod")]
    for x, y in ((0, 0), (0, 7), (7, 0), (2**40, 0), (7, 7), (8, 7), (2**64, 2**64), (2**64 - 1, 2**64), (2**96, 2**33 + 1), (2**2000 - 1, 2**1000 + 1)):
        yield [start(x, y, 1, 3 * 10**7, 10**5, "divmod")]
        yield [start(x, y, 1, 3 * 10**7, 10**5, "mul")]

    yield [start(2**1503, 1024, 0, 10**5, 10**4, "shr")]
    zero = start(7, 0, 0, 10**4, 10**3, "divmod")  # the standing zero as an operand, in a pool with a zero that only the divisor names, and without one
    zero["program"]["definitions"]["d"].update(root="r", sites=dict(r=["prim", "or", ["g", "o"]], g=["get", "s", "i"], s=["prim", "divmod", ["a", "z"]], a=["local", "d.p"],
                                               z=["prim", "sub", ["y", "w"]], y=["literal", "x"], w=["literal", "x"], i=["prim", "xor", ["k", "k"]], k=["literal", "x"], o=["local", "d.p"]))
    yield [zero, zero]
    bare = json.loads(json.dumps(zero)); del bare["pool"]["n"]
    yield [bare, bare, bare, bare]


def look(starts):
    count, bad = collections.Counter(), []
    image = {}
    for k, d in enumerate(starts):
        o, mode, data = rig.OBSERVERS[k % 2], rig.MODES[k // 2 % 2], rig.raw(d)
        image[mode] = image.get(mode) or rig.image(data, mode)
        ref, got = rig.reference(data, o, 5), rig.run(image[mode], rig.a1_emit.prepare(data, o)[1])
        e = [x for x in map(json.loads, ref[1].splitlines()) if x.get("event") in ("shl", "shr", "mul", "divmod")]
        if ref[0] == 4 or got[0] == 3:  # a limit of a build. The evaluator forms 2^b in a price of any length, the image prices to 2^62
            same = (ref[0] == "timeout" or ref[1].startswith(got[1])) and got[0] == 3 and got[3]["blocks_allocated"] == got[3]["blocks_freed"]
            count["limit: evaluator exit %s, image exit %d, %s" % (ref[0], got[0], got[2].decode().strip())] += 1
            fault = None if same else "limit: " + str((ref[0], got[0], got[2]))
        else:
            fault = rig.judge(ref, got)
            f = next((f for f in e[0]["fragments"] if f.get("width_evidence")), None) if e else None
            count[(("certified, " if "work_certificate" in f else "cut for work, ") + f["width_evidence"]["deficit_image"]["kind"] + ", " + f["width_evidence"]["classification"]) if f
                  else e[0]["event"] + " " + e[0]["phase"] if e else "before the operation"] += 1
        if fault:
            bad.append((fault, d))
    return count, bad


if __name__ == "__main__":
    total, bad = collections.Counter(), []
    LIMITS = [start(1, 2000001, 0, 10**7, 10**7), start(1, 9 * 10**6, 0, 10**8, 10**8), start(1, 2**62, 0, 2**70, 2**70), start(0, 2**62, 0, 2**70, 2**70), start(3, 2**40, 0, 2**44, 2**44)]
    with rig.pool(4) as ex:
        for count, found in ex.map(look, [*groups(), *divisions(), *([d] for d in LIMITS)]):
            total += count; bad += found
    for k, m in sorted(total.items()):
        print(f"{m:6} {k}")
    for f, d in bad[:4]:
        print("DIFFERENT", f, json.dumps(d))
    print("DIFFERENT RUNS:", len(bad))
