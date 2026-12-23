#!/usr/bin/env python3
"""Write a borrowing folder out whole, without Lean and without Borrow.lean: expand.py REFERENCE_LEAN E4 OUT

Own way: a text is cut where a command word stands at the start of a line outside comments and strings; a doc comment, an attribute and
plain comments directly before it go with it. `mutual … end` is one piece. Nothing here parses Lean, so a wrong cut shows in the comparison."""
import re, sys
from pathlib import Path

WORD = re.compile(r"(?:@\[[^\]]*\]\s*)*(?:(?:private|protected|partial|unsafe|noncomputable|local|scoped)\s+)*"
                  r"(def|theorem|inductive|structure|abbrev|instance|example|mutual|namespace|section|end|open|export|variable|set_option|"
                  r"run_cmd|attribute|deriving(?= instance)|syntax|macro|elab|notation|opaque|axiom|universe|borrow|#\w+)(?![\w'])[ \t]*([^\s:({\[]*)")


def blank(text, strings=True):
    """The text with comments and strings turned into spaces, line ends kept; and where comments are."""
    out, i, n = list(text), 0, len(text)
    def wipe(a, b):
        for k in range(a, b):
            if out[k] != "\n": out[k] = " "
    while i < n:
        if text.startswith("--", i):
            j = text.find("\n", i); j = n if j < 0 else j
            wipe(i, j); i = j
        elif text.startswith("/-", i):
            d, j = 1, i + 2
            while d:
                if text.startswith("/-", j): d, j = d + 1, j + 2
                elif text.startswith("-/", j): d, j = d - 1, j + 2
                else: j += 1
            wipe(i, j); i = j
        elif text[i] == '"' :
            j = i + 1
            while text[j] != '"': j += 2 if text[j] == "\\" else 1
            if strings: wipe(i + 1, j)
            i = j + 1
        elif text[i] == "'" and re.match(r"'(\\.|[^\\'])'", text[i:i + 4]) and not re.match(r"[\w'₀-₉]", text[i - 1]):
            i += re.match(r"'(\\.|[^\\'])'", text[i:i + 4]).end()
        else: i += 1
    return "".join(out)


def cut(text):
    """[(kind, name, text)] and the header with the imports."""
    clean = blank(text)
    marks, pos, inside = [], 0, False
    heads = {m.start() for m in re.finditer(r"^/-!", text, re.M) if clean[m.start()] == " "}       # a section heading is a command too
    starts = sorted(heads | {m.start() for m in re.finditer(r"^(?=\S)", clean, re.M)})
    for s in starts:
        if s in heads and not inside: marks.append([s, "heading", None]); continue
        m = WORD.match(clean, s)
        if not m or m.start() != s: continue
        if clean.startswith("import ", s): continue
        kind, name = m[1], m[2]
        if inside:
            if kind == "end" and not name: inside = False
            elif marks[-1][2] is None and name: marks[-1][2] = name
            continue
        if kind == "mutual": inside = True; name = None
        marks.append([s, kind, name])
    # the attribute may stand on a line of its own; comments before a command go with it: back to the last code line
    begins, stops = [], {text.index('-/', h) + 3 for h in heads}
    for s, kind, _ in marks:
        b = s
        while b > 0 and kind != "heading" and not any(b == h for h in stops):
            p = clean.rfind("\n", 0, b - 1) + 1
            line = clean[p:b]
            if line.strip() == "" or re.fullmatch(r"\s*@\[[^\]]*\]\s*", line): b = p
            else: break
        begins.append(b)
    head = text[:begins[0]] if begins else text
    ends = begins[1:] + [len(text)]
    decl = ("def", "theorem", "inductive", "structure", "abbrev", "instance", "opaque", "axiom", "mutual")
    return head, [(k, n if k in decl else None, text[b:e]) for (s, k, n), b, e in zip(marks, begins, ends)]


ORDER = re.compile(r'borrow\s+(definitions\s+)?"([^"]*)"\s*(?:from\s+(\S+)\s*)?(?:until\s+(\S+)\s*)?((?:reading\s+"[^"]*"\s+as\s+"[^"]*"\s*)*)(?:without\s+([\w.\s]+))?')


def bring(root, lib, piece):
    m = ORDER.search(piece)
    defs, path, first, stop, words, without = m.groups()
    text = (root / path).read_text(encoding="utf-8").replace("Loom" + path.split("/")[0], lib)
    for a, b in re.findall(r'"([^"]*)"\s+as\s+"([^"]*)"', words or ""):
        assert a in text; text = text.replace(a, b)
    pieces = [q for p in cut(text)[1] for q in (bring(root, lib, p[2]) if p[0] == "borrow" else [p])]
    names = [n for _, n, _ in pieces]
    i = names.index(first) if first else 0
    j = names.index(stop) if stop else len(names)
    out = pieces[i:j]
    for w in (without or "").split(): assert names.count(w) == 1, w; out = [p for p in out if p[1] != w]
    if defs: out = [p for p in out if p[1] and p[0] != "theorem"]
    return out


def whole(root, lib, file):
    text = file.read_text(encoding="utf-8")
    head, pieces = cut(text)
    out = [re.sub(r"^import Borrow\n", "", head, flags=re.M)]
    for k, n, t in pieces:
        out += [q[2] for q in bring(root, lib, t)] if k == "borrow" else [t]
    return "\n".join(s.strip("\n") for s in out) + "\n"


if __name__ == "__main__":
    root, own, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    for f in sorted((root / own).glob("*.lean")) + sorted((root / own / f"Loom{own}").rglob("*.lean")):
        to = out / f.relative_to(root / own); to.parent.mkdir(parents=True, exist_ok=True)
        to.write_text(whole(root, "Loom" + own, f) if f.name not in ("Borrow.lean", "Whole.lean") else f.read_text(encoding="utf-8"), encoding="utf-8")
