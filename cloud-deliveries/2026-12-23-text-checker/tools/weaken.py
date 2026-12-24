"""python3 weaken.py : do the planted faults notice a weaker checker? Each condition of textcheck.py is switched off, one at a time, and the 72 texts of faults.py,
the simple edits of its right text and 120 drawn texts in which two cells became one are checked again. A condition that no text
misses is printed: another one refuses the same texts, or a text is missing here."""
import ast, re, sys, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import bank, faults, free, lab, plain, textcheck

SOURCE = (HERE.parent / "textcheck.py").read_text()
raw = lab.raw(bank.start()); good = lab.text(raw)
rows = [(raw, t) for _, _, raw, t in faults.planted()]


def edits(raw, good):
    """Each line left out, doubled, exchanged with the next; each number one more."""
    lines = good.decode().split("\n")[:-1]
    for i, x in enumerate(lines):
        for new in (lines[:i] + lines[i + 1:], lines[:i] + [x] + lines[i:], lines[:i] + lines[i + 1:i + 2] + [x] + lines[i + 2:]):
            if new != lines: yield raw, "\n".join([*new, ""]).encode()
        for m in re.finditer(r"(?<![\w.\\])\d+(?!\w)", x): yield raw, "\n".join([*lines[:i], x[:m.start()] + str(int(m[0]) + 1) + x[m.end():], *lines[i + 1:], ""]).encode()


rows += edits(raw, good)
for seed in range(1, 121):                                        # two cells made one, everywhere alike
    d = plain.make(seed); r = lab.raw(d)
    rows.append((r, free.other(lab.text(r), seed, {textcheck.c(n): len(f["parameters"]) for n, f in d["program"]["definitions"].items()}, True)))
rows = [x for x in dict.fromkeys(rows) if textcheck.check(*x)[0] != "ACCEPT"]


def spots(tree): return [n for n in ast.walk(tree) if isinstance(n, ast.Call) and (isinstance(n.func, ast.Name) and n.func.id in ("need", "inside") or isinstance(n.func, ast.Attribute) and n.func.attr == "line")]


def accepted(k):
    """How many of the texts does the checker accept without condition k? None: the right text is refused then."""
    tree = ast.parse(SOURCE)
    if k is not None:
        n = spots(tree)[k]
        if isinstance(n.func, ast.Name): n.args[0] = ast.BoolOp(ast.Or(), [n.args[0], ast.Constant(True)])
        else: n.func.attr = "skip"
    text = next(x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == "Text")
    text.body.append(ast.parse("def skip(self, want): self.next()").body[0])
    m = types.ModuleType("weaker"); exec(compile(ast.fix_missing_locations(tree), "weaker", "exec"), m.__dict__)
    if m.check(raw, good)[0] != "ACCEPT": return None
    return any(m.check(r, t)[0] == "ACCEPT" for r, t in rows)


if __name__ == "__main__":
    base, all_spots = accepted(None), spots(ast.parse(SOURCE))
    with ProcessPoolExecutor(2) as pool: found = list(pool.map(accepted, range(len(all_spots))))
    silent = sorted((s.lineno, SOURCE.split("\n")[s.lineno - 1].strip()[:150]) for s, n in zip(all_spots, found) if n == base)
    print(f"{len(rows)} changed texts that the checker refuses; {len(all_spots)} conditions, {len(all_spots) - len(silent)} noticed when switched off, {len(silent)} not:")
    for line, x in silent: print(f"  {line}: {x}")
