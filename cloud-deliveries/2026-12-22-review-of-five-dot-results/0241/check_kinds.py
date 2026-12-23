"""Which kinds of wrong text does the image check take? Each row: a right toy, one change, and the answers of the image
check's own functions and of the proposed path check. The first part has right texts, then faults that the image check
must refuse (so this harness is seen to work), then the kinds that it takes. The expected answers stand in the rows and
were written from reading the check; a row that differs is reported and the exit code is 1.
python3 -B check_kinds.py      about ten seconds, no program is linked or run"""
import inspect, json, re, sys
import toy, path_check
from toy import compiled, functions, image_check, raw
import arms, calls

go = lambda site, helper="step": "if(!a1_%s(r,&f,%d)) goto stop;\n" % (helper, site)
free = lambda cell, bad="false": "if(!a1_release(r,&f,%d,false)) return %s;\n" % (cell, bad)
PASS = "{ cell pass[1]={frame[6]};\nframe[6]=(cell){0};\nA1_GUARD(stack_call,fill();)\nif(!definition_0(r,&f,6,pass)) goto stop; }\n"
JUMP = go(10, "jump") + "goto body;"


def in_text(text, function, change):
    """The assembly with one function's lines changed: change gets the list of lines and edits it."""
    lines = text.splitlines()
    start = lines.index(function + ":")
    end = next(k for k in range(start, len(lines)) if lines[k].strip().startswith(".size"))
    part = lines[start:end]
    change(part)
    return "\n".join(lines[:start] + part + lines[end:]) + "\n"


def after_call(part, helper, number, old, new, nth=0):
    """In the lines after the call of helper with this number in r8: the first line with old gets new."""
    at = [k for k, x in enumerate(part) if x.split() == ["call", helper]
          and any(re.search(r"\$%d, %%r8d?$" % number, y) for y in part[k - 5:k])][nth]
    k = next(k for k in range(at + 1, at + 12) if old in part[k])
    part[k] = part[k].replace(old, new)


def before_call(part, helper, number, old, new):
    at = next(k for k, x in enumerate(part) if x.split() == ["call", helper]
              and any(re.search(r"\$%d, %%r8d?$" % number, y) for y in part[k - 5:k]))
    k = next(k for k in range(at - 1, at - 8, -1) if old in part[k])
    part[k] = part[k].replace(old, new)


C = lambda *edits, name="M1-2", function="definition_0": lambda right: compiled(name, edits, function)
S = lambda change, function="definition_0": lambda right: in_text(right, function, change)
flip = lambda helper, number, a="jne", b="je": S(lambda p: after_call(p, helper, number, a, b))


def table(right):
    """Site 9 is a subtraction. The compiler puts another operation in its row of the table."""
    lines = right.splitlines()
    start = lines.index("nodes:")
    name = re.search(r"^(\.LC\d+):\n\s+\.string\s+\"d\.n9\"$", right, re.M)[1]
    k = next(k for k in range(start, len(lines)) if lines[k].split()[-1:] == [name])
    while not lines[k].strip().startswith(".long"):
        k += 1
    lines[k] = re.sub(r"\d+$", lambda m: str(int(m[0]) - 1), lines[k])
    return "\n".join(lines) + "\n"


def left_in_place(part):
    at = next(k for k, x in enumerate(part) if x.split() == ["call", "definition_0"])
    for k in range(at - 10, at):
        if re.search(r"%xmm0, -\d+\(%rbp\)", part[k]):
            part[k] = "\tnop"


def line(old, new):
    def change(part):
        k = next(k for k, x in enumerate(part) if x.split() == old.split())
        part[k] = new
    return change


def grows(part):
    k = next(k for k, x in enumerate(part) if x.split() == ["call", "a1_tail"])
    k = next(j for j in range(k, k + 6) if part[j].split()[0] == "jne")
    part.insert(k + 1, "\tsubq\t$16, %rsp")


def no_clear(part):
    k = next(k for k, x in enumerate(part) if "rep stos" in x)
    part[k] = "\tnop"


def whole_true(part):
    k = max(k for k, x in enumerate(part) if x.split() == ["movl", "$1,", "%eax"])
    part[k] = part[k].replace("$1", "$0")


def sweep(part):
    k = next(k for k, x in enumerate(part) if re.search(r"movq\s+\$12, -\d+\(%rbp\)", x))
    part[k] = part[k].replace("$12", "$11")


