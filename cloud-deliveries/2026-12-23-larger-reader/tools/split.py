#!/usr/bin/env python3
"""Made E4 once from the larger text: split.py OLD NEW OUT, three reference/lean/E3-like folders. A file that NEW has unchanged becomes one
`borrow`; of a changed one the unchanged declarations are borrowed in runs and the others stand in full. Not needed again."""
import difflib, re, sys
from pathlib import Path
OLD, NEW, OUT = map(Path, sys.argv[1:])
START = re.compile(r"^(?:@\[[^\]]*\] ?)*(?:partial |private |unsafe |noncomputable )*(def|theorem|inductive|structure|abbrev|mutual|example|instance|namespace|section|end|open|export|set_option|run_cmd|variable)\b ?([^\s:({\[]*)")
up = lambda t: t.replace("LoomE3", "LoomE4")

def chunks(text):
    """(name or None, text) for each top-level command with the comments before it; the header first, by itself."""
    lines, out, cur, depth, mutual, head = text.split("\n"), [], [], 0, False, True
    opened = False                      # the current chunk already has its command
    name = None
    def push():
        nonlocal cur, opened, name
        if any(l.strip() for l in cur): out.append((name, "\n".join(cur).strip("\n")))
        cur, opened, name = [], False, None
    for l in lines:
        if depth == 0 and not mutual:
            m = START.match(l)
            if m or l.startswith("/-") or l.startswith("-- "):
                if opened: push()
            if m:
                opened = True
                if m[1] in ("def", "theorem", "inductive", "structure", "abbrev"): name = m[2]
                if m[1] == "mutual": mutual = True
            elif l.startswith("/-!") or (l.startswith("/-") and not l.startswith("/--")):
                push(); opened = True
        elif mutual and depth == 0:
            m = START.match(l)
            if m and name is None and m[1] != "end": name = m[2]
            if l == "end": mutual = False
        cur.append(l)
        depth += l.count("/-") - l.count("-/")
        assert depth >= 0, l
    push()
    return out

def header(text):
    i = re.match(r"(?:import [^\n]*\n)*", text).end()
    return text[:i].split("\n")[:-1], text[i:]

comment = lambda t: re.sub(r"/-.*?-/|^--[^\n]*", "", t, flags=re.S | re.M).strip() == ""

def convert(rel, own="E3"):
    a, b = (OLD / rel).read_text(), (NEW / rel).read_text()
    imports, body = header(b)
    imports = ["import Borrow"] + [up(i) for i in imports]
    path = f'"{own}/{rel}"'
    if a == b: return "\n".join(imports) + f"\n\nborrow {path}\n"
    A, B = chunks(header(a)[1]), chunks(body)
    names = [n for n, _ in A if n]
    assert len(set(names)) == len(names), rel
    ops = difflib.SequenceMatcher(None, [t for _, t in A], [t for _, t in B], autojunk=False).get_opcodes()
    # runs of equal chunks; two with only something left out between them are one
    runs = []
    for tag, i, j, k, l in ops:
        if tag == "equal":
            if runs and runs[-1][0] == "equal" and runs[-1][-1] and runs[-1][2] < i: runs[-1][2] = j; runs[-1][4].extend(gone); continue
            runs.append(["equal", i, j, (k, l), [], True])
        elif tag == "delete":
            gone = [n for n, t in A[i:j] if n]
            if any(n is None and not comment(t) for n, t in A[i:j]): runs.append(["own", 0, 0, (k, k), [], False])
        else: runs.append(["own", 0, 0, (k, l), [], False])
    out = []
    for kind, i, j, (k, l), without, _ in runs:
        if kind == "own": out += [up(t) for _, t in B[k:l]]; continue
        run = A[i:j]
        lead = []
        if i:
            while run and run[0][0] is None: lead.append(run.pop(0)); i += 1
        out += [up(t) for _, t in lead]
        if not run: continue
        if sum(t.count("\n") + 1 for _, t in run) <= 4 and not without: out += [up(t) for _, t in run]; continue
        later = [n for n, _ in A[j:] if n]
        between = []                        # unnamed commands that stand before the stop but are not in the run
        for n, t in A[j:]:
            if n: break
            if not comment(t): between.append(t)
        if between: raise SystemExit(f"{rel}: {between}")
        out.append(f"borrow {path}" + (f" from {run[0][0]}" if i else "") + (f" until {later[0]}" if later else "") + (" without " + " ".join(without) if without else ""))
    return "\n".join(imports) + "\n" + "\n\n".join(out) + "\n"

if __name__ == "__main__":
    for f in sorted(p.relative_to(NEW) for p in NEW.glob("LoomE3/**/*.lean")):
        if str(f) in ("LoomE3/Edition3/Text.lean", "LoomE3/Checks.lean"): continue
        t = convert(str(f)) if (OLD / f).exists() else up((NEW / f).read_text())
        o = OUT / up(str(f)); o.parent.mkdir(parents=True, exist_ok=True); o.write_text(t)
    (OUT / "E4run.lean").write_text(convert("Main.lean"))
    (OUT / "LoomE4.lean").write_text(up((NEW / "LoomE3.lean").read_text()))
