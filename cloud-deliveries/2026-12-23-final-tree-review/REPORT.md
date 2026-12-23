# Second reading of the final tree of the seven operations

| Patch | Verdict |
|---|---|
| **1 evaluator** | **PASS WITH NITS** |
| **2 compiler** | **RETURN**, cured by my [patches/6-one-exit.patch](patches/6-one-exit.patch) on top. The five patches needn't be remade |
| **3 tests** | **PASS WITH NITS**. It stores the wrong exit of patch 2; patch 6 corrects that too |
| **4 gate** | **PASS WITH NITS** |
| **5 depth** | **PASS** |
| **INSTALL.md** | **RETURN**. A corrected page is here: [INSTALL.md](INSTALL.md) |

I found no wrong number, price, name or record in any patch. The reason for the RETURN: five old operations of a4-pair end with exit 2 at a limit, which the page of edition 4 forbids, and one comparer then calls the run a mismatch (part 6).

**Still open**
- **Windows: NOT RUN.** OCaml 5.5.2, the pinned GCC, the launcher, `check_pins.py`, the source gate, `a1_rules.py` and `a1_jumps.py` to their end.
- **My patches 6 and 7 and my INSTALL.md need a reader who isn't me.**
- **Push all commits together.** After commit 1 alone, `profile_names.py` fails with six cases. The author's report says that all quick tests pass after each step, but its script leaves this test out for step 1.
- **Owner, unchanged:** the price of `and`, `or`, `xor`; the order quotient, remainder, tuple; the 8,000,000 digits; a depth for each program.
- **`compiler/m2/editions/E4` holds a place holder.** The page of edition 4 brings another `descriptor.json` and must replace it, together with the digest in `checks.json`.

Statements are INFERENCE from my own runs unless marked.

## 1. Each commit alone

All five apply to 4f07c55f without an offset, and the evaluator builds with its pins on. 81 of 82 test runs pass ([results/steps.txt](results/steps.txt)). The one that doesn't: `profile_names.py` on step 1. It passes on main and from step 2 on.

The cause is real, and not only the test's: after commit 1 the evaluator runs a4-pair, while the compiler still takes the name for unknown. The image then reports `unknown-profile` with exit 0. No row of the table can describe that, so I give no patch. PROPOSED: say it in the commit message and push the commits together; the new INSTALL.md does.

## 2. The lines that are new in the assembly

| Lines | Judgement |
|---|---|
| `3-pins.patch` | Right: a build with the pins on passes |
| `AFTER.patch` | Right. Counting by price and not by name finds a fault that both sides share |
| `far-renamed.patch`, `limit-of-comparisons.patch` | Right |
| `depth-of-the-image-test.patch` | Right, and needed |
| `a4_ends.py` | Right, but for the exit in five of its starts |
| `a4_set.py` | Right. Two gaps, both closed by patch 7: nothing held the set and its `run.py` to `SHA256SUMS`, and a name in the list without a document passed |
| `new_images.py` | Right: it works on bytes, in the right order, and twice gives the same |
| The sentence in `PROGRAM-INPUT.md` | **Too narrow.** SOURCE: every number that a4-pair forms from digits meets the limit, so also those of `sub`, `shr`, `and`, `or`, `xor`. The 13 seconds hold for a shift only: a product of 20,000 by 10,000 digits takes 27 s, that division 57 s. Patch 7 |

## 3. The seams

| Place | What | What to do |
|---|---|---|
| `a1.h`, `A4_NOTE` and `A4_LINE` (patch 2) | `edition==4` is always true there: `valid` refuses any other edition first | patch 6 removes it |
| `arith` (2) | One limit in two wordings: "number width" and "stage size". The names stood in two places | patch 6: one table |
| `a1_compare.py` (none) | It doesn't know the new line `loom limit: ...`, so also a right exit 3 is an unknown message to it | patch 6; `a4_ends.py` now asks it |
| `program.ml:3822` (1) | The comment names only shifts and products. Stale | with the next change of that file, since its digest is pinned |
| `program.ml:3483` and `5421` (1) | Two places give the names `divmod.zero`, `.short`, `.funded`. They agree | leave |
| `a4_nat.c`, first line (2) | "PROPOSED, for a later edition" | when the edition is adopted |
| `choices.py`, `a2_export.py`, `a2_subject.py`, `arms.py` (2) | Four lists of the seven names in the compiler. The gate's own list is meant to be separate | leave; note it |
| `a1_bundle.py` (5) | The manifest still calls `D` provisional, though it is computed for edition 3 | leave |

