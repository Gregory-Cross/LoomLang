"""The tables of editions/E4/EDITION.md held against editions/E4/descriptor.json: prices, kinds of row, the sets S, digits read, and the worked prices.
python -B a4_page.py     some seconds, nothing is built or written

Both sides are worked out for all operands below 32 and compared as numbers, so each may write a formula in its own way. The letters u, l, B, K, m
and the sum w are read from the page too. The twins are pages with one formula made greater by 1, with a row left out, or with a word changed. Each must
be seen. A sentence outside the tables that says something else than its table isn't seen here. The phases, the certified stop and the counts in the text
aren't read."""
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import plan_runs

E4 = HERE.parent / "editions/E4"
TOP = 32
SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
FUNCTIONS = dict(bits=lambda n: max(1, n.bit_length()), max=max, min=min)
LETTERS = "abcfhlmpqrtuvwxyBKLRT"


class Bad(Exception):
    """The page has something that this test can't read, or that isn't so."""


def formula(text):
    """A formula as the page writes it, with products like 8p, ab or 2(a+b), as Python text."""
    out, before = [], False  # before: may the next thing be multiplied with what stands before it?
    text = text.strip().replace("−", "-").replace("·", "*").replace("γ", "g")
    for token in re.findall(r"bits|max|min|\d+|[A-Za-z]|\S", text):
        name = token in FUNCTIONS
        if not (name or token.isdigit() or token in LETTERS or token in "g(),+-*^≥≤≠=<>"):
            raise Bad("can't read %r in %r" % (token, text))
        starts = name or token.isdigit() or token.isalpha() or token == "("
        out.append(("*" if before and starts else "") + {"^": "**", "≥": ">=", "≤": "<=", "≠": "!=", "=": "=="}.get(token, token))
        before = not name and (token.isdigit() or token.isalpha() or token == ")")
    return "".join(out)


def value(text, names):
    return eval(text, {"__builtins__": {}, **FUNCTIONS}, names)


def table(page, title):
    """The rows of the first table after this title, as lists of cells."""
    if page.count(title) != 1:
        raise Bad("%d places say %r" % (page.count(title), title))
    lines = page[page.index(title):].split("\n")
    at = next(i for i, line in enumerate(lines) if line.startswith("|"))
    rows = []
    for line in lines[at + 2:]:
        if not line.startswith("|"):
            break
        rows.append([c.strip() for c in line.strip().strip("|").split(" | ")])
    return rows


def named(cell):
    return re.findall(r"`([a-z]+\.[a-z-]+)`", cell)


def one(pattern, text, what):
    found = re.findall(pattern, text)
    if len(found) != 1:
        raise Bad("%s stands %d times" % (what, len(found)))
    return found[0]


