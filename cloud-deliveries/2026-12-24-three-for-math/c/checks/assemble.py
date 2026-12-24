#!/usr/bin/env python3
"""assemble.py 0650-FOLDER E3-SHELF: puts the files of 0650 that lead to its theorems into the shelf's proofs, with other names, without printed checks and card numbers.
No step of a proof is changed. The two files Allowance.lean are written by hand and not touched."""
import re, sys, pathlib
B, T = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]) / "Shelf"
N9 = "WalkTariff Scalar Vertex Signed Arrays WalkLoop BoundedWalk Graph Dispatch NoPath EdgePred EdgeForward EdgeFinite NoPathAllowance Endpoint NegHelpers Negative NegativeAllowance FinitePrefix FiniteTail FiniteDirect".split()
FILES = {"Common646": ("Price/Bounds", ""), "Loop650": ("Price/Rounds", ""),
         **{n + "646": ("Code/Price/" + n, "13") for n in "Tariff Bit Vec Pow Weight Word WordScan WordProof PlainWord PlainPair PairLoop Blocks Plain Main".split()}, "Allowance13_646": ("Code/Price/Sharp", "13"),
         **{n + "650": ("Walk/Price/" + {"WalkTariff": "Tariff", "NoPathAllowance": "SharpNoPath", "NegativeAllowance": "SharpNegative", "FiniteDirect": "Finite"}.get(n, n), "09") for n in N9},
         "Allowance09_650": ("Walk/Price/SharpFinite", "09"), "Whole09_650": ("Walk/Price/Sharp", "09")}
WORDS = {"Common646": "Bounds", "Common650": "Rounds", "Code646": "CodeAllowance", "Walk650": "WalkAllowance", "Right13": "Formed", "grant13": "sharp", "every_covering_grant13": "sharp_enough",
         "sufficient13": "returns_within", "widthN": "width", "term13": "roundEnd", "size09": "width", "maxLen09": "longest", "atP_mem650": "atP_mem'"}
for a in ("Finite", "NoPath", "Negative"): WORDS |= {f"grant{a}09": f"sharp{a}", f"sufficient{a}09": f"returns{a}", f"every_covering_{a.lower()}09": f"enough{a}"}
HEAD = {"Price/Bounds": "/-\nFrom the text of a body to a bound for its price. `eval` reads a body with given values, a bound for each operation and, for each call, an answer and a bound\nthat are claimed; it gives the value, the sum, and the list of what is still to prove. `eval_sound`: if all of that is proved, the body returns this value and\ncosts at most the sum. Loops are not done by it: each needs its own induction.\n-/\n",
        "Price/Rounds": "/- A loop costs one amount for each round and one for the end. -/\n",
        "Code/Price/Main": "/- The whole body of program 13, with all its endings. -/\n", "Code/Price/Sharp": "/- The allowance as it comes out of the parts of the program. `Allowance.lean` has the short form. -/\n",
        "Walk/Price/Sharp": "/- The allowances for the three kinds of certificate as they come out of the parts of the program. `Allowance.lean` has one short form for all. -/\n"}
mod = lambda f: "Shelf." + FILES[f][0].replace("/", ".")
which = set(sys.argv[3:]) or {"", "13", "09"}; count = {}
for old, (new, part) in FILES.items():
    if part not in which: continue
    p = B / ("program13" if "646" in old or old == "Loop650" else "program09") / "proofs" / f"{old}.lean"; s = p.read_text(encoding="utf-8")
    s = re.sub(r"^#(print|eval).*\n", "", s, flags=re.M); s = re.sub(r"^set_option linter\..*\n", "", s, flags=re.M)
    s = re.sub(r"^import (\S+)", lambda m: "import " + (mod(m[1]) if m[1] in FILES else m[1]), s, flags=re.M)
    s = re.sub(r"\b\w+\b", lambda m: WORDS.get(m[0], m[0]), s); s = re.sub(r"[ \t]+$", "", s, flags=re.M)
    s = s.replace("The exact domain checked by the proposed size-only command entry. It constrains", "The right form. It constrains")
    last = [*re.finditer(r"^import .*\n", s, re.M)][-1].end(); s = s[:last] + HEAD.get(new, "") + "set_option linter.all false\n" + s[last:]
    assert not re.search(r"6(46|50)|[A-Za-z]{2}(09|13)\b", s), (new, re.findall(r".*(?:646|650|[A-Za-z]{2}(?:09|13)\b).*", s)[:4])
    f = T / f"{new}.lean"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(s.rstrip() + "\n", encoding="utf-8")
    c = count.setdefault(part, [0, 0]); c[0] += 1; c[1] += len(s.rstrip().splitlines())
print({k or "both": f"{a} files, {b} lines" for k, (a, b) in count.items()})