- **Functions of the runtime touched by two patches:** only `arith`, `measure`, `commit` and `fields_ready` lie at places that patches 2 and 3 both touch, and patch 3 changes nothing but comments there. Patch 5 changes the code of `pending`, `preflight`, `a1_release`, `a1_match` and `a1_select`, which patch 2 leaves as it was for edition 3. I found no assumption of one patch that another breaks.
- **Patch 3 is called "tests" but changes three files of the runtime** (`a1_runtime.c`, `a4_event.h`, `a4_nat.h`), comments only. Their digests change, so an image built after commit 2 isn't bound to the tree after commit 3. PROPOSED: say so in its commit message.
- **Place holder and page:** with the page's descriptor in place, the C text for the 488 documents that give an image is the same.

## 4. Edition 3

| Question | Answer |
|---|---|
| Its files | None changes. Page, descriptor, test set and `freeze.py` equal the frozen commit 9ea8072c |
| Its set, new evaluator | `PASS`, `PASS, renamed`, `PASS, probe`, `PASS, probe, renamed`, with my Linux builds. The 13 older suites pass |
| 2,423 start documents that main keeps, old evaluator against new | 4,840 runs equal in exit, record and words; 6 last over 4 s and aren't judged |
| C text of the program, 1,961 images | the same bytes, before and after |
| Runtime, editions 1 and 2 | the same object code in every function, with gcc and mingw at -O2 |
| Runtime, edition 3 | the same object code after patches 1 to 4. **Patch 5 changes it**, for its stated reason: more than 64 open calls |
| Compiled set of edition 3 | 421 of 434 run, none differs, 13 can't run; the same on main |
| The repository's tests of edition 3 | 14 of 15 runs pass on the tree with my patches, whose object code for edition 3 is that of the author's tree. `a1_rules.py` can't end on Linux ([results/edition-3-tests.txt](results/edition-3-tests.txt)) |

One consequence of patch 5 is meant: a program of edition 3 that used to stop at 64 calls now goes on, as the evaluator does.

## 5. Compiled programs against the evaluator

| What | Result |
|---|---|
| 1,800 drawn programs: the seven with calls, tuples, choices, rules, lets and loops | 1,780 compared, 10,384 runs, **0 different**. In 20 the evaluator needs more than 12 s |
| Widest number in them | 19,947 binary digits |
| A stop at every paid event of 20 programs, at three boundaries | 1,530 events, 4,590 runs, **0 different** |
| 150 programs of 16 hard operations, up to about 19,200 digits | 2,400 results equal Python's; 134 programs are short enough for the evaluator and agree |
| Products and divisions of 20,000 digits | 5 runs, equal, and Python agrees |
| 60 programs under the address and undefined-behaviour sanitizers | no finding |

Each check has seen a fault: exchanged names of quotient and remainder differ in the drawn programs, and a quotient digit that isn't corrected in 39 of 150 hard programs. The drawn programs alone miss that second fault in 30 tries, which is why the hard ones exist. `stops.py` has no planted fault of its own.

## 6. Exit 2 or 3

| Who | What it says or does |
|---|---|
| Page of edition 4, E4-e (SOURCE) | a run that meets a limit is incomplete, "Its exit is neither 0 nor 2. No comparison counts an incomplete run, neither as agreement nor as a difference" |
| Page of edition 3 (SOURCE) | lack of storage is incomplete, and an invalid input is exit 2. It says nothing of a limit on prices |
| Evaluator | exit 4 at its 8,000,000 digits. Right |
| Image, the seven | exit 3. Right |
| Image, `add`, `sub`, `compare`, `get`, `length`, tuple, and every event of price 1 | **exit 2. Wrong for edition 4** |
| Launcher (SOURCE) | keeps the exit and judges nothing |
| `stream_compare.py` | incomplete for 2 and for 3 |
| `a1_compare.py` (SOURCE) | incomplete for 3; **for 2 "established mismatch"** |

So the author's sentence that no comparison takes it for a match is true, but one comparer counts it as a difference.