class Page:
    def __init__(self, page):
        self.prices, self.where = {}, {}
        for cells in table(page, "**Table E4-b, prices.**"):
            row, when, R, p, T, gamma, c = cells
            for name in named(row):
                key = name + (" far" if "far" in row else " near" if "near" in row else "")
                if key in self.prices:
                    raise Bad("two rows for " + key)
                self.prices[key] = dict(when=when, R=R, p=p.replace(", shown but not used", ""), T=T, gamma=gamma, c=c)
        words = one(r"\*\*Table E4-b, prices\.\*\*([^\n]*)", page, "the paragraph of the prices")
        self.letters = {k: formula(one(p, words, k)) for k, p in dict(
            m=r"m = (max\(a,b\))", u=r"let u = (2\^b−1)", l=r"l = (2\^\(b−1\)), the least, but l = 0 if b = 1", B=r"let B = (b\+1)", K=r"K = (max\(1, a−b\+1\))",
            w=r"\*\*w = ([^*]*)\*\*").items()}
        self.wrong = one(r"For a wrong kind, w = ([^\n.]*)\.", page, "the price of a wrong kind")
        self.kinds = {}
        for kind, rows, *_ in table(page, "**The phases of an event, in order.**"):
            for name in named(rows):
                self.kinds.setdefault(name, set()).add(re.sub(" by its headers", "", kind.replace("**", "")))
        self.sets = {}
        for row, text in table(page, "**S and D.**"):
            for name in named(row):
                guard = row.split("`, ")[1] if "`, " in row else ""
                self.sets.setdefault(name, []).append((guard, text))
        self.digits = {}
        for row, size, stage in table(page, "**Table E4-b, digits read.**"):
            for name in named(row) or (["compare.same-width"] if "`compare`, a = b" in row else ["compare.different-width"] if "`compare`, a ≠ b" in row else ["wrong"]):
                self.digits[name] = (size, stage)

    def row(self, name, names):
        """R, p, T, gamma, c and w of this row for these operands."""
        key = name
        if name == "shr.natural":
            fits = [k for k in (name + " near", name + " far") if value(formula(self.prices[k]["when"]), names)]
            if len(fits) != 1:
                raise Bad("near and far both or neither")
            key = fits[0]
        cells, names, got = self.prices[key], dict(names), {}
        if name.endswith(".wrong-kind"):
            return {}
        for k in "mBKu":
            names[k] = value(self.letters[k], names)
        names["l"] = 0 if names["b"] == 1 else value(self.letters["l"], names)
        for k in ("R", "p", "T", "gamma"):
            got[k] = names["g" if k == "gamma" else k] = value(formula(cells[k]), names)
        text = cells["c"]
        if text == "bits of the result":
            got["c"] = FUNCTIONS["bits"]({"and": names["x"] & names["y"], "or": names["x"] | names["y"], "xor": names["x"] ^ names["y"]}[name.split(".")[0]])
        else:
            other = re.fullmatch(r"(.*), or (\d+) if (x = 0)", text)
            got["c"] = value(formula(other[2] if other and names["x"] == 0 else other[1] if other else text), names)
        return dict(got, w=value(self.letters["w"].replace(" ", ""), names), names=names)

    def possible(self, name, names):
        """The kind and the numbers of S."""
        for guard, text in self.sets[name]:
            if guard in ("near", "far"):
                if value(formula(self.prices[name + " " + guard]["when"]), names) is False:
                    continue
            elif guard and not all(value(formula(g), names) for g in guard.split(", ")):
                continue
            for clause in re.split(r"; |, (?=else)", text):
                body, _, condition = clause.partition(" if ")
                chain = re.fullmatch(r"a = b ≥ 2", condition)
                if condition and not (names["a"] == names["b"] >= 2 if chain else value(formula(condition), names)):
                    continue
                body = body.replace("else ", "")
                if body.startswith("set {"):
                    return "set", {value(formula(x), names) for x in split(body[5:-1])}
                point = re.fullmatch(r"(?:point (\d+) and )?interval (.*)\.\.(.*)", body)
                low, high = (value(formula(x), names) for x in point.groups()[1:])
                return ("point-interval", {int(point[1]), *range(low, high + 1)}) if point[1] else ("interval", set(range(low, high + 1)))
        raise Bad("no case of S fits " + name)

    def ranges(self, name, at, names):
        """The digits that the pass reads: (operand, first, last, sweep) in order, or None if there is no such pass."""
        cell = self.digits[name][at]
        if cell.startswith("no size pass"):
            return None
        if at == 1 and cell == "the same":
            cell = self.digits[name][0]
        if cell.startswith("none"):
            return []
        cell = re.sub(r"\. .*", "", cell)
        both = re.fullmatch(r"operand 1 with v = a, then operand 2 with v = b: (?:from )?(.*?) (?:down )?to (.*?), `(\w+)`(?:, where [^;]*)?(?:; none if (.*))?", cell)
        if both:
            out = []
            for position, v in ((1, "a"), (2, "b")):
                n = dict(names, v=names[v])
                if not (both[4] and value(formula(both[4]), n)):
                    out.append((position, value(formula(both[1]), n), value(formula(both[2]), n), both[3]))
            return out
        if name == "compare.same-width":
            sweep = one(r"`(\w+)`", cell, "the sweep of compare")
            if "each from a−1 down to the highest place at which x and y differ, or to 0 if they are equal" not in cell:
                raise Bad("the digits of compare are told in other words")
            return [(k, names["a"] - 1, names["f"], sweep) for k in (1, 2)]
        out = []
        for part in cell.split("; "):
            none = re.fullmatch(r"none if (.*)", part)
            if none:
                if value(formula(none[1]), names):
                    out.pop()
                continue
            m = re.fullmatch(r"(?:and if (.*?), )?operand ([12]), (.*?) to (.*?), `([\w-]+)`", part)
            if not m:
                raise Bad("can't read the digits %r" % part)
            if not m[1] or value(formula(m[1]), names):
                out.append((int(m[2]), value(formula(m[3]), names), value(formula(m[4]), names), m[5]))
        return out


