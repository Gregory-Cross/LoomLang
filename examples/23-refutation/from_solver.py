#!/usr/bin/env python3
"""Turn a formula in DIMACS form and a proof from a SAT solver into an input of program 23.

    python3 examples/23-refutation/from_solver.py FORMULA.cnf PROOF > my-input.json

PROOF is an LRAT file (each step names the clauses behind it) or a DRUP or DRAT file in text form (it doesn't: they are looked for here, which can take long).
Lines that delete a clause are left out: with more clauses at hand a step stays right. A step of the kind RAT is refused. It may take solutions away, as long
as one is left, and doesn't follow from the clauses before it; program 23 couldn't take it. Nothing here has to be trusted but that the clauses are copied:
the program checks the steps, and the clauses stand in the input as they stood in the file."""
import json, sys


def stop(words):
    sys.exit("Nothing written: " + words)


def numbers(line, where):
    try: return [int(x) for x in line.split()]
    except ValueError: stop(f"{where}: this isn't a list of whole numbers: {line[:60]}")


def formula(text):
    head, xs = None, []
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("%"): break                 # some collections end a file so
        if not line.strip() or line.startswith("c"): continue
        if line.startswith("p"):
            head = line.split()
            if len(head) != 4 or head[1] != "cnf" or not (head[2] + head[3]).isdecimal(): stop("the first line isn't: p cnf VARIABLES CLAUSES")
        elif not head: stop("no line p cnf before the first clause")
        else: xs += numbers(line, f"formula, line {n}")
    if not head: stop("no line p cnf")
    if xs and xs[-1]: stop("the last clause of the formula doesn't end with 0")
    clauses, c = [], []
    for x in xs:
        if x: c.append(x)
        else: clauses.append(c); c = []
    if len(clauses) != int(head[3]): stop(f"the formula says {head[3]} clauses and has {len(clauses)}")
    if any(abs(x) > int(head[2]) for c in clauses for x in c): stop(f"a variable above {head[2]}")
    return clauses


def lrat(clauses, lines):
    place, steps = {i + 1: i for i in range(len(clauses))}, []
    for n, line in lines:
        words = line.split()
        if len(words) > 1 and words[1] == "d": continue
        xs = numbers(line, f"proof, line {n}")
        if len(xs) < 3 or xs[-1] or 0 not in xs[1:-1]: stop(f"proof, line {n}: not NUMBER CLAUSE 0 NUMBERS 0")
        cut = xs.index(0, 1); c, hints = xs[1:cut], xs[cut + 1:-1]
        if any(h < 0 for h in hints): stop(f"proof, line {n}: a step of the kind RAT")
        if any(h not in place for h in hints): stop(f"proof, line {n}: it names a clause that isn't there yet")
        if xs[0] in place: stop(f"proof, line {n}: number {xs[0]} is taken")
        place[xs[0]] = len(clauses) + len(steps); steps.append([c, [place[h] for h in hints]])
        if not c: return steps
    stop("the proof has no empty clause")


def behind(clauses, c):
    """The numbers of clauses that give a contradiction if every literal of c is false, in order; None if there are none."""
    true, why, order, go = {-x for x in c}, {}, [], True
    while go:
        go = False
        for i, d in enumerate(clauses):
            if any(x in true for x in d): continue
            free = {x for x in d if -x not in true}
            if len(free) > 1: continue
            if free:
                x, = free; true.add(x); why[x] = i; order.append(x); go = True; continue
            need, used = {-x for x in d}, [i]
            for x in reversed(order):
                if x in need: used.append(why[x]); need |= {-y for y in clauses[why[x]] if y != x}
            return used[::-1]
    return None


def drup(clauses, lines):
    clauses, steps, first = list(clauses), [], len(clauses)
    for n, line in lines:
        if line.split()[0] == "d": continue
        xs = numbers(line, f"proof, line {n}")
        if xs[-1] or 0 in xs[:-1]: stop(f"proof, line {n}: not CLAUSE 0")
        c = xs[:-1]
        if any(-x in c for x in c): continue        # x or not x: says nothing, and no step needs it
        hints = behind(clauses, c)
        if hints is None: stop(f"proof, line {n}: this clause doesn't follow by unit propagation. It may be a step of the kind RAT, or wrong")
        steps.append([c, hints]); clauses.append(c)
        if not c: break
    else: stop("the proof has no empty clause")
    keep, need = [], {len(clauses) - 1}                 # only the steps that the last one needs
    for i in range(len(clauses) - 1, first - 1, -1):
        if i in need: keep.append(i); need |= set(steps[i - first][1])
    new = {**{i: i for i in range(first)}, **{i: first + k for k, i in enumerate(reversed(keep))}}
    return [[steps[i - first][0], [new[h] for h in steps[i - first][1]]] for i in reversed(keep)]


def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    try: text = [open(f, encoding="utf-8").read() for f in sys.argv[1:]]
    except (OSError, UnicodeDecodeError) as e: stop(f"{e}. A proof in binary form isn't read: let the solver write text")
    clauses = formula(text[0]); lines = [(n, l) for n, l in enumerate(text[1].splitlines(), 1) if l.strip() and not l.startswith("c")]
    if not lines: stop("the proof is empty")
    named = any(l.split()[1:2] == ["d"] or l.split().count("0") == 2 for _, l in lines)
    steps = (lrat if named else drup)(clauses, lines)
    row = lambda xs: "[\n" + ",\n".join("  " + json.dumps(x) for x in xs) + "]"
    print('{"data": {"question": {"clauses": ' + row(clauses) + '},\n "evidence": {"steps": ' + row(steps) + '}},\n "grant": {"W": 10000000, "C": 10000000}}')


if __name__ == "__main__": main()
