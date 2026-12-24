"""mk_install.py OLD-INSTALL OLD-DAY OLD-FREEZE OUT WITH-TABLE WITHOUT-TABLE : INSTALL.md, DAY.md and FREEZE.md of the last series, from those of the series before. Each changed place must be there exactly once."""
import re, sys
from pathlib import Path
old, day, freeze, out = map(Path, sys.argv[1:5]); tw, tn = (Path(p).read_text() for p in sys.argv[5:7])
def edit(t, *pairs):
    for a, b in pairs: assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
    return t
def cut(t, a, b, new):
    i = t.index(a); j = t.index(b, i); assert t.count(a) == 1; return t[:i] + new + t[j:]
rows = lambda t: "".join(re.sub(r"\|[^|\n]*$", "|", l) + "\n" for l in t.split("\n") if l.startswith("| `"))
t = old.read_text(encoding="utf-8")
t = cut(t, "PROPOSED. Nothing here is installed.", "- Run every block", """PROPOSED. Nothing here is installed. This page takes the place of the INSTALL.md of `edition-four-whole`. For **Windows PowerShell 5.1**, one page, no Git Bash.

**Seven patches, then one commit with the two images, which only the PC can make.** They fit main after the three small packages (`claude/cloud-2026-12-23-three-installs`), so the faster evaluator is in already. The names of the owner's records stand in patch 6.

**Before you begin** the owner has said whether the member `L` stays ([OWNER.md](OWNER.md)). The folder `with-L` holds the series in which it stays, `without-L` the one in which it goes. Take one of them, never a patch of each: only patch 6 is the same in both.

""")
t = edit(t, ("$BRANCH = 'claude/cloud-2026-12-23-edition-four-whole'", "$BRANCH = 'claude/cloud-2026-12-23-edition-four-last'"), ("$DIR = 'cloud-deliveries/2026-12-23-edition-four-whole'", "$DIR = 'cloud-deliveries/2026-12-23-edition-four-last'\n$FORM = 'without-L'                                                    # or 'with-L', as the owner said"),
    ('Sums "$P/patches"; Sums "$P/last"; Sums "$P/order"                      # 7 OK, 7 OK, 3 OK', 'Sums "$P/$FORM"                                                       # 7 OK'),
    ("git diff --stat 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2 HEAD -- compiler reference examples docs/design .gitattributes      # nothing", "function Names { ('compiler/m2/editions', 'compiler/m2/machine', 'compiler/m2/runtime', 'compiler/m2/integration', 'reference/ocaml/src' | ForEach-Object { git rev-parse --short=7 \"HEAD:$_\" }) -join ' ' }\nNames                                                                 # BASENAMES"),
    ("**If the last line prints something, main has moved under the patches.** Stop. If it is only the faster evaluator, go to section 6. Else the series", "**If the last line prints other names, main isn't the one that the patches fit.** Stop. If the three small packages aren't in yet, they come first. Else the series"),
    ("- **`RECORD NAME`** stands in patch 6 where the name of the owner's record belongs, which isn't public. Section 1 ends with putting the names in.\n", ""),
    ('git apply --index "$P/patches/$Name.patch"; if', 'git apply --index "$P/$FORM/$Name.patch"; if'))
t = cut(t, "**Then what the owner decided.**", "Each `Step` must print", "")
i = t.index("| After patch | `compiler` |"); j = t.index("\nThese are the names that Git gives"); t = t[:i] + "| `without-L`, after patch | `editions` | `machine` | `runtime` | `integration` | `src` |\n|---|---|---|---|---|---|\n" + rows(tn) + "\n| `with-L`, after patch | `editions` | `machine` | `runtime` | `integration` | `src` |\n|---|---|---|---|---|---|\n" + rows(tw) + t[j:]
t = edit(t, ("Each `Step` must print `committed`, its patch and the two names of this table, and no line `STOP`.", "Each `Step` must print `committed`, its patch and the five names of its table, and no line `STOP`."),
    ('"committed $Name $(git rev-parse --short=7 HEAD:compiler) $(git rev-parse --short=7 HEAD:reference/ocaml)"', '"committed $Name $(Names)"'),
    ("These are the names that Git gives to the two folders.", "These are the names that Git gives to the folders `editions`, `machine`, `runtime` and `integration` of `compiler/m2` and to `reference/ocaml/src`. No digest of an image stands in them, so they are the same on every PC."))
