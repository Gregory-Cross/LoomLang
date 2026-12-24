"""The table of trees in INSTALL.md and the digests of the page in PAGES.md. usage: table.py CLONE INSTALL.md WAYS PAGES.md"""
import re, subprocess, sys
g = lambda *a: subprocess.run(["git", "-C", sys.argv[1], *a], capture_output=True, text=True, check=True).stdout.strip(); r7 = lambda r: g("rev-parse", "--short=7", r)
rows, pages = [], []
for i, n in enumerate(("1-evaluator", "2-edition", "3-compiler", "4-judges", "5-last-place", "6-design", "7-lean")): r = "series~%d" % (6-i); rows.append("| `%s` | `%s` | `%s` |" % (n, r7(r+":compiler"), r7(r+":reference/ocaml")))
import hashlib; pages.append("| none | `%s` |" % hashlib.sha256(subprocess.run(["git", "-C", sys.argv[1], "show", "series:compiler/m2/editions/E4/EDITION.md"], capture_output=True).stdout).hexdigest())
for l in open(sys.argv[3]): a, ps = l.split(" : "); t, c, r, p = a.split(); n = ", ".join("`%s`" % x for x in ps.split()); rows.append("| %s, and no other of `last` | `%s` | `%s` |" % (n, c, r)); pages.append("| %s | `%s` |" % (n, p))
t = open(sys.argv[2], encoding="utf-8").read(); h = "| After patch | `compiler` | `reference/ocaml` |\n|---|---|---|\n"; a = t.index(h)+len(h); b = t.index("\n\n", a); t = t[:a]+"\n".join(rows)+t[b:]
t = re.sub(r"after patch 1 `\w+`, after `2-without-L` `\w+`, after `3-shift-zero` `\w+`", "after patch 1 `%s`, after `2-without-L` `%s`, after `3-shift-zero` `%s`" % tuple(r7(x+":reference/ocaml") for x in ("ordn", "V-OL", "V-OZ")), t); open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(t)
open(sys.argv[4], "w", encoding="utf-8", newline="\n").write("# The page's SHA-256 for each choice\n\nSOURCE: `EDITION.md` after the patches of `last` that stand in the row. An answer of the owner names the one that it gives.\n\n| Patches of `last` | `compiler/m2/editions/E4/EDITION.md` |\n|---|---|\n"+"\n".join(pages)+"\n\nWith only some of the four points it is another one: `points.py` changes it, `Get-FileHash` tells it.\n")
