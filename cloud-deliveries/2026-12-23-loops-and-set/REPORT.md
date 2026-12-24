# The page on long loops and the second set: a reader's report

**(a) The loop page: not as it was; install [a.patch](a.patch).** Its programs and numbers were right. The text was too dense for a beginner, gave advice that fails in cases a beginner meets, and hid the point that matters most.

**(b) The second set: install [b.patch](b.patch), not the first version.** Its answers and its table of faults hold. The runner could report success on a damaged set; that is mended, and the folder is 120,613 bytes in place of 392,526.

Both patches are against 4f07c55f64c65d85cfdf6802b48e21183f93eb77. Digests: [DIGESTS.sha256](DIGESTS.sha256). Commit messages: `a.msg`, `b.msg`.

**Still open**

1. The new text of the page, `stream-loop.py`, the changes in `run.py` and the set's README are mine. Nobody else has reviewed them. Three new readers worked from the page; after them I changed eight sentences, which no new reader has tried.
2. The link to the page stands in WRITE.md, not in RUN.md as in the first version. The reader of RUN.md hasn't written a program yet. RUN.md is unchanged.
3. `check_pages.py` is changed in two places, so that it types this page's commands too.
4. Neither set catches a carry lost at digit 128. PROPOSED: add [carry-chain-130.json](carry-chain-130.json), (2^130 − 1) + 1. It isn't in the patch, because a second person should confirm its answer first.
5. NOT RUN: Windows and macOS; compiled programs; human readers (all readers were models); `check_pins.py` to its end (it says INCOMPLETE on Linux, before and after, because it looks for `gcc.exe`).

What stands below is SOURCE (run here, on Linux with OCaml 4.14.1, Rust 1.97.0, Python 3.13) unless marked.

## (a) The page

**Programs and numbers.** All six starts of the first version gave the printed results, prices, lines and bytes. So did the formulas 16n + 14 and 21n + 29.

**Advice that was wrong or missing**

| The page said | What happens |
|---|---|
| Ask i = n; i must grow | A loop that begins at 1, as for neighbours, never ends on the empty list. |
| Test the empty list | Making `v7` empty is refused: `two pool references hold one value`, because `empty` is there already. |
| Copy this start (grant 2,000,000) | A loop that never ends gives `No answer: … signal 25` in place of `Stopped: work ran out`. |
| "a recursive call inside arithmetic is different" | For 200 entries it writes 97,236,595 bytes, against 8,217,972 with the sum carried along. The work is nearly the same (36,050 and 36,192). `times.json`, which beginners copy, is of this kind. |
| Let-bind a value needed twice | For a plain read it costs more: 50,981 against 50,781 work, and 8% more bytes. For a `get` it saves 2% work and under 1% of the bytes. |
| Site names are human labels | `entry` is refused as a name, and so is a name with a dot. |
| Keep the selection if main's root is still s1 | The ordinary report ignores it. |

Workshop words stood on it ("by Dot", "shared build slot", "shelf runner's source-documented stdout cap"). The new page has none.

**Readers.** Each wrote two loops, with tests on an ordinary and an empty list. `run` logged each attempt.

| | Programs | Right on the first run | Refusals |
|---|---|---|---|
| First version, three readers | 6 | 5 | 1: `site name "entry" in walk`. The reader guessed that the name is reserved and renamed the site. No page said so. |
| New version, three new readers | 6 | 6 | 0 |

INFERENCE: six against five proves nothing about the page. The sentences that they read twice are the better measure: 8 to 13 for each reader before, 3 to 5 after. All three of the second round stumbled over the sentence about beginning at 1, and missed the larger of two values, or the rule that a `case_of` can't be an operand. Those are among the eight sentences changed afterwards.

**Files.** LONG-LOOPS-RUN.md, `sum-10` and `last-diff-10` are gone: the page has the commands, `sum-4` is the small sum, and `equal-10` has both inputs in its pool. The sites have names in place of s1 to s21; results and prices of the programs stayed the same (one comparison answers `less` where it answered `equal`). `stream-loop.py` now takes the same folder as `linux-quickstart.py`, prints the same words, and tells a stop from a failure.

| New bytes | First version | Now |
|---|---|---|
| (a) | 98,834 | 52,078, of them 37,833 for the two lists of 2000 |
| (b) | 392,526 | 120,613 |

## (b) The second set

**Runs.** First version: 144 of 144 match the reference, in 3.1 seconds. Now: 138 of 138.

