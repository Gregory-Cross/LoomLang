"""last_words.py TREE : the last sentences of the pages, the rows of the register with the names of the owner's records, and the thanks. Stops if a place isn't there exactly once."""
import sys
from pathlib import Path
R = Path(sys.argv[1])
def edit(f, *pairs):
    t = (R/f).read_bytes().decode()
    for a, b in pairs: assert t.count(a) == 1, (f, t.count(a), a[:70]); t = t.replace(a, b)
    (R/f).write_bytes(t.encode())
E4, REC = "compiler/m2/editions/E4/", "owner-record-2026-12-23-"
edit(E4+"EDITION.md", ("in a definition that nobody calls, or is inside such a value. Nothing", "in a definition that nobody calls, or is inside such a value, at any depth. Nothing"))
edit(E4+"MEMBERS.md",
    ("The event itself is never among them. A call", "The event itself is never among them, not even when it is stopped before its quote. A call"),
    ('if some head has only variables, else `"coverage-unestablished"`. `{}`', 'if some head has only variables, else `"coverage-unestablished"`. A head without patterns, which a definition without parameters has, counts as one that has only variables. `{}`'),
    ("| `argument_origin` | the argument is a bare none |", "| `argument_origin` | the argument is a bare none, also if the variable stands for a value inside it, at any depth |"),
    ("c ≤ C, also if the work fails", "c ≤ C, tested by itself: it can be `true` when the work fails"))
def row(name, text, rec): return "| **SOURCE · %s.** %s | `%s%s.json` |\n" % (name, text, REC, rec)
OPS, POINTS = "five-choices-of-edition-4", "four-judging-points-and-shift-of-zero"
five = "".join(row(n, t, OPS) for n, t in (
    ("Steps of `and`, `or` and `xor`", "In edition 4 their price counts R+1 steps, where R is the greatest width that the result can have. `[decided]` See E4-b of edition 4."),
    ("Order of the three values of a division", "Quotient, remainder, tuple: in this order they take their numbers. `[decided]` See E4-c of edition 4."),
    ("Division without room", "A division for whose workspace there is no room ends as incomplete and writes no line. `[decided]` See E4-e of edition 4."),
    ("What a refused division shows", "When a long division is refused for work, its record gives the narrower range of possible constructions, which begins at max(5, a−b+4), a and b being the widths of dividend and divisor. `[decided]` See the table of S in E4-b of edition 4, where a divisor of width 1 has a row of its own kind."),
    ("Steps of a short division", "A division by a longer number counts R steps and not 2R. `[decided]` See E4-b of edition 4 and [DIVISION-PRICE.md](../../compiler/m2/editions/E4/DIVISION-PRICE.md).")))
four = "".join(row(n, t, POINTS) for n, t in (
    ("No room for a line of the record", "A program that has no room for the next line may write that into the record and stop. Then it has given no answer, and what stands before must be right. `[decided]` See E4-e of edition 4."),
    ("A whole record, then a failure", "A complete and right record counts as no answer if the program then reports a failure. `[decided]` See E4-f of edition 4."),
    ("Refusing an allowed document", "A program that refuses a document which the page allows is wrong, not merely without an answer. `[decided]` See E4-f of edition 4."),
    ("A program that lacks an operation", "It must not report the lack as a refusal of the document. `[decided]` See E4-g of edition 4."),
    ("Zero shifted left", "It has a price row of its own, `shl.zero`. `[decided]` See E4-b of edition 4.")))
p = R/"docs/design/DECISIONS.md"; t = p.read_bytes().decode(); L = t.splitlines(True)
NAMES = {"Price of a long division": "both-price-changes-and-pages", "No digit twice": "both-price-changes-and-pages", "Calls in last place": "refused-review-and-last-place-in-edition-4",
    "What the lines of a record leave out": "what-a-run-record-is", **{"How a run is judged, %s rule" % n: "judging-rules-and-eight-cloud-sessions" for n in ("first", "second", "third", "fourth", "fifth")}}
mine = []
for n, rec in NAMES.items():
    r = [l for l in L if l.startswith("| **SOURCE · %s.**" % n)]; assert len(r) == 1 and r[0].endswith("| RECORD NAME |\n"), n
    L.remove(r[0]); mine.append(r[0].replace("| RECORD NAME |", "| `%s%s.json` |" % (REC, rec)))
# before the row "Pages for visitors", so that the patch fits whatever main adds at the end of the table
at = [i for i, l in enumerate(L) if l.startswith("| **SOURCE · Pages for visitors.**")]; assert len(at) == 1
t = "".join(L[:at[0]] + mine[:2] + five.splitlines(True) + mine[2:3] + mine[4:] + four.splitlines(True) + mine[3:4] + L[at[0]:])
a = "\n## Older decisions, entered on 2026-12-23\n"; assert t.count(a) == 1 and "RECORD NAME" not in t
t = t.replace("## Decisions of 2026-12-23\n", "## Decisions of 2026-12-23\n\nThanks to nnevess, who wrote an evaluator of edition 3 from the pages alone ([evaluator-rust](../../contrib/evaluator-rust/REPORT.md)) and found places in them that can be read in two ways. Edition 4 settles them.\n", 1)
p.write_bytes(t.encode())
edit("docs/design/DESIGN.md", ("(Owner record RECORD NAME, 2026-12-23.", "(Owner record `%sboth-price-changes-and-pages.json`." % REC),
    ("For zero it is one. A failed check builds no shifted value. | `[proposed]` |\n", "For zero it is one. A failed check builds no shifted value. | `[proposed]` |\n| Edition 4, 0 shifted left | the price is that of the row `shl.zero`, which grows only with the width of the amount | `[decided]` |\n"))
a = "The folder `playground/` is an exception. It came later, as an outside contribution by SpysyWeeb on GitHub, and this page does not describe how it was made.\n"
edit("docs/about/HOW-IT-WAS-BUILT.md", (a, a+"\nAnother outside contribution, by nnevess on GitHub, is an evaluator of edition 3 written with Claude Code from the pages alone, in `contrib/evaluator-rust/`. On the way nnevess found places in the pages that can be read in two ways, and edition 4 settles them. Thank you.\n"))
