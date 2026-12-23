#!/usr/bin/env python3
"""List every sentence that differs between the reviewed and the joined pages, and what the chosen page has. usage: sentences.py REVIEWED JOINED CHOSEN"""
import difflib, pathlib, re, sys
A, B, C = map(pathlib.Path, sys.argv[1:4]); tot = {}
def sents(p):
    out = []
    for l in p.read_text().splitlines():
        if l.startswith("|"): out += [x.strip() for x in re.split(r"(?<=[.:;]) +(?=[A-Z`*(])| \| ", l.strip("| ")) if x.strip()]
        else: out += [x.strip() for x in re.split(r"(?<=[.!?:]) +(?=[A-Z`*(\[“\"])", l) if x.strip()]
    return out
for f in ["README.md"] + [f"docs/start/{n}.md" for n in ("RUN", "WRITE", "RECORD", "MESSAGES", "SHEET")]:
    a, b, c = sents(A / f), sents(B / f), set(sents(C / f)); n = 0
    print("##", f)
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal": continue
        n += 1; x, y = a[i:j], b[k:l]
        got = "reviewed" if x and all(s in c for s in x) else "joined" if y and all(s in c for s in y) else "own or mixed" if x or y else ""
        if not x and not any(s in c for s in y): got = "left out"
        tot[got] = tot.get(got, 0) + 1; print(f"{f}#{n} [{got}]\n  - {' '.join(x)}\n  + {' '.join(y)}")
print(tot, sum(tot.values()))