**The Rust evaluator** can't pass, before or now: it takes a file and prints one line, not a record. I compared its ending, result, prices and linked figures with the reference's last line: 144 of 144 the same (138 returns, 4 cuts, 2 interruptions). With a fault planted in the reference, 6 of the 144 differed. The new `answers.jsonl` keeps these public answers, so that such an evaluator has something to compare with.

**A pass that isn't one.** I got two:

- With `answers-01` and `answers-02` missing, the old runner ran 50 of 144, said "0 not matching", and ended with exit 0.
- `--case` and `--observer` ended with exit 0 and the same words as the whole set.

Now `run.py` holds the digest of `answers.jsonl`, which holds that of each document. A damaged set gives `SET ERROR` and exit 2. A part gives `NOT THE WHOLE SET` and exit 3, as in the frozen set. Two new tests of the runner cover both.

Thirteen bad evaluators (`tools/bad-evaluators.py`) got no pass from the old runner, and the eleven that I ran again got none from the new one: crash in the middle and after the last byte, exit 1, hanging with its output open and closed, output without end, one byte more, less or changed, standard error at once, output from a child after the end, a child that keeps the pipes, silence. The healthy one in the same wrapper passed. A path with blanks works; a missing program and a file that can't be run give `EXEC ERROR`. INFERENCE: a program that reads `answers.jsonl`, or finds its records elsewhere, can still deceive; the README says so.

**Six answers from the page alone** (`tools/hand.py`, frozen before I compared): `wide-add-work`, `both-deficits-one`, `get-15-14-hold`, `nested-12`, and as the two hardest `loop-1001` (97,948 / 10,992) and `all-edges` (6,366 / 1,223). All agree in result, paid pair, sample and deficits.

**The table of faults.** I planted all 17 of its faults, not five, and ran both sets. Each row holds. The fault at 100,000 gets past both sets; its separate test, half a gigabyte, gave the author's two digests again. Five faults of my own:

| Fault | Frozen set | Second set |
|---|---|---|
| more than 16 arguments in reverse | not seen | seen |
| site names cut to 16 letters | not seen | seen |
| tuple costs 1 more inside more than 8 others | not seen | seen |
| last of three or more rules never tried | seen | **not seen**: it has no rules |
| carry lost at digit 128 | not seen | **not seen** |

All are in the new README, also the three that get past this set.

**Size.** `get-12-11`, `get-12-12` and `tuple-12` stood there twice, the same programs with other names: one of each is gone. No fault of the table or of my own lost its last witness. The document of 65,537 fields took 262,000 bytes in four parts; the runner now makes it from `get-257-256` and checks its digest. The other documents are byte for byte the old ones; only file names lost the card numbers (`tools/names.json`). DOCUMENTS.sha256 repeated what the answers say, and is gone.

INFERENCE: some small cases catch nothing that others don't. The single lengths and tuples of 8 to 12 are inside `all-edges`, and a few sums at small sizes are covered by the frozen set. I kept them. They take about 1,000 bytes each, and show a fault in a record of 10,000 bytes rather than 10 million.

**The README** is new: one command, the four exits, what a pass means and doesn't, and in its first line that the frozen set decides. One reader who got only this README judged the reference (a pass) and an evaluator with a lost carry (`carry-67` differs) rightly, and said in their own words that the frozen set decides. They read two sentences twice, and missed how to see where a record differs. I mended these three afterwards.

## Checks of the patches

Each patch, applied to a fresh copy of the commit, gives exactly the tree I tested; both apply together. (a) adds six files and changes WRITE.md (one sentence) and `check_pages.py` (two lines). (b) only adds files.

| | Before | After, with both |
|---|---|---|
| `check_pages.py` | 85 as printed, 0 not | 93 as printed, 0 not |
| the 13 suites of `linux-quickstart.py` | 13 PASS | 13 PASS |
| frozen set, `run.py check` | dd8215b4… | the same |
| `check_pins.py` | INCOMPLETE | the same |
| `test_runner.py` | – | 12 tests, OK |

With three wrong numbers planted in the page, `check_pages.py` failed on them. `sum-4` and `equal-10` also give their results in the playground.

Lessons: a runner that finds its cases by looking what is there passes when they aren't; bind the count and the digests in the runner, and give a partial run an exit of its own.
New ideas: `linux-quickstart.py` could name the cause when a record passes 64 MB because operations are waiting, since WRITE.md's own first loop is of that kind; `answers.jsonl` could serve a small comparer for evaluators that write no records.
