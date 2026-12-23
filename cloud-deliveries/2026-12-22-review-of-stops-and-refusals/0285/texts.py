"""Which refusal texts of program.ml and json_in.ml does a document reach? python3 -B texts.py REPO REF FOLDER_OF_0285 OWN.jsonl
The texts are the string literals that follow fail, fail_at or bad (up to 700 characters on), and each is matched with the evaluator's messages."""
import json, re, sys
from common import *
repo, ref, folder, own = sys.argv[1:5]
said = {"0285": [], "own": []}
for r in rows(folder):
    for o in BOTH: said["0285"].append(evaluator(ref, bytes.fromhex(r["bad_hex"]), o)[2])
for l in open(own, encoding="utf-8"): r = json.loads(l); said["own"].append(evaluator(ref, r["document"].encode(), r["observer"])[2])
sys.argv = ["own.py", ref]
import own as mine
for r in mine.ROWS:
    if r["name"].startswith("limit/"): said["own"].append(evaluator(ref, r["document"].encode(), r["observer"])[2])
found = {}
for f in ("json_in.ml", "program.ml"):
    t = open(repo + "/reference/ocaml/src/" + f, encoding="utf-8").read()
    blank = lambda m: re.sub(r"[^\n]", " ", m.group(0))
    t = re.sub(r"\(\* probe only \*\).*?\(\* end probe only \*\)", blank, t, flags=re.S)
    t = re.sub(r"\(\*(?:(?!\(\*|\*\)).)*\*\)", blank, t, flags=re.S)
    for m in re.finditer(r"\b(fail_at|fail|bad|arity)\b", t):
        rest = t[m.end():m.end() + 1500]
        cut = re.search(r"\b(fail_at|fail)\b", rest); rest = rest[:cut.start()] if cut else rest
        for s in re.finditer(r'"((?:[^"\\\n]|\\.)*)"', rest):
            x = s.group(1)
            if " " in x and not x.startswith("/") and " and " != x:
                found.setdefault((f, x), t.count("\n", 0, m.start()) + 1); break
hit = lambda x, texts: any(re.search(re.sub(r"%[sSdc]", ".*", re.escape(x.replace('\\"', '"')).replace("%", "%")), s, re.S) for s in texts)
none = []
for who in ("0285", "own"):
    n = [k for k in found if hit(k[1], said[who]) and k not in none]
    print(who, "reaches", len(n), "texts", "" if who == "0285" else "more: ")
    if who == "own": print("\n".join("   %s:%d %s" % (f, found[f, x], x[:110]) for f, x in n))
    none += n
print("reached by nothing:", len(found) - len(none))
for f, x in found:
    if (f, x) not in none: print("   %s:%d %s" % (f, found[f, x], x[:130]))
