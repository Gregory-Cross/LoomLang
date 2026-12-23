"""Small starts for what the 22 and the grid miss. Own notation of panel_own.py.."""
from panel_own import chain, document
import panel_own
p = ("v", "p"); loop = (["p"], ("of", p, "a", [(0, "s", ("call", "f", ("v", "s"))), (1, "b", ("v", "b"))], None))
main = (["p"], ("call", "f", p))
X = {}
# X1. T-select-3 with the second of three visits of the arm's read bought: neither the first nor the last. In document() the arm's read is site n1 of f.
X["X1-second-visit"] = document("X1", chain(3, 7), {"main": main, "f": loop}, selection=("f", "n1", 2))
# X2. The call that is refused is the bought event.
X["X2-bought-refused"] = document("X2", chain(0, 7), {"main": main, "f": loop}, W=2, C=0, selection=("main", "n1", 1))
# X3. A subject inside a subject, cut at the inner read.
inner = ("of", p, "a", [(0, "x", ("v", "x")), (1, "x", ("v", "x"))], None)
X["X3-two-subjects-cut"] = document("X3", ("a", 0, ("a", 1, 7)), {"main": (["p"], ("of", inner, "a", [(0, "x", ("v", "x")), (1, "x", ("v", "x"))], None))}, W=1, C=0)
# X4. The self call hands its two parameters over crosswise.
X["X4-crosswise"] = document("X4", ("a", 0, 7), {"main": (["p"], ("call", "f", p, ("k", "a", 1, ("n", 9)))),
    "f": (["p", "q"], ("of", p, "a", [(0, "x", ("call", "f", ("v", "q"), p)), (1, "x", ("v", "q"))], None))})
# X5. One tuple formed twice.
X["X5-equal-tuple"] = document("X5", 7, {"main": (["p"], ("t", ("t", p), ("t", p)))})
# X6. The first head binds x to the first argument and fails at the second; the second head binds x to the second argument.
X["X6-name-again"] = document("X6", ("a", 1, 7), {"main": (["p"], ("call", "f", ("n", 9), p)), "f": (["u", "v"], [(["x", ("a", 0, "z")], ("v", "x")), (["y", "x"], ("v", "x"))])})
# X7. A natural given to a constructor head: the second head answers.
X["X7-natural-to-a-tag"] = document("X7", 7, {"main": main, "f": (["p"], [([("a", 0, "z")], ("n", 9)), (["x"], ("v", "x"))])})
# X8. The second rule answers first, then the self call needs the first rule. With the author's chains the chosen rules only go up (0, 0, 1).
X["X8-back-to-rule-0"] = document("X8", ("a", 1, ("a", 0, 7)), {"main": main, "f": (["p"], [([("a", 0, "x")], ("v", "x")), ([("a", 1, "z")], ("call", "f", ("v", "z")))])})
EXTRA = X