**The rule:** in edition 4 every limit of the build ends with exit 3. Patch 6 does it in one place, through which all limits go. Editions 1 to 3 keep exit 2: their object code stays the same, and their pages don't ask for more. Revisit that when a kept start of edition 3 meets such a limit. After the patch the 12 starts of `a4_ends.py`, the 508 documents, `a4_compared.py` and `a1_deep.py` pass.

## 7. INSTALL.md

Read command by command against the scripts. The blocks marked "both" of my page ran in a fresh clone, and the way back was tried after three commits. What was wrong:

1. **`HEAD~5..HEAD` is right only after exactly five commits.** After three it also takes back two commits of main. Now it uses a noted starting point.
2. **A failed test didn't stop the commit:** `| tail` hides the exit, and the commit stood in the same block.
3. **The source gate had no command,** and nobody was told to build main's probe image before step 1. Afterwards the tree can't make it.
4. **`W` and `N` were never created.** The first two builds are expected to fail, so that would have looked normal.
5. **`python3` can be the Store's stub on Windows.** Backslashes in `W` make `sha256sum` print another digest, and `a1_frames.py` refuses a relative folder.
6. **Smaller:** a revert over a staged step gets stuck; a forgotten `git add` stayed unseen; `check_pins.py` should pass on main first; the memory cap was missing; TREE.txt names another main (here it is `ee5ab6a6b68d5a98c242ae7fef3b44cfde0b8db9`).

## 8. My fifteen faults

Chosen and committed before I opened the author's list. I had already read the kept tests with their twins. **13 of 15 are noticed** by tests in the repository ([results/faults.txt](results/faults.txt)):

| Patch | Fault | Noticed by |
|---|---|---|
| 1 | a division pays one step less | E4 set |
| 1 | a right shift by bits(a) digits counts as wide | E4 set |
| 1 | the limit of 8,000,000 digits is ten times as high | **nobody** |
| 2 | a quotient digit is never corrected | `a4_compared`, `a4_set` |
| 2 | the borrow of the work left is lost | `a4_set` only |
| 2 | a left shift may have an analysis as operand | `a4_set` only |
| 3 | the set's runner takes an incomplete run for a match | **nobody** |
| 3 | `plan_runs` prices a product with 4p | `plan_runs kept` |
| 3 | a message names another site | `a4_ends`, `a4_set` |
| 4 | a division counts as one formation | `stream_compare_test` |
| 4 | a row that stands twice is taken | `p2_e4_test` |
| 4 | the verifier doesn't know `xor` | `p2_e4_test` |
| 5 | the depth without the margin | `a1_frames` |
| 5 | the check of an image uses 64 | `a1_frames` |
| 5 | tables for 64 calls only | `a1_frames`, `a1_deep` |

With my patches both open ones are noticed: `a4_ends.py --reference EVALUATOR` is the missing test of the evaluator's limit, and `a4_set.py` checks the digests first.

## My patches

| Patch | Goes on | What it does |
|---|---|---|
| `6-one-exit.patch` | the five | exit 3 for every limit of an E4 build, one table of words, `a1_compare.py` knows them, the test of the evaluator's limit |
| `7-set-and-words.patch` | 6 | the set is held to its digests, and the sentence in `PROGRAM-INPUT.md` |

Both optional patches of the author still apply on top.

## NOT RUN

- Anything on Windows or under wine; an image built in two steps with measured frames.
- A result near 8,000,000 digits; lack of storage; the two notes for a quote of about 2^61 digits.
- `a1_compare.py` on a whole launch of edition 4: its table of starts doesn't exist yet. I read its branch for exit 2 and ran only its check of the message.

Two subagents read `program.ml` against the page and INSTALL.md against the scripts. I checked their findings that stand here.

Lessons: a script that skips a test for one commit must say so in its result, or "all pass" is read as more than it is (`checks/steps.sh` of the author, step 1); and "no comparison takes it for a match" isn't enough, ask also whether one takes it for a mismatch.
New ideas: (1) give each installer page a noted starting commit in place of counted `HEAD~n` (tools); (2) an image could refuse for work before it meets the account's capacity when the grant itself is below 2^64, as the evaluator does, so fewer runs are incomplete (compiler); (3) keep a small set of hard divisions checked against Python in the repository, since drawn programs rarely reach a corrected digit (tests); (4) say in one place which exit each kind of ending has, for image, evaluator and comparers together (CONFORMANCE.md).
