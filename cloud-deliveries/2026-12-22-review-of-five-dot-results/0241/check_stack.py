"""The stack bound, the numbers of HAND-CONTROLS.md, and two facts of the reader that the image check rests on.
python3 -B check_stack.py      some seconds"""
import itertools, random, sys
import toy
import a1_bundle as A
import production_assembly as PA
import check_image as CI

bad = 0
def say(good, text):
    global bad
    bad += not good
    print("ok" if good else "WRONG", text)


def largest(frames, called, depth):
    """By trying every chain of calls from root with at most `depth` frames."""
    best, left = 0, [("root", frames["root"], 1)]
    while left:
        f, total, k = left.pop()
        best = max(best, total)
        if k < depth:
            left += [(g, total + frames[g], k + 1) for g in called[f]]
    return best


def compare(walk):
    """All call graphs on root, a, b (root is called only from a1_root), depths 1 to 6, and three choices of frames."""
    names, count, differ = ("root", "a", "b"), 0, 0
    choices = [c for n in range(3) for c in itertools.combinations(("a", "b"), n)]
    random.seed(241)
    kept = A.DEPTH
    for calls in itertools.product(choices, repeat=3):
        called = dict(zip(names, map(list, calls)))
        for frames in ((160, 176, 512), (8, 24, 16), tuple(8 * random.randint(1, 40) for _ in names)):
            sizes = dict(zip(names, frames))
            for depth in range(1, 7):
                A.DEPTH = depth
                count += 1
                differ += walk(sizes, called)[0] != largest(sizes, called, depth)
    A.DEPTH = kept
    return count, differ

count, differ = compare(A.stack_walk)
say(differ == 0, "stack_walk is the largest chain: %d cases, %d differ" % (count, differ))
def short(frames, called):  # planted: one layer too few
    A.DEPTH -= 1
    try:
        return A.stack_walk(frames, called)
    finally:
        A.DEPTH += 1
_, differ = compare(short)
say(differ > 0, "planted, one frame too few: %d differ" % differ)

s = dict(root=160, f=176, g=512)
chain, fork, own = dict(root=["f"], f=["g"], g=[]), dict(root=["f", "g"], f=[], g=[]), dict(root=["f"], f=["f"], g=[])
B, margin, fill = A.stack_bound(s, chain), A.STACK_MARGIN, 544
say((B, A.stack_bound(s, fork)) == (848, 672), "chain 848, two alternatives 672")
say((margin, B + fill + margin, B + margin) == (1048576, 1049968, 1049424), "margin, development sum, production sum")
say(A.stack_bound(s, dict(own, f=[])) == 336 and A.stack_bound(s, own) == 160 + 63 * 176, "f by jump: 336 once; f by an ordinary call: 63 times, 11248")
r = toy.raw("M1-2")
say(toy.a1_bundle.generated(r)["definition_0"] == ["definition_0"], "M1-2: one ordinary self call is an edge, the jump at site 10 is none")
say(toy.a1_bundle.generated(toy.raw("only-jumps"))["definition_1"] == [], "only-jumps: no edge at all")

# The rule for r8 in check_image.number is right only for the operations that the reader admits.
wrong = []
ops = sorted({b + x for b in PA._BASE_OPS for x in "bwlq"} | set(PA._ALIASES) | set(PA._PLAIN) | set(PA._CONDITIONAL) | set(PA._SSE_MOVES))
for op in ops:
    for r8 in ("%r8", "%r8d", "%r8b"):
        for args in ("$7, " + r8, "%rax, " + r8, r8):
            if op.startswith("xor") and args == r8:
                continue  # xor has two operands
            held = CI.number(op, args, 5)
            writes = not op.startswith(("cmp", "test", "push", "mul", "j", "call"))
            if op.startswith("push") or op.startswith("j") or op == "call":
                continue  # no write of r8; the walk treats jumps and calls apart
            right = {None, 7} if op in ("movl", "movq") and args.startswith("$7") else {None}
            if writes and held not in right:
                wrong.append((op, args, held))
say(not wrong, "no admitted operation that writes r8 leaves an old number: %d operations %s" % (len(ops), wrong[:3]))
say(CI.number("xchgq", "%r8, %rax", 5) == 5 and "xchg" not in PA._BASE_OPS and not {"xchgq", "xchg"} & set(ops), "xchg would, and the reader refuses xchg")

# The reader does compare conditions, numbers and registers of the assembly with the image.
row = lambda op, args: dict(op=op, args=args)
symbols = {"L": 0x140001000}
pairs = [("je", "L", row("je", "0000000140001000"), True), ("je", "L", row("jne", "0000000140001000"), False),
         ("movl", "$9, %r8d", row("mov", "r8d,9"), True), ("movl", "$9, %r8d", row("mov", "r8d,7"), False),
         ("movl", "$9, %r8d", row("mov", "r9d,9"), False), ("leaq", "-400(%rbp), %rdx", row("lea", "rdx,[rbp-190h]"), True),
         ("leaq", "-400(%rbp), %rdx", row("lea", "rdx,[rbp-1A0h]"), False), ("call", "L", row("call", "0000000140001010"), False)]
for op, arg, ins, want in pairs:
    left, right = PA.instruction(op, arg, ins, symbols)
    say((left == right) == want, "reader: %s %s against %s %s: %s" % (op, arg, ins["op"], ins["args"], "equal" if want else "different"))
print("wrong:", bad)
sys.exit(bad > 0)
