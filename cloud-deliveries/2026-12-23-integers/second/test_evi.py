"""Quick self-tests of evi.py. Run: python3 test_evi.py (under a minute).

S of every sized row is compared with brute force for widths up to 6. Where the page's S is met
but a named or unnamed number does not occur, the test pins what brute force found."""
import collections
import itertools
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import evi  # noqa: E402

ALL = list(evi.BINARY_INTEGER)


def start(op, *operands, W=10**6, C=10**4, profile="trial-integers", schedule=None, pool=None,
          selection=("d", "n", 1), sites=None, declarations=()):
    """d(p) = op(literals). Operands are ints or labels of the pool."""
    pool = dict(pool or {}, _in=9999991)
    names = []
    for v in operands:
        if isinstance(v, int):
            spelling = v if v >= 0 else ["negative", -v]
            label = next((k for k, e in pool.items() if e == spelling), "v%d" % v)
            pool[label] = spelling
            v = label
        names.append(v)
    if sites is None:
        sites = {"n": ["prim", op, ["o%d" % i for i in range(len(names))]]}
        sites.update({"o%d" % i: ["literal", v] for i, v in enumerate(names)})
    return {"batch": "B", "start": "s", "context": {
        "admission": "A", "admission_map": "M", "build": "B",
        "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile}, "export": "b",
        "program": "P", "schedule": schedule or "no-external-interruption",
        "scope": "serial-root"}, "pool": pool, "admissions": {"h": "_in"}, "offered": ["h"],
        "builtin_pool": [], "grant": {"W": W, "C": C}, "declarations": list(declarations),
        "program": {"entry": "d", "definitions": {
            "d": {"parameters": ["p"], "root": "n", "sites": sites}}},
        "selection": list(selection)}


def records(doc, observer="ordinary"):
    return [json.loads(line) for line in evi.run(doc, observer)]


def event(doc):
    """The event line of site n, and the projection."""
    lines = records(doc)
    return next(x for x in lines if x.get("event") and x["occurrence"] == "n"), \
        lines[-1]["projection"]


def fragment(line, phase):
    return next((f for f in line["fragments"] if f["phase"] == phase), None)


def integers(width):
    """All integers up to this width."""
    return range(-(2 ** width) + 1, 2 ** width)


class Steps(unittest.TestCase):
    def test_schedules(self):
        """The digit-by-digit schedules against the arithmetic, gamma, c, R and the fields."""
        rows = collections.Counter()
        for op in ALL:
            for x, y in itertools.product(integers(5), repeat=2):
                p, s = evi.integer_price(op, x, y), evi.steps(op, x, y)
                rows[p["row"]] += 1
                self.assertEqual(s["steps"], p["gamma"], (op, x, y))
                self.assertLessEqual(s["done"], s["steps"])
                self.assertLessEqual(p["c"], p["R"])
                if p["row"] == "idivmod.undefined":
                    continue
                self.assertLess(s["field"], 2 ** p["p"], (op, x, y))
                if op == "idivmod":
                    q, r = s["quotient"], s["remainder"]
                    self.assertTrue(x == y * q + r and 0 <= r < abs(y), (x, y, q, r))
                    self.assertEqual((q, r), evi.integer_division(x, y))
                    self.assertEqual(s["widths"], (evi.bits(q), evi.bits(r)))
                    self.assertEqual(s["cells"], p["c"])
                elif op == "icompare":
                    self.assertEqual(s["value"], (x > y) - (x < y) + 1)
                else:
                    z = {"iadd": x + y, "isub": x - y, "imul": x * y}[op]
                    self.assertEqual((s["value"], s["width"]), (z, evi.bits(z)))
                    self.assertEqual(s["cells"], p["c"])
        self.assertEqual(len(rows), 12)
        for op in evi.UNARY_INTEGER:
            for x in integers(5):
                p, s = evi.integer_price(op, x), evi.steps(op, x)
                self.assertEqual(s["value"], -x if op == "ineg" else abs(x))
                self.assertEqual((s["steps"], s["cells"], s["width"]),
                                 (p["gamma"], p["c"], evi.bits(x)))

    def test_wide_division(self):
        for x in range(-300, 301, 7):
            for y in (-255, -128, -17, -9, 1, 8, 15, 16, 129):
                s, p = evi.steps("idivmod", x, y), evi.integer_price("idivmod", x, y)
                self.assertEqual((s["quotient"], s["remainder"]), evi.integer_division(x, y))
                self.assertEqual(s["steps"], p["gamma"])


