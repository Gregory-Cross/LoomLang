# PASS WITH NITS: every number and nearly every statement about Loom is right, but the way in is longer and harder than it needs to be, and refused programs are not explained

**Use it for:** the seven programs, their outputs and their prices. All are correct.
**Correct first:** (1) start with the playground; (2) say `python3`, and use the system's OCaml 4.14.1; the 7-minute source build isn't needed; (3) explain mistakes: `practice.py` hides Loom's reason for a refusal; (4) the words listed under (c). A page with all this done and run: [FIRST-PROGRAM-CORRECTED.md](FIRST-PROGRAM-CORRECTED.md).
**Still open:** a trial with a real newcomer; Windows; macOS; the packet's installer to its end (this machine's network does not allow gmplib.org).

Line numbers are those of FIRST-PROGRAM.md, 247 lines. Everything is SOURCE (run or read here) unless marked.

## 1. The page followed word by word (fresh folder, fresh HOME, Ubuntu 24.04, Python 3.13)

| Step | Result | Time |
|---|---|---|
| 14 ZIP of the tutorial branch, no login | works, 18.7 MB; same files as the delivery under review | 2.4 s |
| 15 set TUTORIAL | no command shown; I had to look up the folder's name | |
| 30-35 bare clone, packet by `git archive` | exit 0 | 3.1 s |
| 42 `install-tools.sh` | **exit 22** here: gmplib.org is refused by this machine's network, not a fault of the page. A second try says only `refuse nonempty workshop` (exit 2): delete the folder first. The page doesn't say so | 2.0 s |
| 43 `prepare.py` | exit 0, 245 files and 18 locks agree | 1.3 s |
| 44 `build.sh` with the installer's prefix | exit 1 without a word, as OCaml is missing | |
| **Repair:** `/usr` (installed OCaml 4.14.1) in place of `$WORK/prefix` | exit 0 | 2.7 s |
| 102-234 all the rest, in order | exit 0 each; all 8 shown summary lines, the practice output and the excerpt of line 119 are printed exactly; 14/14 MATCH | under 1 s in all |

- Reachable without login: the three branches, commits 724fd4f, 9485e68 and 53f1845, and the linked pages (HTTP 200).
- The evaluator's sources are the same tree (e00eeb96) at 724fd4f, at 9485e68 and at main e674e45. Line 19 is right.
- How long the promised build takes: OCaml's own part of the installer (configure, `make -j1 world.opt`, install), run by me from the same tarball: 353 s on a shared machine. The packet's own log adds up to about 7 minutes for everything. "May exceed half an hour" (53) is careful but frightens, and it stands after the command.
- **GMP, m4 and Zarith are not needed.** `build.sh` links none of them. With only the OCaml that I built from source, the evaluator builds and gives 14/14.
- Nothing needs root, and nothing was written outside the new folder except in the unpacked tutorial, where `cd "$TUTORIAL"` puts the run folders.
- A stock Ubuntu 24.04 has `python3` but no `python` (no package owns the one on this machine). With `python` taken off the path: "command not found", exit 127. `install-tools.sh` calls `python` inside too.

## 2. Outputs and prices against edition 3

Own sums from the rows of E3-b ([prices.py](prices.py)), made before the first run of the evaluator:

| Program | Own sum | Page | Evaluator, both observers |
|---|---|---|---|
| hello | (2,0), 2 | same | same |
| cut | (1,0), stop on work, 1 short | same | same |
| list-add | 1 + (3+2) + (3+2) + 28/2 + (4+2) + 29/3 = (74,5), 6 | same | same |
| rules / rules-fallback | (4,0), 2 / 0 | same | same |
| search | (406,30), 46 commits, (3, equal) | same | same |
| search-odd | (332,22), 40 commits, none | same | same |

By outcome: 12 returns, 2 stops, 0 refusals. The page shows no refused program at all.
Planted faults, each seen to fail: result 99 for hello in a copy of EXPECTED.json (one DIFF, 1/2, exit 1); a wrong add/compare price in a copy of `loom.js` (6 of 14 differ, exit 1); a wrong shown line in the corrected page (named, exit 1).

## 3. The exercise with natural mistakes ([mistakes.py](mistakes.py), 19 edits and one repeat)

| Mistake | What the newcomer sees | In the page? |
|---|---|---|
| comma missing | 14 lines of Python, last `Expecting ',' delimiter: line 6 column 3` | no |
| "W":"2" | `not complete: exit=2, ... expected a natural at /grant/W`, a good message | no |
| unknown pool name, `x` for `d.x`, wrong root | exit 2 with the exact place, good | no |
| **C missing; wrong name in offered; wrong site or visit 0 in selection; rules under a3a-pair** | **`not a whole record`, nothing else.** The evaluator did give the reason (such as `unknown-occurrence`) with exit 0; `practice.py` puts it in record.jsonl and doesn't say so | no |
| visit 2, never reached | runs; selected_debit [0,0], which looks like an unpaid step | no |
| the same `--out` again | 8 lines of Python, `FileExistsError`; also after a failed try, since the folder is made before the file is read | line 99 in part |

