"""Two looks inside a --quick run. Run: python3 -B look_inside.py FOLDER

1. gcov: which lines and branches of a4_nat.c did no input reach?
2. clang: at which lines does an unsigned number wrap, or lose digits in a conversion without a cast? Each such line must be meant.
"""
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys

import build
import compare_with_python as compare

folder = Path(sys.argv[1])
program = build.build(folder / "coverage", "gcc", ["-O0", "--coverage", "-DA4_WATCH"])
compare.run(program, True, lambda text: None)
subprocess.run(["gcov", "-b", "a4_nat.gcda"], cwd=program.parent, stdout=subprocess.PIPE, check=True)
source = None
for line in (program.parent / "a4_nat.c.gcov").read_text().splitlines():
    if re.match(r" +[0-9#=-]+\*?: +[0-9]+:", line):
        source = line
        if line.lstrip().startswith("#####"):
            print("no input reaches", line.strip())
    elif re.match(r"branch +\d+ (taken 0%|never)", line):
        print("one way is never taken at", source.partition(":")[2].strip()[:120])
        source += " "

program = build.build(folder / "wrap", "clang", ["-O1", "-g", "-DA4_WATCH", "-fsanitize=unsigned-integer-overflow,unsigned-shift-base,implicit-conversion"])
seen, ask = Counter(), compare.ask
def listen(*args, **more):
    got, code, err = ask(*args, **more)
    seen.update(int(n) for n in re.findall(r"a4_nat\.c:(\d+):\d+: runtime error", err))
    return got, code, ""
compare.ask = listen
compare.run(program, True, lambda text: None)
text = (program.parent / "a4_nat.c").read_text().splitlines()
for n in sorted(seen):
    print("wraps at", n, text[n - 1].strip()[:120])
