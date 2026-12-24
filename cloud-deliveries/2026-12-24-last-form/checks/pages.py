"""pages.py INSTALL DAY FREEZE OUT : this folder's three pages, from those of two-reasons (…-guard-exit.md) and guard-exit. Each change is an old and a new text."""
import re,sys
from pathlib import Path
i,d,f,out=map(Path,sys.argv[1:5])
def make(src,name,pairs):
    s=src.read_bytes().decode()
    for a,b in pairs:
        assert s.count(a)==1,(name,s.count(a),a[:90]); s=s.replace(a,b)
    (out/name).write_bytes(s.encode())
t=i.read_bytes().decode()
def between(a,b): x=t.index(a); return t[x:t.index(b,x)]
make(i,"INSTALL.md",[
 (between("PROPOSED. Nothing here is installed.","- Run every block in the root"),"""PROPOSED. Nothing here is installed. For **Windows PowerShell 5.1**, one page, no Git Bash.

**Ten patches, then one commit with the two images, which only the PC can make.** They fit main at `9100b7f1`. Everything they need is in this folder. 1 to 8 are those of `guard-exit`, 9 is that of `two-reasons`, both byte for byte; 10 is one more kept test. In this form a compiled program that meets its limit on open calls ends with exit 3 (the owner, 2026-12-24).

**The other form**, with five mends in the words of the page, has one patch more: [PAGE-FORM.md](PAGE-FORM.md). Choose before section 1. Without a choice this page holds as it is.

If `e3-words.patch` of `edition-four-final` is on main already, stop: patch 3 holds all of it and won't apply.

"""),
 ("$BRANCH = 'claude/cloud-2026-12-24-guard-exit'","$BRANCH = 'claude/cloud-2026-12-24-last-form'"),
 ("$DIR = 'cloud-deliveries/2026-12-24-guard-exit'","$DIR = 'cloud-deliveries/2026-12-24-last-form'"),
 ("# 8 OK\n","# 10 OK\n"),
 (between("git fetch -q origin claude/cloud-2026-12-24-two-reasons;","function Names"),""),
 ("set `$BASE`, `$A` and `$A9` to the names","set `$BASE` and `$A` to the names"),
 ("If the packages of `three-installs` aren't in yet, they come first. Else the series","The series then"),
 ("$SET + $PLAN)\n```","$SET + $PLAN)\nStep '10-after-the-limit' 'Keep a test for a run that fails after the line of its limit on open calls' @(\"$D/broken_off_test.py\")\n```"),
 ("| `9-two-reasons` | `ee146c2` | `a2db4bd` | `e91b943` | `d90c98a` | `69f7669` |\n","| `9-two-reasons` | `ee146c2` | `a2db4bd` | `e91b943` | `d90c98a` | `69f7669` |\n| `10-after-the-limit` | `ee146c2` | `a2db4bd` | `e91b943` | `d90c98a` | `69f7669` |\n"),
 ("# 9\n","# 10\n"),
 ("[DRIVERS.md](../2026-12-24-edition-four-final/DRIVERS.md)","`DRIVERS.md` on the branch `edition-four-final`"),
 ("[DAY.md](DAY-guard-exit.md)","[DAY.md](DAY.md)"),
 ("section 1: nine steps","section 1: ten steps"),
 ("Get-Content \"$N/a4_set.txt\" -Tail 1","Get-Content \"$N/a4_ends.txt\" -Tail 1                                                            # \"starts\": 17, \"runs\": 90, \"twins\": 11, \"failed\": []\nGet-Content \"$N/a4_set.txt\" -Tail 1"),
])
make(d,"DAY.md",[
 ("[INSTALL.md](INSTALL-guard-exit.md)","[INSTALL.md](INSTALL.md)"),
 ("REPORT.md says what that is, and once the digests of the nine patches","REPORT.md says what that is, and once the digests of the ten patches"),
 ("`8 OK`, then `1 OK`; each step","`10 OK`; each step"),
 ("looks up the record of the decision that `L` goes | its file name, for row 8 and for FREEZE.md.","looks up the records of two decisions: that `L` goes, and the exit at the limit on open calls | their file names, for row 8 and for FREEZE.md."),
 ("The decision on `L` isn't among them, since its record isn't public: it needs a row too, in a commit of its own (its text stands below the table: block 8)","The decisions on `L` and on the exit aren't among them, since their records aren't public: each needs a row, both in one commit of its own (their texts stand below the table: block 8)"),
 ("or three with the row on `L`, and in them only sizes, digests and that row.","or three with the two rows, and in them only sizes, digests and those rows."),
 ("# one file, 1 insertion","# one file, 2 insertions"),
 ("Enter the decision on L in the register","Enter the decisions on L and on the exit in the register"),
 ("that of patch 9.","that of patch 10."),(")[8]; $SEEN",")[9]; $SEEN"),("patch 9 is the ninth commit","patch 10 is the tenth commit"),
 ("with the row on L also docs","with the two rows also docs"),("only sizes, digests and that row\n","only sizes, digests and those rows\n"),
 (" (block 8 then shows 2 insertions)",""),
])
make(f,"FREEZE.md",[])