T, R = "passes", "refused"
# name, kind, start, change, image check, path check
ROWS = [
    # The harness and the image check can refuse.
    ("an ordinary call gets another site's number", "control", "M1-2", C((PASS, PASS.replace(",6,pass", ",9,pass"))), R, R),
    ("an ordinary call is left out", "control", "M1-2", C((PASS, "")), R, R),
    ("an ordinary call becomes nothing", "control", "M1-2", S(line("call definition_0", "\tnop")), R, R),
    ("the jump has not paid", "control", "M1-2", C((go(10, "tail"), "")), R, R),
    ("the jump repeats the entry", "control", "M1-2", C(("if(!a1_receive(r,&f,0,pass+0)) return false;\n", "again:\nif(!a1_receive(r,&f,0,pass+0)) return false;\n"),
                                                         (JUMP, go(10, "jump") + "if(f.number) goto again;\ngoto body;")), R, R),
    ("the jump goes on when the transfer refuses", "control", "M1-2", flip("a1_jump", 10), R, R),
    ("a step repeats itself", "control", "M1-2", C((go(9), "over:\n" + go(9) + "if(f.number&1) goto over;\n")), R, R),
    ("the frame is larger than planned", "control", "M1-2", S(lambda p: p.__setitem__(slice(None), [re.sub(r"subq\t\$(\d+), %rsp", lambda m: "subq\t$%d, %%rsp" % (int(m[1]) + 16), x) for x in p])), R, T),
    # Order, omission and numbers of the helpers.
    ("two arguments of a primitive in the wrong order", "A order", "M1-2", C((go(8) + go(9), go(9) + go(8))), T, R),
    ("a step is left out", "A order", "M1-2", C((go(9), "")), T, R),
    ("a step has another site's number", "A order", "M1-2", C((go(9), go(7))), T, R),
    ("a release is left out", "A order", "M1-2", C((free(8), "")), T, R),
    ("a release has another cell's number", "A order", "M1-2", C((free(8), free(9).replace(",9,", ",10,"))), T, R),
    ("the binder is filled with another let's number", "A order", "M1-2", C((go(11, "bind"), go(12, "bind"))), T, R),
    ("an ordinary call has not paid", "B payment", "M1-2", C((go(6) + PASS, PASS)), T, R),
    ("two calls of one function change places", "A order", "TWO", None, T, R),
    ("the entry of a function without a jump is left out", "A order", "no-jump-as-field",
     C(("if(!a1_receive(r,&f,0,pass+0)) return false;\n", ""), name="no-jump-as-field", function="definition_1"), T, R),
    # Conditions.
    ("the two arms change places", "C branch", "M1-2", C(("if(b==0) {", "if(b==1) {"), ("} else if(b==1) {", "} else if(b==0) {")), T, R),
    ("a step's answer is read the wrong way", "C branch", "M1-2", flip("a1_step", 9), T, R),
    ("a payment's answer is read the wrong way", "C branch", "M1-2", flip("a1_tail", 10), T, R),
    ("a call's answer is read the wrong way", "C branch", "M1-2", flip("definition_0", 6), T, R),
    ("a call's answer is not read", "C branch", "M1-2", C(("if(!definition_0(r,&f,6,pass)) goto stop; }", "definition_0(r,&f,6,pass); }")), T, R),
    ("the function gives false for true", "C branch", "M1-2", S(whole_true), T, R),
    ("root goes back to its head after a step, without a transfer", "D way back", "M1-2",
     C((go(1), go(1) + "if(f.number&1) goto body;\n"), function="root"), T, R),
    ("the same in an ordinary function", "D way back", "M1-2", C((go(1), go(1) + "if(f.number&1) goto body;\n")), R, R),
    ("an ordinary function begins again after a step", "D way back", "M1-2",
     C(("if(!a1_receive(r,&f,0,pass+0)) return false;\n", "again:\nif(!a1_receive(r,&f,0,pass+0)) return false;\n"), (go(1), go(1) + "if(f.number&1) goto again;\n")), T, R),
    # Other registers and constants.
    ("the helper gets another frame address", "E operands", "M1-2", S(lambda p: before_call(p, "a1_step", 9, "leaq\t-", "leaq\t-1")), T, R),
    ("a normal release says cleanup", "E operands", "M1-2", S(lambda p: before_call(p, "a1_release", 8, "$0, %r9d", "$1, %r9d")), T, R),
    ("the cleanup starts one cell too low", "E operands", "M1-2", S(sweep), T, R),
    ("the call passes another cell", "F data moves", "M1-2", C(("pass[1]={frame[6]}", "pass[1]={frame[5]}")), T, T),
    ("the passed cell is not cleared", "F data moves", "M1-2", S(left_in_place), T, T),
    ("the frame is not cleared at the entry", "F data moves", "M1-2", S(no_clear), T, T),
    ("each jump takes 16 more bytes of stack", "I stack", "M1-2", S(grows), T, R),
    ("a1_root does not call root", "J other code", "M1-2", S(line("call root", "\tnop"), "a1_root"), T, T),
    ("a row of the table has another operation", "G tables", "M1-2", table, T, T),
]


