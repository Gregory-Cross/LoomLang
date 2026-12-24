"""after_reader.py TREE : what the independent reader found, on the pages and in a4_page.py. The two patches own-stop and judges-and-pins go in before it."""
import sys
from pathlib import Path
R = Path(sys.argv[1])
def edit(f, *pairs):
    t = (R/f).read_bytes().decode()
    for a, b in pairs: assert t.count(a) == 1, (f, t.count(a), a[:70]); t = t.replace(a, b)
    (R/f).write_bytes(t.encode())
E4 = "compiler/m2/editions/E4/"; D = "compiler/m2/development/"
edit(E4+"EDITION.md",
    ("in place of the line of that call or event, in the form of a stop at `hold` with the cause `stack guard` or `memory guard`, and after it", "in place of the line of that call, or of an event that has reached its FullHold, in the form of a stop at `hold` with the cause `stack guard` or `memory guard`, but with `\"unreached\"` as `route` also for `add` and `sub`, and after it"),
    ("A cut line counts here if its bytes are the beginning of such a line.", "A cut line counts here if its bytes are the beginning of such a line and no longer that of the expected one."),
    ("are not exactly those of a stop at `hold` there, it is a difference.", "are not exactly those of such a stop there, it is a difference."))
edit(E4+"MEMBERS.md", ("`add.natural` and `sub.natural` keep their route at a stop at `hold`.", "`add.natural` and `sub.natural` keep their route at a stop at `hold` that the schedule ordered. At a compiled program's own stop (E4-e) theirs is `\"unreached\"` too."))
edit(E4+"WORDS.md", ("Work depends only on how many binary digits the operands have.", "Work depends only on how many binary digits the operands have, and on whether a divisor or a number shifted left is 0."))
edit(E4+"tests/README.md", ("| your program met a limit, crashed, was too slow, or ended with exit 2 without a word.", "| your program met a limit, crashed, was too slow, ended with exit 2 without a word, or wrote the whole right record and ended with another exit than 0."))
edit(D+"a4_set.py", ("in both build modes: 2,208 runs.", "in both build modes: 2,260 runs."))
edit(D+"a4_page.py",
    ("Each must\nbe seen. A sentence outside the tables that says something else than its table isn't seen here.\"\"\"", "Each must\nbe seen. A sentence outside the tables that says something else than its table isn't seen here. The phases, the certified stop and the counts in the text\naren't read.\"\"\""),
    ('''        for name in sorted(set(d["digit_ranges"]) - set(page.digits)):
            out.append("the page has no digits for " + name)
''', '''        for name in sorted(set(d["digit_ranges"]) ^ set(page.digits) - {"divmod.zero", "wrong"}):
            out.append("only one of the two has digits for " + name)
        if d["row_count"] != 25 + len(d["rows"]) or {k: sorted(v) for k, v in d["prerequisites"].items()} != {op: sorted(r for r in d["rows"] if r.startswith(op + ".")) for op in SEVEN}:
            out.append("the descriptor's count of rows, or its rows for each operation")
'''),
    ('''                rows += ["add.natural",''', '''                for op, name in zip(SEVEN, rows):
                    fits = [k.split(" ")[0] for k, v in page.prices.items() if k.startswith(op + ".") and "wrong" not in k and all(value(formula(g), base) for g in v["when"].replace("two numbers", "").strip(" ,").split(", ") if g)]
                    if fits != [name]:
                        out.append("%s, %d and %d: the page has the rows %s" % (op, x, y, fits))
                rows += ["add.natural",'''),
    ('''(r"(\\d+) shifted left by (\\d+) is \\d+, for''', '''(r"(\\d+) shifted left by (\\d+) is 0, for \\[(\\d+),(\\d+)\\]", "shl", 3), (r"(\\d+) shifted left by (\\d+) is [1-9]\\d*, for'''),
    ('''("2·2 costs [56,3]", "2·2 costs [57,3]")):''', '''("2·2 costs [56,3]", "2·2 costs [57,3]"),
                     ("| two numbers, x = 0 |", "| two numbers, y = 0 |"), ("| two numbers, x > 0 |", "| two numbers |"), ("| y > 0, a < b |", "| y > 0, a ≤ b |"), ("| y > 0, a ≥ b |", "| y > 0, a > b |"), ("| `shl.zero` | no size pass | none |\\n", "")):'''),
    ('''    print(json.dumps(dict(rows=len(Page(page).prices), twins=n + 1, failed''', '''    if not differences(page, dict(d, row_count=d["row_count"] + 1), top=1) or not differences(page, dict(d, prerequisites=dict(d["prerequisites"], shl=["shl.natural"])), top=1):
        failed.append("not seen: the count of rows, or the rows of an operation")
    print(json.dumps(dict(rows=len(Page(page).prices), twins=n + 3, failed'''))
edit(D+"broken_off_test.py",
    ("projection=dict(stop=dict(cause=cause)), private", "projection=dict(later_readable_state={}, public_actions=[], stop=dict(cause=cause)), private"),
    ('''    ("the program's own stop and nothing after it, exit 0", BEFORE + STOP, 0, b"", OPEN),
''', '''    ("the program's own stop and nothing after it, exit 0", BEFORE + STOP, 0, b"", OPEN),
    ("the program's own stop, cut in its line, exit 0", BEFORE + STOP[:-200], 0, b"", OPEN),
    ("the program's own stop, then the other cause", BEFORE + STOP + END.replace(b'"memory guard"', b'"stack guard"'), 3, GUARD, WRONG),
'''))
