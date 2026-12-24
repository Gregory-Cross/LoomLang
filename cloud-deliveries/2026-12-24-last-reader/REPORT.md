# The last reader's report

**The series: GO, after the freeze of edition 4, in the form in this folder, not in the older one.** Sixteen patches in [series/](series): the first twelve unchanged, byte for byte, and four new at the end. Then [the owner's ten](02-OWNER.md): the nine, seven of them mended, and one new. How to install: [INSTALL.md](INSTALL.md).

| a | b | c | d | e | f | g | h | i | j (new) |
|---|---|---|---|---|---|---|---|---|---|
| GO on the day of the freeze | GO | GO | GO | GO | GO | GO | GO | GO | GO, mine |

**The finished tree** with all patches, on the stand-in for the freeze: `97fc686079569f3e4f4613b7d31674e12cbae390`. The older one gave `b5fb3967…` here too, as its author printed.

**Is a published theorem in doubt? No.** But the older cure of the proofs' checks was not enough: in two more ways 1 = 2 passed check 3, in E3 and in E4. Both are closed, and a search from outside found no axiom and no hole in anything that is there ([01-GAP.md](01-GAP.md)).

## Open

1. **For the owner:** yes or no to each of the ten, one sentence each in [02-OWNER.md](02-OWNER.md). Take a whenever b, f or g goes in. (The older report's question *before* the freeze, on unexpected exit numbers, stands as it was; I didn't look into it.)
2. **My own lines need a reader:** series 13 to 16, owner j, the mended sentences in a to d, f, g and i, and the changes in `apply.py`. The proof of program 20 is from the branch `dot/0612`; new there are `Answered.lean` and its lines in the audit. Lean has checked it; that its statements say what the page says, only I have read.
3. **A push makes the name and address of the commits public.** `apply.py` now prints them. Look before you push.
4. The freeze was played by a stand-in. If it changes a page for visitors, the owner's patches stop, and the script now names the page and the patches that touch it.
5. second-lines works on the older series. Whatever it changes in the check scripts, `Audit.lean` or the pages must be fitted to this one.
6. If b is refused, the shelf's page keeps "none is proved", which is false today already.
7. Nobody has compared the 16 changed edges of the graph on 42 points with the paper itself.
8. Not noticed by the test of the compile script: a wrong `--observer` or `--seconds` in the command, the guard of the repository gone, a refusal after some bytes, a crash of edition 4 taken for a refusal. None was found in the script.
9. `prove/check_page.py` ends in a bare error if the evaluator isn't in `../loom-linux`. INSTALL.md says so.
10. **NOT RUN:** Windows, macOS, a browser, 14 wires on program 18, edition 4's whole set on compiled programs. `compiler/check_pins.py` says INCOMPLETE here, before and after my patches, since it wants the pinned Windows tools.

## 1. The author's own lines

SOURCE, all tried. **`apply.py`** did what it says with a space in both paths, a folder that exists (also an empty one), a second start, a remote that can't be reached, git set to Windows line ends, and patches with CR LF.

| What was wrong | Now |
|---|---|
| **With `GIT_DIR` set, as inside a git hook, it wrote its branch and commits into that *other* repository and said "All in"** | such variables are taken away; the other repository stays as it was |
| hooks set for all repositories ran at each commit | they don't |
| `apply.whitespace=fix` in git's settings gave a false alarm at patch 02 | it doesn't matter |
| a wrong address on GitHub asks for a name and password, and waits | it stops |
| one changed word on any visitors' page stopped all of the owner's patches without saying which page | it says which, and whose patches touch it |
| a changed word in EDITION.md isn't noticed, neither by the script nor by a test in INSTALL.md | test 0 in INSTALL.md: `pins.py`, `quotes.py`, `edition3.py` |

**The scripts and their tests** (series 16). No way to a false `SAME` for different records was found. These passed and no longer do: a page to which others link had vanished; a price with a digit missing in front; rows left out of a table; the planted slips of the layout writer when the writer was wrong anyway; a `SAME` although a side wrote on standard error.

**The changed sentences**: seven were wrong or out of date; the list is in 02-OWNER.md.

## 2. The gap

Four ways tried, two got through: a proof file that silences the audit, and a hole under a name outside the folder's name space. Stopped before already: a lie marked partial or unsafe, and a file behind a link. Details, cure and what no check stops: [01-GAP.md](01-GAP.md).

## 3. The three open points

- **The graph's proof** is in the repository now (series 14, `Shelf4/Graph`): what each of the three answers means, for every input; that every graph gets the right one; that the graph on 42 points gets its yes; and with no word of Loom, that 42 points aren't enough for R(5, 5). The shelf's file and the program of the theorems are compared like the others.
- **THEOREMS.md** of edition 4 has items 39 to 45, on 01 to 05 and 16 to 20 (series 15).
- **Page 18**: the networks are Batcher's of 1968. For 5, 8 and 12 wires they are on the shelf, a small script writes them for any number, and all 16 numbers of the table came out again. `run.py` compares 5 and 8 wires; 12 needs two commands, since its record is too long (owner b).

## 4. What was run on the finished tree

One clone, four processors. The Lean runs had a tree that differs from the finished one in page texts and three scripts under `compiler`, not under `reference/lean` nor in a program. Logs: [logs/](logs).

| | Result |
|---|---|
| from nothing | `E3-shelf` 69 files, 11 min; `E4-shelf` 120, 15 min; `E3` 35, 9 min; `E4` 48, 11 min: all passed, no old fingerprint moved |
| planted faults, whole sets | `E3-shelf` 85 of 85, `E4-shelf` 74 of 74, **`E3` 49 of 49, `E4` 70 of 70** (the last two were still running when the older report was written) |
| shelf, pages, page on proofs | 48 of 48 `MATCH`; 455 as printed, 0 not; as they say. Without the owner's patches 30, and 273 with 0 not |
| writer, its slips, kept starts, compile script | 0 wrong; 20 of 20; 12 of 12; all passed |
| five new faults in scripts and pages | noticed, 5 of 5 |
| the owner's choices | all 576 apply |
| `apply.py --rehearse`, from GitHub | 14 to 32 s, the tree above |

**One run failed first.** One half of the faults of `E3-shelf` said "this folder fails as it is" when both halves started at the same moment in one folder. Run again, started apart, it was 43 of 43. That the two builds were in each other's way is INFERENCE; INSTALL.md says to start them apart.

The older tree was also built from nothing here: 69, 106, 35 and 48 files, all passed.

## 5. A visitor's way from the front page to a proof

A fresh subagent went for programs 08, 20 and 01 or 03. It found the theorem quickly only for 01. **Where it got lost:** the pages of 03 and 08 said nothing of a proof; the README of the proofs named the theorem without a link; the link of 20 led to the top of a branch that says nothing of it; and README.md said "Nothing is proved in Loom". Now each README of the shelf's proofs begins with a table from program to theorem to file (series 15), eleven program pages lead there (owner j), and the front page speaks of these proofs (owner a). The way was not walked again after the mending: NOT RUN.

Lessons: a check that runs beside what it checks can be silenced by it; ask of each guard whose code runs while it looks. And plant the fault in a test's own healthy state too: two tests called everything noticed when the thing was broken from the start.
New ideas: PROPOSED (1) `checks/attack.py` as the beginning of one list of attacks that every later guard must stop (reference/lean) · (2) check 5 for `E4` as well, with a list of fingerprints of its own (reference/lean/E4) · (3) scripts that run git take away `GIT_DIR` and its kin; the team's other tools may have the same fault (all scripts that commit) · (4) after each change of the pages a fresh reader walks from the front page to one proof (docs/start)