def two_calls():
    """A start with two calls of one function, and the text in which those two change places with their payments."""
    for name in toy.STARTS:
        for function, row in toy.a1_bundle.call_sites(raw(name)).items():
            callees = [c for _, c in row["calls"]]
            for callee in callees:
                pair = [s for s, c in row["calls"] if c == callee]
                if len(pair) < 2 or function == "root" and row["jumps"]:
                    continue
                text, (a, b) = compiled(name), pair[:2]
                def swap(part):
                    for k, x in enumerate(part):
                        if x.split() in (["call", callee], ["call", "a1_step"], ["call", "a1_open"]):
                            for j in range(k - 1, k - 6, -1):
                                if m := re.search(r"\$(%d|%d), %%r8d$" % (a, b), part[j]):
                                    part[j] = part[j].replace("$" + m[1], "$%d" % (a + b - int(m[1])))
                                    break
                return name, text, in_text(text, function, swap)
    raise SystemExit("no start with two calls of one function")


def main():
    wrong, texts = 0, {}
    def report(name, kind, start, got, want):
        nonlocal wrong
        bad = tuple(g.split(":")[0] for g in got) != want
        wrong += bad
        print("%s %-12s %-14s %-62s image check: %-42s path check: %s" % ("DIFFERS" if bad else "ok", kind, start, name, *got))
    for start in ("M1-2", "nest", "three-ways", "only-jumps", "last-owner", "loop-120", "no-jump-as-field", "subject-in-subject"):
        texts[start] = compiled(start)
        report("right text", "right", start, (image_check(start, texts[start], texts[start]), path_check.path_check(raw(start), functions(texts[start]))), (T, T))
    for name, kind, start, change, image, path in ROWS:
        if start == "TWO":
            start, right, text = two_calls()
        else:
            right = texts[start]
            text = change(right)
        assert text != right, name
        report(name, kind, start, (image_check(start, right, text), path_check.path_check(raw(start), functions(text))), (image, path))
    # The plan side shares the emitter's modules: the same wrong rule on both sides agrees with itself.
    kept, arms.tail_calls = (arms.tail_calls, calls.self_tail), lambda *_: frozenset()
    calls.self_tail = lambda *_: False
    try:
        text = compiled("M1-2")
        got = image_check("M1-2", text, text), path_check.path_check(raw("M1-2"), functions(text))
        assert "a1_jump" not in text
    finally:
        arms.tail_calls, calls.self_tail = kept
    report("the compiler forgets the rule of the self tail call", "H shared rule", "M1-2", got, (T, T))
    report("the same text against the right plan", "H shared rule", "M1-2",
           (image_check("M1-2", texts["M1-2"], text), path_check.path_check(raw("M1-2"), functions(text))), (R, R))
    # PROPOSED repair of D: take from the graph of ways back only the transfer's own way to the head, not every way to it.
    source = inspect.getsource(toy.CI.checked_sites)
    for old, new in ((" or head in after[i]:", " or (word, rest) == (\"call\", \"a1_jump\"):"),
                     ("        after[i].discard(head)\n", "        if (word, rest) == (\"call\", \"a1_jump\"):\n            after[i] = {body.answers(i)[1]}\n")):
        assert source.count(old) == 1
        source = source.replace(old, new)
    old = toy.CI.checked_sites
    exec(source, toy.CI.__dict__)
    try:
        for name, kind, start, change, image, path in ROWS:
            if kind == "D way back":
                report("repaired: " + name, kind, start, (image_check(start, texts[start], change(texts[start])), "not asked"), (R, "not asked"))
            elif kind == "control":
                report("repaired: " + name, kind, start, (image_check(start, texts[start], change(texts[start])), "not asked"), (R, "not asked"))
        programs, good = set(), 0
        for start in toy.STARTS:
            key = json.dumps(toy.STARTS[start]["program"], sort_keys=True)
            if key not in programs:
                programs.add(key)
                text = compiled(start)
                good += image_check(start, text, text) == path_check.path_check(raw(start), functions(text)) == T
        wrong += good != len(programs)
        print("right texts of all programs of a1_jumps.json that the repaired image check and the path check take: %d of %d" % (good, len(programs)))
    finally:
        toy.CI.checked_sites = old
    print("rows that differ from what was expected:", wrong)
    return int(wrong > 0)


if __name__ == "__main__":
    sys.exit(main())
