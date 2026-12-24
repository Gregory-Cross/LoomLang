"""mk_docs.py LAST OUT TABLE DOCS SMALL A4SET-COUNTS PAGE-SHA NEW-SHA : INSTALL.md, DAY.md and FREEZE.md of this delivery from those of edition-four-last. Each place that changes must be there exactly once."""
import re, sys
from pathlib import Path
last, out, table = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]).read_text(); docs, small, counts, page = int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
def edit(t, *pairs):
    for a, b in pairs: assert t.count(a) == 1, (t.count(a), a[:110]); t = t.replace(a, b)
    return t
def cut(t, a, b, new): assert t.count(a) == 1, (t.count(a), a[:110]); i = t.index(a); return t[:i] + new + t[t.index(b, i):]
rows = "".join(re.sub(r"\|[^|\n]*$", "|", l) + "\n" for l in table.split("\n") if l.startswith("| `"))
t = (last/"INSTALL.md").read_text(encoding="utf-8")
t = cut(t, "PROPOSED. Nothing here is installed.", "- Run every block", """PROPOSED. Nothing here is installed. This page takes the place of the INSTALL.md of `edition-four-last`. For **Windows PowerShell 5.1**, one page, no Git Bash.

**Eight patches, then one commit with the two images, which only the PC can make.** They fit main at `c6ef29ca` with the eleven commits of `claude/cloud-2026-12-23-three-installs` (all but 04, which main has), so the faster evaluator is in already. There is one form only: the member `L` is gone. The patch [e3-words.patch](e3-words.patch) isn't part of this page: patch 3 holds all of it. It is for main alone, if edition 4 waits. If it is on main already, take [3-after-e3-words.patch](3-after-e3-words.patch) in place of `3-compiler.patch`; the other seven stay, and the name of `machine` is `eeee351` until patch 3 is in.

""")
t = edit(t, ("$BRANCH = 'claude/cloud-2026-12-23-edition-four-last'", "$BRANCH = 'claude/cloud-2026-12-24-edition-four-final'"), ("$DIR = 'cloud-deliveries/2026-12-23-edition-four-last'\n$FORM = 'without-L'                                                    # or 'with-L', as the owner said", "$DIR = 'cloud-deliveries/2026-12-24-edition-four-final'\n$FORM = 'series'"),
    ("# 7 OK\n", "# 8 OK\n"), ("**If the last line prints other names, main isn't the one that the patches fit.** Stop. If the three small packages aren't in yet, they come first.", "**If the last line prints other names, main isn't the one that the patches fit.** Stop. If the packages of `three-installs` aren't in yet, they come first."),
    ('$COMPARE = "$D/stream_compare_test.py", "$D/long_rows_test.py"', '$COMPARE = "$D/stream_compare_test.py", "$D/long_rows_test.py"\n$WHOLE = "$D/plan_runs.py", "$D/writer_refusal.py"'),
    ("($PLAN + $TABLES + $SHAPES + $COMPARE + $OLDGATE)", "($WHOLE + $TABLES + $SHAPES + $COMPARE + $OLDGATE)"),
    ("($SET + $PLAN + $TABLES + $SHAPES + $COMPARE + $GATE + \"$D/broken_off_test.py\")", "($SET + $WHOLE + $TABLES + $SHAPES + $COMPARE + $GATE + \"$D/broken_off_test.py\")"),
    ("Step '7-lean' 'Add the Lean text of edition 4'\n", "Step '7-lean' 'Add the Lean text of edition 4'\nStep '8-old-gaps' 'Add a kept test of edition 3 for what its frozen set cannot see'\n"))