PROPOSED for `practice.py`, before its "not a whole record" line:
`if rows and rows[-1].get("kind")=="pre-entry":raise SystemExit("refused before the first step: "+rows[-1]["report"]["cause"]+" "+json.dumps(rows[-1]["report"]["locus"]))`. Tried on a copy: missing C, wrong offered name, wrong site and visit 0 then each name their cause. The corrected page works without this change.

## 4. The playground as a first page: yes

- All 7 programs run there under both observers, with the same steps, prices, allowances and outcomes as the evaluator's records ([playground_check.cjs](playground_check.cjs), 14/14). In Chromium, opened from disk: the same results, 5 requests (its own files), no error.
- Of the mistakes in section 3 it names the cause of every refused one at once, on the page (a wrong selection only when the linked-exact box is ticked). It also takes the price apart (29 = 4 + 3 + 16 + 6), which the page never does.
- Machine time to a first result: playground 2.5 s download and 2 s to open; this page about 10 s with an installed OCaml, INFERENCE about 7 minutes with the source build. INFERENCE for a person, with reading: about 3 minutes against 15 to 30.
- The tutorial's base 724fd4f has no playground; main has. The page doesn't mention it.
- PROPOSED: playground first, hello explained there, then the evaluator for the record. So the corrected page does.

## 5. Findings with proposed text

**(a) Where it fails**

| Line | Fault | PROPOSED |
|---|---|---|
| 43, 103, 129, 148, 165, 194-195, 219-220, 234 | `python` isn't there on a stock Ubuntu | `python3`; for the installer "needs a command named `python`" |
| 15 | no command | `TUTORIAL="$BASE/dot-deliveries/2026-12-22-DOT-0311-YOUR-FIRST-LOOM-PROGRAM"` after `git archive` from the one clone |
| 24 | "check that ... are installed", no way given | `sudo apt install git gcc python3 ocaml-nox`, then `ocamlopt -version` must print 4.14.1 |
| 42 | long, silent, not needed, and a retry is refused | build with `/usr`; the installer as a second route; "If a download fails, delete the folder before you try again" |
| 138-154 | mistakes not explained | table in section 5 of the corrected page |

**(b) Promises too large, or in the wrong place**

| Line | Text | Remark |
|---|---|---|
| 54 | "this tutorial is short once it exists" | true (seconds), but a newcomer meets 60 lines before the first program |
| 239 | "compare its summary.json and raw stream with EXPECTED.json" | EXPECTED.json has only digests of the streams. PROPOSED: "with the file of the same name in runs/" |
| 242 | "Formed value names are about to change" | no public page that I searched (edition, PROGRAM-INPUT, spec, design) says so, and the reader can do nothing with it. Take out 242-245 |

Nothing claims a proof or full acceptance; lines 7, 60, 215 and 240 are honest.

**(c) Words too late or never** (all in [NEWCOMER-LOG.md](NEWCOMER-LOG.md))

| Word | Used | Explained |
|---|---|---|
| work, construction "cells" | 5 | by example only at 116; that a cell is a binary digit: 181, barely |
| observer, linked-exact, "ordinary observation" | 93 | 108, in brackets |
| commit | 111 | 117 |
| get's price and "width" | 176 | 180, after the table; "width" is never said to be the number of binary digits |
| 28 and 29 for an add | 177 | never; the formula is missing |
| none | 212 | 228 |
| evaluator, probe, pin, coordinator, resolved, descriptor, quote, committed prefix, settled, public_actions, later_readable_state, ⟨⟩, trace | 7 to 224 | never |

**(d) Wrong or imprecise**

| Line | Fault | PROPOSED |
|---|---|---|
| 5 | "construction counts newly made logical cells". Not only new ones: 1+2 in list-add gives the 3 already in the pool (`"interned":true`) and still pays 2 | "Construction pays for the values that a step makes, also when an equal value exists already" |
| 180 | "2+width(index) before child reads": the reads come and are paid first | "2+width(index), beside the two reads" |
| 191 | a3b-pair "adds rule selection". It adds case_of as well, which section 7 of the page uses; in a3a-pair both are refused | "Rules and case_of need the profile a3b-pair" |
| 126-133, 168, 198, 223 | each command prints three lines, the page shows one, now ordinary, now linked, without saying so | "From here on the page shows one of the lines printed" |
| 213 | "independently reached comparison" | "the same comparison done again" |

## 6. The corrected page

About 245 lines, new order: playground, hello, build, record, cut and mistakes, list-add with its price formula and an exercise, rules, search, next steps. 157 of the 247 lines changed or went. That isn't a small correction, so it needs an independent reader too.
Its 22 commands ran in a new folder with a new HOME and no `python` on the path: all exit 0, all 13 shown lines printed ([page_check.py](page_check.py)), 7 s in all. The exercise (10 in place of 3): W 86, C 6 returns 13; W 85 stops on work; C 5 stops on construction. It keeps the author's scripts and programs unchanged, from commit d792b867.

## NOT RUN
Windows, macOS, a human newcomer, `apt install` from nothing, the installer beyond its second download, GMP, m4 and Zarith from source, browsers other than Chromium.