class Widths(unittest.TestCase):
    def test_S(self):
        """S by brute force, over the row as a whole and for each pair of signs."""
        whole, signed = collections.defaultdict(set), collections.defaultdict(set)
        for op in ("iadd", "isub", "imul", "idivmod"):
            for x, y in itertools.product(integers(6), repeat=2):
                p = evi.integer_price(op, x, y)
                if p["kind"] == "sized":
                    key = p["row"], p["a"], p["b"]
                    whole[key].add(p["c"])
                    signed[key + (x < 0, y < 0)].add(p["c"])
        self.assertEqual(len({k[0] for k in whole}), 8)

        def numbers(row, a, b):
            S = evi.integer_widths(row, a, b)
            return set(S["members"]) if S["kind"] == "set" \
                else set(range(S["lower"], S["upper"] + 1))
        missing = {k: numbers(*k) - v for k, v in whole.items() if v != numbers(*k)}
        for k, v in whole.items():
            self.assertLessEqual(v, numbers(*k), k)
        self.assertEqual(missing, MISSING)
        seen = collections.defaultdict(set)
        for (row, a, b, sx, sy), v in signed.items():
            lack = numbers(row, a, b) - v
            if lack and (row, a, b) not in missing:
                seen[row, sx, sy].add((a, b, tuple(sorted(lack))))
        self.assertEqual(dict(seen), dict(SIGNED))


MISSING = {("idivmod.funded", 3, 2): {7}}        # as the page says
# For one pair of signs. The page names -1 + -1, and 1 for imul between two negatives. Brute
# force also misses 1 for imul where -1 meets a natural of width > 1 (QUESTIONS.md, 1).
SIGNED = {
    ("iadd.sum", True, True): {(1, 1, (1,))},
    ("imul.integer", True, True):
        {(1, b, (1,)) for b in range(2, 7)} | {(a, 1, (1,)) for a in range(2, 7)},
    ("imul.integer", True, False): {(1, b, (1,)) for b in range(2, 7)},
    ("imul.integer", False, True): {(a, 1, (1,)) for a in range(2, 7)}}


def header(position, name, kind, width):
    return {"access": "operand-header", "contribution": width, "kind": kind, "phase": "Quote",
            "position": position, "reference": name, "width": width}


def span(position, name, first, last, sweep):
    return {"first": first, "last": last, "position": position, "reference": name,
            "sweep": sweep}


