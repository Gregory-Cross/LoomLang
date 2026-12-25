"""One kept test file, one case after the other, until the first that is judged otherwise than it should be. quick.py CHECKS texts|false"""
import sys, importlib.util
from pathlib import Path
c, which = Path(sys.argv[1]), sys.argv[2]; sys.path.insert(0, str(c)); hint = sys.argv[3]; sys.argv = [which]
s = importlib.util.spec_from_file_location("m", c / f"{which}.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
cases = [(m.one, x) for x in m.CASES] + [(m.moves, x) for x in m.MOVES] + ([(m.tool, x) for x in m.TOOL] if hasattr(m, "TOOL") else [])
cases.sort(key=lambda x: hint not in x[1][0])
for f, x in cases:
    try: t, good, said = f(x)
    except Exception as e: t, good, said = x[0], False, repr(e)
    if not good: print("noticed by: " + t + "  [" + " ".join(said.split())[-110:] + "]"); break
else: print("NOT NOTICED")
