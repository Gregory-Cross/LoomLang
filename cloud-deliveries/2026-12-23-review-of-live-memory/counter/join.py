"""Joins the two patches of program.ml for a trial only: a4-live gets the operations of a4-pair as well. Author: the reviewer.
usage: join.py AB BASE LIVE OUT"""
import subprocess, sys, re
ab, base, live, out = sys.argv[1:]
t = subprocess.run(["diff3", "-m", "-A", ab, base, live], capture_output=True, text=True).stdout
n = {"same": 0, "by hand": 0}
def pick(m):
    s = m.group(0)
    if "||||||| " not in s:                       # both sides made the same change
        n["same"] += 1; return s.split("=======\n")[1].split(">>>>>>> ")[0]
    n["by hand"] += 1
    mine, rest = s.split("||||||| ", 1); mine = mine.split("\n", 1)[1]; theirs = rest.split("=======\n")[1].split(">>>>>>> ")[0]
    if "let e4" in mine: return mine.replace('let e4 = function "a4-pair"', 'let live = function "a4-live" -> true | _ -> false\nlet e4 = function "a4-pair" | "a4-live"')
    if '"divmod"]' in mine: return mine.replace('| "a4-pair"', '| "a4-pair" | "a4-live"')
    if "Index.intern" in mine: return mine.replace("let hit,result = Index", "let hit,result = if limited then false,fresh () else Index")
    if '"interned"' in mine: return mine.replace('(_loom_ord5_231324_0);"interned",Json.Bool hit;\n              (', '(_loom_ord5_231324_0)] @ interned hit @\n              [(')
    if "wrong_kind_add_price" in mine: return mine.replace('| "a4-pair"', '| "a4-pair" | "a4-live"', 1)
    raise SystemExit("no rule for " + s)
t = re.sub(r"<<<<<<< .*?\n>>>>>>> [^\n]*\n", pick, t, flags=re.S)
open(out, "w").write(t); print("conflicting places:", n)