class Records(unittest.TestCase):
    maxDiff = None

    def test_division(self):
        """-13 = 3 * -5 + 2, by hand: w = 6+9+53+74, c = 3+3+2."""
        line, projection = event(start("idivmod", -13, 3))
        self.assertEqual(projection["result"], "\u27e8-5,2\u27e9")
        ranges = [span(1, "v-13", 3, 0, "dividend"), span(2, "v3", 1, 0, "compare"),
                  span(2, "v3", 0, 1, "subtract"), span(2, "v3", 0, 1, "complement")]
        widths = {"quotient": 3, "remainder": 2}
        stage = {"construction": 8, "digit_ranges": ranges,
                 "header": {"kind": "tuple", "arity": 2}, "integer_stages": [
                     {"binary_digits": "101", "integer": -5, "reference": ["formed", 1],
                      "role": "quotient", "width": 3},
                     {"binary_digits": "10", "integer": 2, "reference": ["formed", 2],
                      "role": "remainder", "width": 2}],
                 "reference": ["formed", 3], "slots": [["formed", 1], ["formed", 2]],
                 "widths": widths}
        f = line["fragments"]
        self.assertEqual(f[0], {
            "integer_price": {"K": 3, "R": 9, "T": 53, "a": 4, "alpha": 6, "b": 2, "gamma": 74,
                              "p": 5, "route": "idivmod.funded-negative"},
            "operand_headers": [header(1, "v-13", "negative", 4), header(2, "v3", "natural", 2)],
            "phase": "Quote", "requested": [142, None]})
        self.assertEqual([x["phase"] for x in f], [
            "Quote", "WorkCheck", "WorkHold", "SizePass", "FullHold", "Stage", "Commit"])
        self.assertEqual(f[3], {"construction": 8, "digit_ranges": ranges, "phase": "SizePass",
                                "widths": widths})
        self.assertEqual(f[5], dict(stage, phase="Stage"))
        self.assertEqual(f[6]["publication"], stage)
        self.assertEqual(line["primitive"], {
            "position_check": "unreached", "route": "idivmod.funded-negative",
            "result_source": {"kind": "formed-tuple", "reference": ["formed", 3]}})

    def test_results(self):
        pair = "\u27e8%d,%d\u27e9"
        for x, y in itertools.product((-7, -4, -1, 0, 1, 3, 8), repeat=2):
            for op, z in (("iadd", x + y), ("isub", x - y), ("imul", x * y),
                          ("icompare", "order.%d(\u27e8\u27e9)" % (1 + (x > y) - (x < y))),
                          ("idivmod", pair % evi.integer_division(x, y) if y
                           else "undefined.0(\u27e8\u27e9)")):
                line, projection = event(start(op, x, y))
                price = evi.integer_price(op, x, y)
                self.assertEqual(projection["result"], z)
                self.assertEqual(line["event_debit"], [price["w"], price["c"]])
                self.assertEqual(line["primitive"]["route"], price["row"])
        self.assertEqual(event(start("ineg", 6))[1]["result"], -6)
        self.assertEqual(event(start("iabs", -6))[1]["result"], 6)
        line, _ = event(start("ineg", 0))
        self.assertEqual(line["primitive"]["result_source"]["reference"], ["formed", 1])
        self.assertEqual(line["event_debit"], [1 + 1 + 6 + 1, 1])
        self.assertEqual(line["source"]["operands"][0]["position"], 1)
        self.assertEqual(len(line["source"]["operands"]), 1)

    def test_compare(self):
        for x, y, witness in (
                (-5, 5, {"digit_ranges": [], "method": "sign"}),
                (-5, -1, {"digit_ranges": [], "method": "width", "widths": [3, 1]}),
                (-5, -7, {"digit_ranges": [span(1, "v-5", 2, 1, "compare"),
                                           span(2, "v-7", 2, 1, "compare")],
                          "method": "digits", "first_difference": 1})):
            line, _ = event(start("icompare", x, y))
            self.assertEqual(fragment(line, "Stage")["order_witness"], witness)
            self.assertNotIn("position_check", line["primitive"])
            self.assertNotIn("m", line["fragments"][0]["integer_price"])

    def test_undefined(self):
        line, projection = event(start("idivmod", -5, 0))
        self.assertEqual(line["fragments"][0]["integer_price"], {
            "R": 0, "T": 0, "a": 3, "alpha": 4, "b": 1, "gamma": 1,
            "route": "idivmod.undefined"})
        self.assertEqual(line["event_debit"], [5, 0])
        self.assertEqual(fragment(line, "Stage"), {
            "construction": 0, "phase": "Stage", "reference": ["builtin", "undefined"]})
        self.assertEqual(line["primitive"]["result_source"]["kind"], "admitted-undefined")
        self.assertEqual(line["start_context"]["choices"],
                         {"option": 2, "order": 3, "truth": 2, "undefined": 1})
        doc = start("idivmod", -5, 0, pool={"e": ["tuple", []],
                                            "u": ["case", "undefined", 1, 0, "e"]})
        self.assertEqual(fragment(event(doc)[0], "Stage")["reference"], ["builtin", "undefined"])
        doc["builtin_pool"] = ["u"]
        self.assertEqual(fragment(event(doc)[0], "Stage")["reference"], "u")

    def test_wrong_kinds(self):
        pool = {"t": ["tuple", ["z"]], "z": 0}
        for op in ALL:
            line, projection = event(start(op, "t", 0, pool=pool))
            self.assertEqual(line["fragments"][0]["integer_price"], {
                "R": 0, "T": 0, "alpha": 2, "contributions": [1, 1], "gamma": 1,
                "route": op + ".wrong-kind"})
            self.assertEqual(projection["result"], "option.0(\u27e8\u27e9)")
        line, _ = event(start("iabs", "t", pool=pool))
        self.assertEqual(line["event_debit"], [2, 0])
        self.assertEqual(line["fragments"][0]["integer_price"]["contributions"], [1])
        for op in ("add", "sub", "compare") + evi.SEVEN:
            line, projection = event(start(op, -4, 2))
            self.assertEqual(line["event_debit"], [6, 0])
            self.assertEqual(projection["result"], "option.0(\u27e8\u27e9)")

    def test_refusals(self):
        # -3 - 4: sum, a = 2, b = 3, p = 4, w = 5+4+16+8; the reads and the entry cost 3
        line, projection = event(start("isub", -3, 4, W=3 + 32, C=3))
        self.assertEqual((line["phase"], line["requested"], line["deficits"]),
                         ("WorkCheck", [33, None], [1, None]))
        evidence = fragment(line, "WorkCheck")["width_evidence"]
        self.assertEqual(evidence["possible_widths"], {"kind": "set", "members": [3, 4]})
        self.assertEqual(evidence["deficit_image"], {"kind": "set", "members": [0, 1]})
        self.assertEqual(evidence["classification"], "undetermined")
        self.assertEqual(evidence["symbolic_deficit"], {
            "C": 3, "definition": "d", "expression": "max(0,bits(left-right)-C)",
            "occurrence": "n", "operands": ["v-3", "v4"], "price_row": "isub.sum",
            "profile": "trial-integers", "site": "d.n", "visit": 1})
        self.assertEqual(projection["stop"], {"axis": "work"})
        line, _ = event(start("isub", -3, 4, W=3 + 33, C=2))
        self.assertEqual((line["phase"], line["requested"], line["deficits"]),
                         ("ConstructionCheck", [33, 3], [0, 1]))
        line, _ = event(start("idivmod", 1, -2, W=3, C=0))
        self.assertEqual((line["phase"], line["requested"], line["deficits"]),
                         ("PairCheck", [45, 5], [45, 5]))
        line, _ = event(start("idivmod", 1, 0, W=3, C=0))
        self.assertEqual((line["phase"], line["requested"], line["deficits"]),
                         ("WorkCheck", [3, 0], [3, 0]))

    def test_interruptions(self):
        for op, values in (("iadd", (-3, 4)), ("iabs", (-3,)), ("idivmod", (-3, 0))):
            for after in ("before-quote", "hold", "commit"):
                line, projection = event(start(op, *values, schedule={
                    "selection": ["d", "n", 1], "after": after, "cause": "x"}))
                self.assertEqual(projection["stop"], {"cause": "x"})
                if after == "before-quote":
                    self.assertNotIn("primitive", line)
                    self.assertEqual(line["fragments"], [])
                elif after == "hold":
                    self.assertEqual(set(line["primitive"].values()), {"unreached"})
                else:
                    self.assertEqual(set(line["terminal"]), {"commit", "stop"})

    def test_projection(self):
        sites = {"n": ["tuple", ["a", "b"]], "a": ["prim", "ineg", ["c"]],
                 "c": ["literal", "three"], "b": ["literal", "m"]}
        lines = records(start(None, sites=sites, pool={"three": 3, "m": ["negative", 3, "001"]}))
        self.assertEqual(lines[-1]["projection"]["result"], "\u27e8-3,-4\u27e9")
        self.assertEqual([a["access"] for a in lines[-1]["private_projection_accesses"]], [
            "construction-header", "construction-slot", "negative-payload",
            "construction-slot", "negative-payload"])
        read = next(x for x in lines if x.get("occurrence") == "c")
        self.assertEqual(read["pending_primitives"][0]["position"], 1)

    def test_analysis_of_negative(self):
        sites = {"n": ["case_of", "s", "undefined", [[0, "a"]], None], "s": ["literal", "m"],
                 "a": ["literal", "m2"]}
        lines = records(start(None, sites=sites, pool={"m": ["negative", 1],
                                                      "m2": ["negative", 2]}))
        self.assertEqual(lines[-1]["projection"]["result"], "option.0(\u27e8\u27e9)")
        selected = next(x for x in lines if x.get("transition") == "analysis-select")
        self.assertEqual(selected["subject_header"], {"kind": "negative"})


