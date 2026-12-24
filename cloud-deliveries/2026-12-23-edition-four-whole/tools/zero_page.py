"""A shift of zero to the left as a row of its own, `shl.zero`: the page, the members, the descriptor, WORDS. usage: zero_page.py TREE"""
import json, re, sys
from pathlib import Path
E = Path(sys.argv[1])/"compiler/m2/editions/E4"
def edit(f, *ps):
    t = (E/f).read_bytes().decode()
    for a, b in ps: assert t.count(a) == 1, (f, t.count(a), a[:70]); t = t.replace(a, b)
    (E/f).write_bytes(t.encode())
edit("EDITION.md",
 ("the sixteen new rows as data", "the seventeen new rows as data"), ("the sixteen of table E4-b, 41 in all", "the seventeen of table E4-b, 42 in all"), ("and the seven operations: 41 rows", "and the seven operations: 42 rows"), ("lacks some of the 41 rows", "lacks some of the 42 rows"),
 ("also of the nine rows of E4-b that aren't of a wrong kind", "also of the ten rows of E4-b that aren't of a wrong kind"),
 ("| `shl.natural` | two numbers | a+u | bits(2(R+2)) | 4p | b+1+R | a+y, or 1 if x = 0 |", "| `shl.zero` | two numbers, x = 0 | 1 | bits(2(R+2)) | 4p | 1 | 1 |\n| `shl.natural` | two numbers, x > 0 | a+u | bits(2(R+2)) | 4p | b+R | a+y |"),
 ("For a shift there are at most b steps for the amount, one zero test (`shl` alone) and at most R digits written.", "For a shift there are at most b steps for the amount and at most R digits written. 0 shifted left is 0, whatever the amount, so `shl.zero` has one step for the one digit written."),
 ("so 7 divided by a computed zero takes the row `divmod.zero`.", "so 7 divided by a computed zero takes the row `divmod.zero`. With two numbers the left operand of `shl` is classified by its own width, before a certified stop is thought of: a ≥ 2 means above 0, and at a = 1 the zero mark decides. If it is 0, the row is `shl.zero`, whatever the amount and W are."),
 ("| **paired** | `divmod.zero`, `divmod.short`,", "| **paired** | `divmod.zero`, `divmod.short`, `shl.zero`,"),
 ("The zero mark is not used here: S for 1 shifted left is that for 0 shifted left. S is the set", "S is the set"),
 ("*Set*, *interval* and *point and interval* are the three ways in which the record writes them.", "*Set* and *interval* are the two ways in which the record writes them."),
 ("| `shl.natural`, a ≥ 2 | interval a+l..a+u |\n| `shl.natural`, a = 1, b = 1 | interval 1..2 |\n| `shl.natural`, a = 1, b ≥ 2 | point 1 and interval 1+l..1+u |\n", "| `shl.natural` | interval a+l..a+u |\n"),
 ("- D has the kind of S, with one exception: if the point and the lower end of a point and interval both become 0, D is the interval from 0 to the image of the upper end. If only the point becomes 0, they stay two, also when the lower end becomes 1.\n", "- D has the kind of S.\n"),
 ("**The certified stop of `shl`.** If b ≥ bits(W) + 2,", "**The certified stop of `shl`.** If x > 0 and b ≥ bits(W) + 2,"),
 (" Such an object means 2^power + plus − minus. The point 1 is a plain number.", " Such an object means 2^power + plus − minus."),
 ("- `minimum` is the point of D if there is one, else D's lower end as D writes it.", "- `minimum` is D's lower end as D writes it."),
 ("| `shl.natural` | operand 2, b−1 to 0, `amount`; and if a = 1, operand 1, 0 to 0, `zero-test` | operand 1, 0 to a−1, `copy`; none if x = 0 |", "| `shl.zero` | no size pass | none |\n| `shl.natural` | operand 2, b−1 to 0, `amount` | operand 1, 0 to a−1, `copy` |"),
 ("A committed natural row of `add`, `sub`, `mul`, `shl`, `shr`, `and`, `or`, `xor` forms one number.", "A committed natural row of `add`, `sub`, `mul`, `shl`, `shr`, `and`, `or`, `xor` forms one number, and so does `shl.zero`: its 0 is a formed one."),
 ("| SHIFT | the order", "| SHIFT | 0 shifted left is priced like any other number | the row `shl.zero` |\n| SHIFT | the order"),
 ("S is the point 1 and the interval from 1+8 to 1+15. In D the point has become 0, and each end has `minus` greater by C = 1.", "S is the interval from 1+8 to 1+15. In D each end has `minus` greater by C = 1."))
t = (E/"EDITION.md").read_text(encoding="utf-8")
edit("MEMBERS.md", ("**the natural rows of `add`, `sub`, `mul`, `shl`, `shr`, `and`, `or`, `xor`**", "**`shl.zero`, and the natural rows of `add`, `sub`, `mul`, `shl`, `shr`, `and`, `or`, `xor`**"))
m = (E/"MEMBERS.md").read_bytes().decode(); a = m.index("**point and interval**"); b = m.index('<a id="', a); print("goes from MEMBERS:\n"+m[a:b]); m = m[:a]+m[b:]; (E/"MEMBERS.md").write_bytes(m.encode())
edit("WORDS.md", ("so it is that of the greatest amount with as many digits.", "so it is that of the greatest amount with as many digits. Only 0 is cheap to shift: 0 shifted left by 1000 is 0, for [25,1]."))
p = E/"descriptor.json"; raw = p.read_bytes().decode(); d = json.loads(raw); dump = lambda d: json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":"))+"\n"; assert dump(d) == raw
d["row_count"] = 42; d["prerequisites"]["shl"] = ["shl.zero", "shl.natural", "shl.wrong-kind"]
d["rows"]["shl.zero"] = {"R": "1", "T": "4*p", "c": "1", "gamma": "1", "kind": "event", "p": "bits(2*(R+2))", "steps": "paired", "when": "two numbers, x = 0 by the zero mark", "work": "a+b+R+T+gamma"}
d["rows"]["shl.natural"].update(c="a+y", gamma="b+R", when="two numbers, x > 0"); d["widths"]["S"]["shl.natural"] = [["always", "interval", "a+l", "a+u"]]; d["widths"]["encoding"] = "the first case that fits: condition, kind, then the members of a set or the ends of an interval"
d["digit_ranges"]["shl.natural"] = {"size": [{"first": "b-1", "last": "0", "position": 2, "sweep": "amount"}], "stage": [{"first": "0", "last": "a-1", "position": 1, "sweep": "copy"}]}; d["digit_ranges"]["shl.zero"] = {"size": None, "stage": []}
p.write_bytes(dump(d).encode())
