# Places that a reader of the first 272 found still without a document, and that a document can show.
P, L = ["local", "d.p"], (lambda x: ["literal", x])
AN = {"k": ["case_of", "s", "option", [], "o"], "s": P, "o": L("x")}      # an analysis with nothing but an else
def minus(s): return s.replace('"x":0', '"x":-0', 1) if s.count('"x":0') == 1 else 1 / 0
doc("refuses-minus-zero", "-0 in the pool: a number has no sign, though many readers take this one for 0 (E4-a, Text)", {"r": P}, {"x": 0}, exit=2, text=minus)
doc("two-grounds-for-one-observer", "an empty grant is one ground, and a selection at visit 0 is one more for linked-exact alone: a report for ordinary, a refusal for linked-exact (E4-d)",
    {"r": P}, {"x": 5}, change=lambda d: d.update(grant={}, selection=["d", "r", 0]), exit={"ordinary": 0, "linked-exact": 2})
doc("screen-under-one-let", "the left operand of a product is one let whose body is an analysis: the screen looks past a single let too (E4-d)",
    {"r": ["prim", "mul", ["l", "b"]], "l": ["let", "i", "k"], "i": L("x"), "b": L("x"), **AN}, {"x": 5}, exit=2)
doc("stopped-in-a-branch-before-its-quote", "the body of a chosen branch is stopped before its quote: its analysis has selected, so it isn't cut (E4-e)",
    {"r": ["case_of", "s", "option", [[1, "b"]], "e"], "s": ["case", "option", 1, "a"], "a": P, "b": ["local", "d.r.b0"], "e": L("x")}, {"x": 5}, stop=(("d", "b", 1), "before-quote", "why"), select=("d", "b", 1))
FAR = 2 ** 300 - 1      # an amount of 300 digits: more than a byte can count
doc("zero-shifted-by-300-digits", "0 shifted left by an amount of 300 digits is 0 for its small price, never the certified stop (E4-b, What a quote may use)", {"r": ["prim", "shl", ["a", "b"]], "a": P, "b": L("y")}, {"x": 0, "y": FAR}, paid())
doc("one-shifted-by-300-digits", "1 shifted left by an amount of 300 digits: the certified stop, with the ends of its interval written as powers (E4-b, The certified stop of `shl`)", {"r": ["prim", "shl", ["a", "b"]], "a": P, "b": L("y")}, {"x": 1, "y": FAR}, left(("d", "r", 1), 9, 1))
