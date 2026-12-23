"""Write MEMBERS.md and members.json from table.py. --check compares with what is on disk and writes nothing."""
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from table import TABLES

HERE = Path(__file__).resolve().parent
EXPRESSIONS = [("add", "bits(left+right)"), ("sub", "bits(max(left-right,0))"), ("mul", "bits(left*right)"), ("divmod", "3+bits(quotient)+bits(remainder)"), ("shl", "bits(left<<right)"),
               ("shr", "bits(left>>right)"), ("and", "bits(left&right)"), ("or", "bits(left|right)"), ("xor", "bits(left^right)")]
HEAD = """# E4 · The members of every line

**PROPOSED.** This page is part of the text of [E4](EDITION.md) and is made from `members/table.py`. A *member* is one name with its value in an object of the record. An object has exactly the members listed for it.

**How to write a line.** Sort the members of every object by the bytes of their names, so capital letters come first, then `_`, then small letters. The tables show this order. No space outside a text, no byte-order mark, one line feed after each line. A number is written in decimal without leading zeros, however long it is. In a text only `"` and `\\` get a backslash. A list keeps its order.

**Forms.** *number*: a natural number. *pair*: the list of two numbers [work, construction]. *text*: a JSON text. *truth*: `true` or `false`. *reference*: a name of E4-c, which is a pool label (a text), `["canonical","natural-zero"]`, `["formed",k]`, `["builtin","empty-tuple"]` or `["builtin","none"]`. *map*: an object whose member names are not fixed here. *requested*: a pair in which one or both numbers can be `null`; *deficits* likewise. An empty second column means: always.

In a start, `["natural",w,s]` is the number of width w with the digits s, **the lowest digit first**. In the record `binary_digits` has the highest first.

W and C are what is left when the event is reached (`balances_before`), w and c its price. The other letters are those of E4-b.

**The lines of a run, in order.** One `private-event` for each event reached. Between them the `private-structure` lines: `analysis-enter` before the subject; `analysis-select` after it and before the chosen body; `let-extension` after the initializer and before the body; `rule-selection` right after the line of the call of a definition with rules, before its body, and also if that call was refused for work. A call that is interrupted has no such line, not even after its Commit. When a run stops, one `analysis-subject-cut` for each analysis whose subject is still being evaluated, the innermost first. A call that no rule matches is no stop: such a run has none of these lines. Last the `public-projection`. The two observers buy two separate records.
"""


def shown(form):
    out = []
    for f in form.split(" or "):
        many = f.startswith("list of ")
        f = f[8:] if many else f
        f = "`\"%s\"`" % f[1:] if f.startswith("=") else "`%s`" % f if f in ("[]", "{}", "null") else f[1:].replace("_", " ") if f in ("@requested", "@deficits") else "[%s](#t-%s)" % (f[1:], f[1:]) if f.startswith("@") else "`[\"canonical\",\"natural-zero\"]`" if f == "zero" else f
        out.append("list of " + f if many else f)
    return " or ".join(out)


def rows(table):
    lines = ["| Member | When | Form | Value |", "|---|---|---|---|"]
    return lines + ["| `%s` | %s | %s | %s |" % (m, w, shown(f), v) for m, w, f, v in table]


def page():
    out = [HEAD]
    for name, title, note, body in TABLES:
        out.append('<a id="t-%s"></a>\n\n%s %s\n' % (name, "##" if title.startswith("Line") else "###", title))
        if note:
            out.append(note + "\n")
        for variant, table in body.items() if isinstance(body, dict) else [(None, body)] if body else []:
            if variant:
                out.append("**%s**\n" % (variant if " " in variant else "`%s`" % variant if re.fullmatch("[a-z-]+", variant) and name == "private-structure" else variant))
            out.append("\n".join(rows(table)) + "\n")
        if name == "fragment-quote":
            out.append("The phases of a row and their order are in E4-b.\n")
        if name == "symbolic_deficit":
            out.append("| Operation | E |\n|---|---|\n" + "\n".join("| `%s` | `%s` |" % (a, b.replace("|", "\\|")) for a, b in EXPRESSIONS) + "\n")
    return "\n".join(out).replace("list of any", "list")


def data():
    return json.dumps([{"id": i, "title": t, "note": n, "members": [dict(zip(("name", "when", "form", "value"), r)) for r in b] if isinstance(b, list) else None,
                        "variants": {k: [dict(zip(("name", "when", "form", "value"), r)) for r in v] for k, v in b.items()} if isinstance(b, dict) else None} for i, t, n, b in TABLES],
                      ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    for path, text in ((HERE.parent / "MEMBERS.md", page()), (HERE / "members.json", data())):
        if "--check" in sys.argv:
            if path.read_text(encoding="utf-8") != text:
                sys.exit("%s differs from table.py" % path.name)
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
    print("ok")
