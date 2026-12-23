"""Two questions that nobody asked. python3 -B not_asked.py EVALUATOR"""
import sys
from against import record
from alive import Run
from write import program

print("1. The build forms no number of more than 8,000,000 digits. 1 shifted left by 8,000,000 has one digit more:")
defs = {"main": (("x",), ("shl", 1, "x"))}
for L in (10**7, 8_000_000):
    code, rows, said = record(sys.argv[1], program(defs, 8_000_000, L, W=10**12, C=10**12))
    end = rows[-1]["projection"]["stop"] if rows and rows[-1]["kind"] == "public-projection" else "no last line: " + said.strip()[:110]
    print(f"   L = {L}: exit {code}, {end}")

print("2. Is the need of a call the same wherever it is called? go counts down and forms a tuple in each turn; its argument is a pair that it drops at its first jump.")
go = (("n", "a"), ("of", ("compare", "n", 0), "order", {1: ("e", "n")}, ("call", "go", ("sub", "n", 1), ("t", "n", "n", "n", "n", "n"))))
pair = ("t", "x", "x", "x", "x", "x", "x", "x", "x", "x")
def peak(e): return Run(program({"main": (("x",), e), "go": go}, 3)).run().largest
alone = peak(("call", "go", "x", pair))
kept = peak(("let", "k", pair, ("call", "go", "x", "k")))
print(f"   handed over: {alone}. The caller keeps a name for it: {kept}")
print(f"   the same call beside an unrelated tuple of 9: {peak(('t', pair, ('call', 'go', 'x', pair)))}")