t = cut(t, 'git rev-list --count "$BASE..HEAD"', "## 2. The evaluator's images", 'git rev-list --count "$BASE..HEAD"                                                                     # 7\nSelect-String -Path docs/design/*.md -Pattern \'RECORD NAME\' -CaseSensitive                              # nothing\n```\n\n')
t = re.sub(r"552 documents, 1104 runs: 1104 match \.\.\. Every run is a match \(with 3-shift-zero 564 and 1128\)", "565 documents, 1130 runs: 1130 match ... Every run is a match", t); assert "565 documents, 1130 runs" in t
t = edit(t, ('"match": 1856,', '"match": 1908,'))
t = cut(t, "$DIG = '6bfdbd829ee8f1aa'", "Select-String -Path \"$N/divides", """$DIG = 'f304b2ce1c0cff7a', 'df0fe549eafc3324', 'f2b3de681de3a5cf', 'aa653389db2da2d6'             # without-L
if ($FORM -eq 'with-L') { $DIG = '6bfdbd829ee8f1aa', 'dc416ea181122ffc', 'f2b3de681de3a5cf', 'aa653389db2da2d6' }
""")
t = edit(t, ("# 4 rows of divides: 140934402 and 141142520 bytes", "# 4 rows of divides: 140920402 and 141128520 bytes (with-L: 140934402 and 141142520)"), ("# 4 rows of never-divides: 148112933 and 148329047 bytes", "# 4 rows of never-divides: 148112924 and 148329038 bytes"))
t = cut(t, "The bytes and digests above are those without", "**Six rows have no whole command.**", "")
t = edit(t, ("statements: 734 (740 with 3-shift-zero), the pinned ones", "statements: 740, the pinned ones"), ("That mustn't happen, since each patch of `last` brings the digests with it.", "That mustn't happen, since patch 7 brings the digests with it."), ("section 1: seven steps and those of `last`", "section 1: seven steps"))
t = edit(t, ('Else `git apply --index -R "$P/patches/NAME.patch"`, for a `LastStep` `"$P/last/NAME.patch"`. For "Some of the four": `git checkout HEAD -- compiler/m2/editions/E4 reference/lean/E4`. Then', 'Else `git apply --index -R "$P/$FORM/NAME.patch"`. Then'))
t = t[:t.index("\n## 6. If the faster evaluator is on main already")]
t = t.replace("BASENAMES", sys.argv[7])
t = edit(t, ("The fifth can't run on Linux at all.", "The fifth can't run on Linux at all. **If `a1_hand` says that a right driver is refused, with `answer at the end` or `carry of a driver`,** the pinned compiler writes that end in another way than GCC 13 does, and the check in `check_image.py` (patch 5, [gate/GATE.md](gate/GATE.md)) is too strict for it, not the program wrong: stop, and send the text of that driver."),
    ("They fit main after the three small packages (`claude/cloud-2026-12-23-three-installs`)", "They fit main after the three small packages (`claude/cloud-2026-12-23-three-installs`), with or without commit `c6ef29ca` before them"))

(out/"INSTALL.md").write_text(t.rstrip("\n") + "\n", encoding="utf-8", newline="\n")
d = day.read_text(encoding="utf-8")
d = edit(d, ("| reads what only its author has read: INSTALL, DAY and FREEZE, `a4_page.py`, the merged places that [SERIES.md](SERIES.md) lists, the last patches, and once the digests of all patches | a verdict with the digests |", "| reads what only its author has read: REPORT.md says what that is, and once the digests of the seven patches | a verdict with the digests |"),
    ("answers questions 1 to 3 of [OWNER.md](OWNER.md) | each answer is in a record, and it names the digest of the page that the choice gives (table in [PAGES.md](PAGES.md)) | reading | another choice of `last`", "says whether `L` stays ([OWNER.md](OWNER.md)) | the answer is in a record, and it names the digest of the page in that form ([PAGES.md](PAGES.md)) | reading | the other folder"),
    ("the counts of `OK`; each step `committed`; no `RECORD NAME` left", "`7 OK`; each step `committed`; no `RECORD NAME`"),
    ("nine of 2026-12-23, and the row of 2026-12-22 on the division that now says it is replaced. The five decisions on the operations and the answers of row 2 aren't among them: they need rows too | each names its record", "nineteen of 2026-12-23, and the row of 2026-12-22 on the division that now says it is replaced. The answer on `L` isn't among them: it needs a row too, in a commit of its own | each names its record, and each record says what its row says. Only somebody who has the records can see that"),
    ("| four files, and in them only names, rows and digests. One other changed byte reopens the review |", "| two files, or three with the row on `L`, and in them only sizes, digests and that row. One other changed byte reopens the review |"),
    ("`$SEEN` is the last commit whose bytes a reader has passed: that of the last patch of INSTALL 1, before the names of the records.", "`$SEEN` is the last commit whose bytes a reader has passed: that of patch 7."),
    ("# these four files: docs/design/DECISIONS.md, docs/design/DESIGN.md, compiler/m2/development/stream_reference.py, reference/ocaml/run.py", "# compiler/m2/development/stream_reference.py and reference/ocaml/run.py; with the row on L also docs/design/DECISIONS.md"),
    ("# in them only names of records, rows of decisions, sizes and digests", "# in them only sizes, digests and that row"),
    ("in point 6 take out each point that the owner refused, add the answers on `L` and on zero shifted left, and delete the two sentences from \"**If the owner refused\" to \"zero shifted left.\" The script stops if they are still there.", "in point 6 put the answer on `L` in place of the last sentence, which begins with \"**Whoever fills this page\". The script stops if it is still there."),
    ("On Linux row 3 was rehearsed from the page in PowerShell 7 (REPORT.md).", "On Linux row 3 was rehearsed from the page in PowerShell 7 (REPORT.md)."))
(out/"DAY.md").write_text(d, encoding="utf-8", newline="\n")
f = freeze.read_text(encoding="utf-8")
f = edit(f, (" **If the owner refused one of the four, whoever fills this page takes it out of this sentence first.** The same person adds here the answers on `L` and on zero shifted left.", " And the price row of zero shifted left, `shl.zero` (E4-b). **Whoever fills this page puts here the owner's answer on the member `L`.**"),
    ("**No script can see who typed the owner's words.**", "**Thanks** to nnevess, who wrote an evaluator of edition 3 from the pages alone and found places in them that can be read in two ways. Edition 4 settles them.\n\n**No script can see who typed the owner's words.**"))
(out/"FREEZE.md").write_text(f, encoding="utf-8", newline="\n")
