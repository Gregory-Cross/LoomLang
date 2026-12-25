#!/usr/bin/env python3
"""names.py CLONE FOLDER EVALUATOR : a text whose program the language refuses by a NAME alone. FOLDER is new.
The kept text `count` has the head [peano.1(p), w] in rule 1 of f. Here w is named p too, in the document and in the text, with the document's own digest; the local that read w reads the first p.
Says what `textcheck4` and its parts, the evaluator and the real image do."""
import copy, json, re, subprocess, sys
from pathlib import Path
sys.argv[4:] = []
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gen as g
raw = (g.F / "texts/count.json").read_bytes(); doc = json.loads(raw); im = g.Images(g.D, raw); t = im.text
other = json.loads(raw.replace(b'["var","w"]', b'["var","p"]').replace(b"f.r1.w", b"f.r1.p"))
new = (json.dumps(other, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
d = lambda b: g.a1_emit.prepare(b, "ordinary")[2]["subject"]
u = t.replace("f.r1.w", "f.r1.p").replace(d(raw), d(new)).replace('"f.w1",NULL,LOCAL,0,0,8,1,"f",NULL,0,3,', '"f.w1",NULL,LOCAL,0,0,8,1,"f",NULL,0,2,')   # the local reads the first p
print("lines of the text that differ:", sum(a != b for a, b in zip(t.split("\n"), u.split("\n"))))
(g.D / "text").write_text(u, newline="\n"); (g.D / "doc").write_bytes(new); (g.D / "list").write_text(f"{g.D}/doc {g.D}/text\n"); (g.D / "none").write_text("\n")
tc = g.F / ".lake/build/bin/textcheck4"
offer = g.a1_emit.prepare(new, "ordinary")[1]; (g.D / "offer").write_bytes(offer); (g.D / "begins").write_text(f"{g.D}/offer {g.D}/text\n")
print("judge laid:", g.sh([g.judge(), "laid", g.D / "text", g.D / "none"], cap=False).stdout.decode().strip())
print("textcheck4:", g.sh([tc, g.D / "list"], cap=False).stdout.decode().split("\n")[0].split(" /")[0])
print("textcheck4 --begins:", g.sh([tc, "--begins", g.D / "begins"], cap=False).stdout.decode().strip())
q = g.evaluated(other, "ordinary"); print("evaluator: exit", q.returncode, g.told(q)[:60] if not q.returncode else g.words(q), re.findall(r'"cause":"[^"]*"', q.stdout.decode())[:1])
x, why = im.build(u); p = g.run(x, offer); print("image: exit", p.returncode, g.told(p)[:60], "| Lean's machine:", g.sh([g.judge(), "exec", g.D / "text", g.D / "offer"], cap=False).stdout.decode()[:40])
try: g.a1_bundle.bundle(new, "production", None, 0); w = g.a1_bundle.bundle(new, "production", None, 0)[0]["program.c"].decode(); print("the compiler writes", "this text" if w.endswith(u) else "another text, which only reports" if "duplicate-pattern-variable" in w else "another text")
except ValueError as e: print("the compiler refuses:", e)