class Documents(unittest.TestCase):
    def refused(self, doc):
        with self.assertRaises(evi.Refused):
            evi.run(doc, "ordinary")

    def test_spellings(self):
        for e in (["negative", 0], ["negative", 1, "0"], ["negative", 2, "1"],
                  ["negative", 2, "10"], ["negative", 0, ""], ["negative", "5"], ["negative", -5],
                  ["negative"], ["negative", 1, "1", 0], ["negative", 1, "2"], -5,
                  ["natural", 2, "10"], ["natural", 5], ["negative", True], 1.5):
            self.refused(start("iadd", 1, 2, pool={"bad": e}))
        self.refused(start("iadd", 1, 2, pool={"p": ["negative", 5],
                                              "q": ["negative", 3, "101"]}))
        evi.run(start("iadd", 1, 2, pool={"p": ["negative", 5], "q": 5}), "ordinary")
        self.refused(start("add", 1, 2, pool={"p": ["negative", 5]}, profile="a4-pair"))

    def test_operations(self):
        self.refused(start("iadd", 1, 2, profile="a4-pair"))
        self.refused(start("ineg", 1, profile="a4-pair"))
        self.refused(start("ineg", 1, 2))
        self.refused(start("iadd", 1))
        self.refused(start("inot", 1))
        self.refused(start("iadd", 1, sites={"n": ["prim", "ineg", ["o0", "o0"]],
                                             "o0": ["literal", "_in"]}))
        self.refused(start(None, sites={"n": ["prim", "iabs", ["k"]],
                                        "k": ["case_of", "a", "truth", [], "b"],
                                        "a": ["local", "d.p"], "b": ["literal", "_in"]}))

    def test_redeclared(self):
        doc = start("iadd", 1, 2, declarations=[["a", 1], ["undefined", 1]])
        report = json.loads(evi.run(doc, "ordinary")[0])["report"]
        self.assertEqual((report["cause"], report["locus"]["declaration_position"]),
                         ("built-in-choice-redeclared", 1))
        doc["context"]["descriptors"]["profile"] = "a4-pair"
        doc["program"]["definitions"]["d"]["sites"]["n"][1] = "add"
        lines = records(doc)
        self.assertEqual(lines[-1]["projection"]["result"], 3)
        self.assertEqual(lines[0]["start_context"]["choices"],
                         {"a": 1, "option": 2, "order": 3, "truth": 2, "undefined": 1})

    def test_command_line(self):
        def call(text, *args):
            with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as f:
                f.write(text)
            try:
                done = subprocess.run([sys.executable, os.path.join(HERE, "evi.py"), *args,
                                       f.name, "ordinary"], capture_output=True)
            finally:
                os.unlink(f.name)
            return done.returncode, done.stdout.decode()
        good, bad = start("iadd", 1, -2), start("ineg", 1, 2)
        code, out = call(json.dumps(good) + "\n" + json.dumps(bad) + "\n")
        answers = [json.loads(x) for x in out.splitlines()]
        self.assertEqual(code, 0)
        self.assertEqual(answers[0], evi.run(good, "ordinary"))
        self.assertIn("refused", answers[1])
        self.assertEqual(call(json.dumps(good), "--one"),
                         (0, "".join(x + "\n" for x in answers[0])))
        self.assertEqual(call(json.dumps(bad), "--one"), (2, ""))
        minus = json.dumps(good).replace("9999991", "-0")
        self.assertEqual(call(minus, "--one"), (2, ""))


class Edition4(unittest.TestCase):
    """a4-pair against the evaluator that evi.py started from; skipped if that is not there."""
    def test_as_before(self):
        base = os.path.join(HERE, "..", "base")
        if not os.path.exists(os.path.join(base, "ev4.py")):
            self.skipTest("no base")
        sys.path.insert(0, base)
        import ev4
        count = 0
        for op in ("add", "sub", "compare") + evi.SEVEN:
            for x, y in itertools.product((0, 1, 5, 6, 12, "t"), repeat=2):
                for W, C in ((10**5, 100), (50, 2), (10**5, 2), (6, 0)):
                    for after in (None, "before-quote", "hold", "commit"):
                        doc = start(op, x, y, W=W, C=C, profile="a4-pair",
                                    pool={"t": ["tuple", []]}, schedule=after and {
                                        "selection": ["d", "n", 1], "after": after, "cause": "c"})
                        for observer in ("ordinary", "linked-exact"):
                            self.assertEqual(evi.run(doc, observer), ev4.run(doc, observer))
                            count += 1
        self.assertEqual(count, 10 * 36 * 4 * 4 * 2)


if __name__ == "__main__":
    unittest.main()