i = t.index("| `without-L`, after patch |"); j = t.index("\nThese are the names that Git gives"); t = t[:i] + "| After patch | `editions` | `machine` | `runtime` | `integration` | `src` |\n|---|---|---|---|---|---|\n" + rows + t[j:]
t = edit(t, ('git rev-list --count "$BASE..HEAD"                                                                     # 7', 'git rev-list --count "$BASE..HEAD"                                                                     # 8'),
    ("565 documents, 1130 runs: 1130 match", "%d documents, %d runs: %d match" % (docs, 2*docs, 2*docs)),
    ('"match": 1908, "incomplete": 12, "refused": 252, "no image": 12, "only reported": 76', counts),
    ("""Py "$D/a4_limit.py" "$W/regular2" "$N/limit"; $BAD += $LASTEXITCODE """, """Py "$D/a4_storage.py" --reference "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE            # "failed": []
Py "$D/e3_gaps.py" --evaluator "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE              # "cases": 470, "evaluator": true, "failed": []
Py "$D/a4_texts.py" --cmd "$U/regular2/evaluator.exe {key} {observer} program-stdin {bytes}"; $BAD += $LASTEXITCODE      # 128 of 128 runs as they must be
Py "$D/a4_limit.py" "$W/regular2" "$N/limit"; $BAD += $LASTEXITCODE """),
    ("The last public count, 561 more, is of an older evaluator with other prices: NOT RUN for this one.", "Expect **near 2,800 against the faster evaluator, and 0 in scope**: 2,803 with a copy of the tool for OCaml 5.3 on Linux, counted before two small repairs in the evaluator's words (`review-judges-four`), so the last digits can differ. The 561 of an earlier page counts something else."),
    ("Nobody has seen them end with the pinned compiler and these patches.", "Nobody has seen them end with the pinned compiler and these patches. The check of drivers and calls is stricter than on `edition-four-last`: it wants GCC's usual test after each helper that can say no."),
    ("**If `a1_hand` says that a right driver is refused, with `answer at the end` or `carry of a driver`,** the pinned compiler writes that end in another way than GCC 13 does, and the check in `check_image.py` (patch 5, [gate/GATE.md](gate/GATE.md)) is too strict for it, not the program wrong: stop, and send the text of that driver.", "**If `a1_hand` or `a1_jumps` says that a right text is refused,** the pinned compiler writes it in another way than GCC 13 does, and the check in `check_image.py` (patch 5, [DRIVERS.md](DRIVERS.md)) is too strict for it, not the program wrong: stop, and send that text."),
    ("foreach ($T in 'a4_set', 'a4_compared', 'a4_ends',", "foreach ($T in 'a4_set', 'a4_compared', 'a4_ends', 'a4_storage', 'e3_gaps',"), ("# seventeen times exit 0", "# nineteen times exit 0"),
    ("(with-L: 140934402 and 141142520)", ""), ("             # without-L\nif ($FORM -eq 'with-L') { $DIG = '6bfdbd829ee8f1aa', 'dc416ea181122ffc', 'f2b3de681de3a5cf', 'aa653389db2da2d6' }", ""),
    ("section 1: seven steps", "section 1: eight steps"), ("| 6 | the seventeen,", "| 6 | the nineteen,"),
    )
assert "with-L" not in t and "without-L" not in t, re.findall(r".*with(?:out)?-L.*", t)
(out/"INSTALL.md").write_bytes(t.encode())
d = (last/"DAY.md").read_text(encoding="utf-8")
d = edit(d, ("and once the digests of the seven patches", "and once the digests of the eight patches"),
    ("| 2 | owner | says whether `L` stays ([OWNER.md](OWNER.md)) | the answer is in a record, and it names the digest of the page in that form ([PAGES.md](PAGES.md)) | reading | the other folder |", "| 2 | coordinator | looks up the record of the decision that `L` goes | its file name, for row 8 and for FREEZE.md. The page of this series has the SHA-256 `%s` | reading | nothing has happened yet |" % page),
    ("`7 OK`; each step", "`8 OK`; each step"), ("nineteen of 2026-12-23, and the row of 2026-12-22 on the division that now says it is replaced. The answer on `L` isn't among them: it needs a row too, in a commit of its own", "nineteen of 2026-12-23, and the row of 2026-12-22 on the division that now says it is replaced. The decision on `L` isn't among them, since its record isn't public: it needs a row too, in a commit of its own (its text stands below the table)"),
    ("**First edit `$P/FREEZE.md`**, as UTF-8 without a mark at its start: in point 6 put the answer on `L` in place of the last sentence, which begins with \"**Whoever fills this page\". The script stops if it is still there. The images", "The images"),
    ("On Linux row 3 was rehearsed", "**The row on `L`**, for `docs/design/DECISIONS.md`, after \"Zero shifted left\", with the record's name in the last cell: `| **SOURCE · No `L` in a division.** The record of a division doesn't write down the smaller of the two widths, which stand beside it. `[decided]` See the Quote in MEMBERS of edition 4. | ... |`\n\nOn Linux row 3 was rehearsed"),
    ("that of patch 7.", "that of patch 8."))
(out/"DAY.md").write_bytes(d.encode())
f = (last/"FREEZE.md").read_text(encoding="utf-8")
f = edit(f, (", but for point 6 of \"What it rests on\"", ""), ("**Whoever fills this page puts here the owner's answer on the member `L`.**", "And that the record of a division doesn't write down the smaller of its two widths, `L`. The form in which a program says that it refuses, a line on standard error that begins with `refused:` or one of three older words, stands in E4-e and rests on the fourth rule of point 3."))
(out/"FREEZE.md").write_bytes(f.encode())
