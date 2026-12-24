"""asm.py 0646-FOLDER STAGE-WITH-Short.lean E3-SHELF: puts the fifteen files of 0646 that lead to the theorem, and my short form, into Shelf/Code/Price, without printed checks and card numbers."""
import re, sys, glob, pathlib
B, S, T = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]) / "Shelf/Code/Price"; T.mkdir(exist_ok=True)
FILES = {"Common646": "Bounds", "Tariff646": "Tariff", "Bit646": "Bit", "Vec646": "Vec", "Pow646": "Pow", "Weight646": "Weight", "Word646": "Word", "WordScan646": "WordScan", "WordProof646": "WordProof",
         "PlainWord646": "PlainWord", "PlainPair646": "PlainPair", "PairLoop646": "PairLoop", "Blocks646": "Blocks", "Plain646": "Plain", "Main646": "Main", "Allowance13_646": "Sharp", "Short": "Allowance"}
WORDS = {"Right13": "Formed", "short13": "allowance", "grant13": "sharp", "every_covering_grant13": "sharp_enough", "sufficient13": "returns_within", "enough13": "enough", "grant_le_short": "sharp_le", "Code646": "CodeAllowance", "Common646": "Bounds", "widthN": "width"}
HEAD = {"Bounds": "/-\nFrom the text of a body to a bound for its price. `eval` reads a body with given values, a bound for each operation and, for each call, an answer and a bound\nthat are claimed; it gives the value, the sum, and the list of what is still to prove. `eval_sound`: if all of that is proved, the body returns this value and\ncosts at most the sum. Loops are not done by it: each needs its own induction.\n-/\n",
        "Main": "/- The whole body of program 13, with all its endings. -/\n", "Sharp": "/- The allowance as it comes out of the parts of the program. `Allowance.lean` has the short form. -/\n"}
for old, new in FILES.items():
    p = (S if old == "Short" else B) / f"{old}.lean"; s = p.read_text(encoding="utf-8")
    s = re.sub(r"^#(print|eval).*\n", "", s, flags=re.M); s = re.sub(r"^set_option linter\..*\n", "", s, flags=re.M)
    s = re.sub(r"^import (\S+)", lambda m: "import " + (f"Shelf.Code.Price.{FILES[m[1]]}" if m[1] in FILES else m[1]), s, flags=re.M)
    s = re.sub(r"\b\w+\b", lambda m: WORDS.get(m[0], m[0]), s); s = re.sub(r"[ \t]+$", "", s, flags=re.M)
    last = [*re.finditer(r"^import .*\n", s, re.M)][-1].end(); s = s[:last] + HEAD.get(new, "") + "set_option linter.all false\n" + s[last:]
    assert "646" not in s, (new, re.findall(r".*646.*", s)[:3]); (T / f"{new}.lean").write_text(s.rstrip() + "\n", encoding="utf-8")
print(sum(len(f.read_text().splitlines()) for f in T.glob("*.lean")), "lines in", len(list(T.glob("*.lean"))))