def split(text):
    """At the commas outside of brackets."""
    out, depth = [""], 0
    for c in text:
        depth += (c == "(") - (c == ")")
        if c == "," and not depth:
            out.append("")
        else:
            out[-1] += c
    return out


def told(d, name, member, names):
    ranges = d["digit_ranges"][name][member]
    return ranges if ranges is None else [(r["position"], value(r["first"], names), value(r["last"], names), r["sweep"]) for r in ranges if "if" not in r or value(condition(r["if"]), names)]


def condition(text):
    return re.sub(r"(?<![<>=!])=(?!=)", "==", text)


def of_the_descriptor(cases, names):
    for when, kind, *ends in cases:
        if when in ("else", "always") or (names["a"] == names["b"] >= 2 if when == "a=b>=2" else value(condition(when), names)):
            n = [value(e, names) for e in ends]
            return kind, set(n) if kind == "set" else set(range(n[0], n[1] + 1)) if kind == "interval" else {n[0], *range(n[1], n[2] + 1)}


def differences(text, d, words="", top=TOP):
    """What the page and the descriptor say differently, each as a sentence, at most a few."""
    out, bits = [], FUNCTIONS["bits"]
    try:
        page = Page(text)
        for name in sorted({k.split(" ")[0] for k in page.prices} ^ set(d["rows"])):
            out.append("only one of the two has the row " + name)
        for name, row in d["rows"].items():
            if page.kinds.get(name, {"work only"}) != {row["steps"]}:
                out.append("%s: %s on the page, %s in the descriptor" % (name, page.kinds.get(name), row["steps"]))
            if name.endswith(".wrong-kind") and ([page.prices[name][k] for k in ("when", "R", "p", "T", "gamma", "c")] != [row["when"], "0", "–", "0", "1", "0"] or page.wrong.replace(" ", "") != row["work"]):
                out.append(name + ": another price")
        for name in sorted(set(d["widths"]["S"]) ^ set(page.sets)):
            out.append("only one of the two has a set S for " + name)
        for name in sorted(set(d["digit_ranges"]) ^ set(page.digits) - {"divmod.zero", "wrong"}):
            out.append("only one of the two has digits for " + name)
        if d["row_count"] != 25 + len(d["rows"]) or {k: sorted(v) for k, v in d["prerequisites"].items()} != {op: sorted(r for r in d["rows"] if r.startswith(op + ".")) for op in SEVEN}:
            out.append("the descriptor's count of rows, or its rows for each operation")
        for x in range(top):
            for y in range(top):
                a, b = bits(x), bits(y)
                base = dict(x=x, y=y, a=a, b=b, m=max(a, b), u=2 ** b - 1, l=0 if b == 1 else 2 ** (b - 1), f=max(0, (x ^ y).bit_length() - 1))
                rows = [op + (".zero" if op == "shl" and x == 0 else ".natural" if op != "divmod" else ".zero" if y == 0 else ".short" if a < b else ".funded") for op in SEVEN]
                for op, name in zip(SEVEN, rows):
                    fits = [k.split(" ")[0] for k, v in page.prices.items() if k.startswith(op + ".") and "wrong" not in k and all(value(formula(g), base) for g in v["when"].replace("two numbers", "").strip(" ,").split(", ") if g)]
                    if fits != [name]:
                        out.append("%s, %d and %d: the page has the rows %s" % (op, x, y, fits))
                rows += ["add.natural", "sub.natural", "compare.same-width" if a == b else "compare.different-width"]
                for name in rows:
                    names = dict(base, q=x // y if y else 0, r=x % y if y else x, t=min(a, b) if name[:3] == "and" else max(a, b), c=bits(x + y) if name[:3] == "add" else bits(max(x - y, 0)))
                    what = "%s, %d and %d: " % (name, x, y)
                    if name in d["rows"]:
                        if name[:3] == "shl":
                            names["R"] = value(d["rows"][name]["R"], names)
                        want = {}
                        for member in ("p", "R", "T", "gamma", "c", "work"):
                            want[member] = names[member] = value(d["rows"][name][member], names)
                        want["w"] = want.pop("work")
                        got = page.row(name, dict(base, q=names["q"], r=names["r"]))
                        names.update(K=got["names"]["K"], B=got["names"]["B"])
                        out += [what + "%s is %d on the page, %d in the descriptor" % (k, got[k], want[k]) for k in want if got[k] != want[k]]
                    if name in d["widths"]["S"] and page.possible(name, names) != of_the_descriptor(d["widths"]["S"][name], names):
                        out.append(what + "another set S")
                    if name in d["digit_ranges"]:
                        for at, member in enumerate(("size", "stage")):
                            got, want = page.ranges(name, at, names), told(d, name, member, names)
                            if name == "shr.natural" and member == "size" and want == []:
                                got = [] if "far row has no size pass" in page.digits[name][0] else got
                            if got != want:
                                out.append(what + "digits of the %s: %s on the page, %s in the descriptor" % (member, got, want))
                if len(out) > 5:
                    return out
        for pattern, op in ((r"(\d+)·(\d+) costs \[(\d+),(\d+)\]", "mul"), (r"(\d+) ÷ (\d+) costs \[(\d+),(\d+)\]", "divmod"), (r"(\d+) `and` (\d+), which is \d+, costs \[(\d+),(\d+)\]", "and")):
            found = [tuple(map(int, m)) for m in re.findall(pattern, text)]
            out += ["%d %s %d costs [%d,%d] on the page" % (x, op, y, w, c) for x, y, w, c in found if plan_runs.price(op, [x, y], None)[:2] != (w, c)] + ([] if found else ["no worked price for " + op])
        for pattern, op, last in WORDS if words else ():
            m = re.search(pattern, words)
            if not m or plan_runs.price(op, [int(m[1]), int(m[2])], None)[:2] != (int(m[last]), int(m[last + 1])):
                out.append("WORDS.md, %s: %s" % (op, m and m[0]))
    except Bad as e:
        out.append(str(e))
    except Exception as e:  # a cell that isn't a formula any more
        out.append("%s: %s" % (type(e).__name__, e))
    return out


WORDS = [(r"with (\d+) and (\d+) gives \d+ and costs \[(\d+),(\d+)\]", "mul", 3), (r": (\d+) by (\d+) gives ⟨3,2⟩ and costs \[(\d+),(\d+)\]", "divmod", 3), (r": (\d+) by (\d+) gives ⟨0,7⟩ and costs \[(\d+),(\d+)\]", "divmod", 3),
         (r": (\d+) by (\d+) gives ⟨0,2⟩ and costs \[(\d+),(\d+)\]", "divmod", 3), (r"(\d+) shifted left by (\d+) is 0, for \[(\d+),(\d+)\]", "shl", 3), (r"(\d+) shifted left by (\d+) is [1-9]\d*, for \[(\d+),(\d+)\]", "shl", 3), (r"(\d+) shifted right by (\d+) is 5 again, for \[(\d+),(\d+)\]", "shr", 3),
         (r"(\d+) `xor` (\d+) is \d+, for \[(\d+),(\d+)\]", "xor", 3)]


def twins(text):
    """(what is changed, the changed page)"""
    head = text.index("**Table E4-b, prices.**")
    lines, at = text.split("\n"), text[:head].count("\n")
    at += next(i for i, line in enumerate(lines[at:]) if line.startswith("|")) + 2
    while lines[at].startswith("|"):
        cells = lines[at].split(" | ")
        yield "no row " + cells[0], "\n".join(lines[:at] + lines[at + 1:])
        for k in range(2, len(cells)):
            if cells[k].rstrip(" |") not in ("–", "0", "bits of the result") and "wrong-kind" not in cells[0]:
                yield "1 more in cell %d of %s" % (k + 1, cells[0]), "\n".join(lines[:at] + [" | ".join(cells[:k] + ["1+" + cells[k]] + cells[k + 1:])] + lines[at + 1:])
        at += 1
    for old, new in (("| `or.natural` | set {m} |", "| `or.natural` | set {m, m+1} |"), ("| `mul.natural` | set {1, m} if", "| `mul.natural` | set {1, m+1} if"), ("interval max(5, a−b+4)..R", "interval 5..R"), ("else interval 1..max(1,a−1) |", "else interval 1..a |"),
                     ("operand 2, 0 to b−1, `divisor`", "operand 2, b−1 to 0, `divisor`"), ("`dividend`; operand 2", "`column`; operand 2"), ("operand 1, y to a−1, `copy`", "operand 1, 0 to a−1, `copy`"), ("| none: the size pass has kept the digits |", "| the same |"),
                     ("and l = 2^(b−1)", "and l = 2^b"), ("let B = b+1 and K", "let B = b+2 and K"), ("**w = a + b + R + T + γ**", "**w = a + b + R + γ**"), ("For a wrong kind, w = h(x) + h(y) + 1", "For a wrong kind, w = h(x) + h(y)"),
                     ("| **paired** | `divmod.zero`, `divmod.short`", "| **paired** | `divmod.zero`, `divmod.funded`"), ("2·2 costs [56,3]", "2·2 costs [57,3]"),
                     ("| two numbers, x = 0 |", "| two numbers, y = 0 |"), ("| two numbers, x > 0 |", "| two numbers |"), ("| y > 0, a < b |", "| y > 0, a ≤ b |"), ("| y > 0, a ≥ b |", "| y > 0, a > b |"), ("| `shl.zero` | no size pass | none |\n", "")):
        if text.count(old) != 1:
            raise SystemExit("a twin has lost its place: " + old)
        yield old + " -> " + new, text.replace(old, new)


def main():
    page, d = (E4 / "EDITION.md").read_text(encoding="utf-8"), json.loads((E4 / "descriptor.json").read_text(encoding="utf-8"))
    words = (E4 / "WORDS.md").read_text(encoding="utf-8")
    failed, n = differences(page, d, words)[:5], 0
    for what, twin in twins(page):
        n += 1
        if not differences(twin, d, top=9):
            failed.append("not seen: " + what)
    if not differences(page, d, words.replace("costs [79,6]", "costs [78,6]"), 1):
        failed.append("not seen: a price in WORDS.md")
    if not differences(page, dict(d, row_count=d["row_count"] + 1), top=1) or not differences(page, dict(d, prerequisites=dict(d["prerequisites"], shl=["shl.natural"])), top=1):
        failed.append("not seen: the count of rows, or the rows of an operation")
    print(json.dumps(dict(rows=len(Page(page).prices), twins=n + 3, failed=failed), ensure_ascii=False))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
