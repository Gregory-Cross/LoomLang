# Edition 4 put together

| What | Verdict |
|---|---|
| **Patch 6** (one exit) | **PASS WITH NITS**. One nit is mended in patch 9 |
| **Patch 7** (set and words) | **PASS WITH NITS**. Patch 9 replaces its check by a fuller one |
| **Edition 4** | Complete on Linux as nine patches, PROPOSED. **Not ready for its freeze until the points below are done** |
| **Windows** | **NOT RUN**, nothing of it |

Start with [INSTALL.md](INSTALL.md), then [FREEZE.md](FREEZE.md), the check list for the day. [WORDS.md](WORDS.md) is the page for readers.

**Still open**
1. **Patches 8 and 9 need a reader who isn't me.** I wrote both.
2. **Windows:** the two image digests, the source gate and its number of open rows, and first of all `a1_offer.py`, `a1_rules.py`, `a1_jumps.py`, `test_a1_import.py`. Nobody has seen those four end with these patches.
3. **A yes for my sentences on how to judge a run** (part 2). They go beyond the five decisions and the two sentences of `1-must.patch`.
4. **The evaluator's limit of 8,000,000 digits for a remainder has no test,** and no start can reach it in reasonable time.
5. The gate still withholds every run of a4-pair until its table `E4-A4` is there, as intended. `freeze.py` knows only edition 3; FREEZE.md does without it.

Statements are INFERENCE from my own runs on Linux (OCaml 4.14.1, gcc), unless marked.

## 1. Patches 6 and 7, read line by line

**Patch 6.** Every limit now sets the "resource" ending and not the "fault" ending. A real fault still wins, so it still ends with exit 2. Editions 1 to 3 keep their code by the macro. I found no limit of an edition 4 build that still ends with 2, apart from counters that would have to reach 2^64.
- Nit, mended: `resource_name` in `a1_compare.py` accepted a message with a foreign line in the middle. I saw it accept one, and refuse it after the change.
- Nit, mended: nothing asked it about a visit number with a 0 in it.

**Patch 7.** Its sentence about the 8,000,000 digits is right. Nit: an entry missing from `SHA256SUMS` passed. The runner now holds all files against each other.

## 2. The page

All patches of its review are in, then the five decisions. No mark PROPOSED and no question is left. All examples were worked out again, and two were added: 1 ÷ 2 costs [45,5], 13 `and` 6 costs [34,3]. DIVISION now has the schedule of the short division and the proof of which constructions occur.

One reported error is none: `git show c1f40aeb...` does print the input page, since that is Git's name for its bytes. Three readers took it for a commit, so the page now says what it is.

**Sentences of mine that decide how a run is judged.** They say what runner and comparers already do, but they are rules:
- A run that breaks off without a word is incomplete, as one that names its limit. This replaces a sentence of edition 3.
- A last line that was cut off counts as part of no record. The lines before it are compared.
- A run that stops at its bound on open calls is judged by edition 3's rule, and its lines before that must be right too.
- An exit 2 without a line, because storage ran out, is incomplete even where a refusal is expected. The runner can't see this, and its README says so.
- Where an older page under `docs/spec/evaluator/` differs, edition 4 holds.

A blind reader asked for most of these. **Nobody has read the page blind after they went in.**

## 3. The short division

The remainder takes a digits, the quotient one digit 0, the pair three cells: a+4 = R steps, in the evaluator and in the C text. So w = a+b+2(a+4)+8p, which is a+4 less than before.

For all 4,096 pairs of widths up to 64, evaluator, C text and the reviewer's evaluator agree: 2,016 short divisions paid to the last unit and refused one below, 2,080 ranges from max(5, a−b+4).

**A place that nobody had named:** `plan_runs.py` has its own price of a short division. It is changed too. The Lean text of edition 4 is on other branches and not part of this.

## 4. The test set

**552 documents, 710 keys, 176 in the small set.** No smaller choice shows all keys (exact solver).

| Condition | Done |
|---|---|
| the choices settled | yes. 17 documents got a new grant from the lower price |
| gap03 | has [3,0]. **Two more had the same fault:** `shows-screen-initializer` and `shows-screen-dead` ran out of work at the entry |
| both observers | 1,104 runs match, also under fresh names and with the probe image |
| claims and citations | each has a section of the page and a fact taken from its record by a script, no quotes. The evaluator's words fit the claim of every document refused for one reason |
| the runner | names a missing, an extra and a changed document and runs nothing; 31 tests |
| answers worked out from the page first | 48 documents by a reader who had only the pages: **48 right, 441 fields** |

New documents: 20 of dot/0485, 24 of mine, for the reader's rules and for places that planted faults showed. The expected records come from the writer that was made from the page alone, with the new prices.

## 5. Everything together

| What | Result |
|---|---|
| set of edition 4, evaluator | 1,104 of 1,104 |
| the same, compiled, both build modes | 2,208 runs: 1,856 match, 76 only reported, 252 refused as due, 12 no image, 12 incomplete, **0 different** |
| the reviewer's evaluator against ours | 23,000 drawn starts, 46,000 runs, **0 different**. The evaluator with the old price differs in 122 of 7,000 |
| 2,080 drawn programs, compiled against evaluated | 10,400 runs with refusals and stops from outside, **0 different** |
| edition 3's set, evaluator | PASS in all four forms; the 13 older suites equal |
| edition 3's set, compiled | 421 of 434 run, none differs, 13 can't run, as before |
| 2,423 starts that main keeps, main's evaluator against ours | 4,840 runs equal, 6 slower than 4 s and not judged |
| edition 3's folder | no byte changed |

The reviewer's evaluator crashed on one kind of start, a near right shift with little work left. I mended that line; it was no wrong answer. The quick tests pass on the commits of patches 8 and 9 alone, and the longer ones on the tree ([results/](results)). The runtime hasn't changed since the long and the drawn runs; only tests and pages have.

## 6. Fifteen planted faults

I had already read the fifteen of the last reviewer in the report on patches 6 and 7. So a subagent chose them, which had seen no list, but had read the test set and looked for its gaps.

**Before: 7 of the 13 that could be planted as written were noticed. Now 14 of 15** ([results/faults.txt](results/faults.txt)). The open one is point 4 above. What was added for it: documents for a dividend one to three digits wider, a shift after more than 2^34 work, an analysis in the else of a rule; rows and tests for planner, comparers and gate; `a4_descriptor.py`, which works out the descriptor's formulas.

## NOT RUN

- Windows, the pinned compiler, the launcher, `check_pins.py`, the source gate, wine, lack of storage.
- The earlier banks of 816 and 207 changed programs against the new small set. It was chosen by keys alone, so it may notice fewer of them than the old one.
- The two optional patches of the first author on top of patch 9.

Lessons: a test document that is meant to be admitted can stop long before the thing it is for and still pass; so check for each one that its run reaches the event it names (`gap03` and two others).
New ideas: (1) let the set's builder refuse a document whose run never reaches its operation (tests); (2) derive each document's claim from its record by script in edition 3's set too (tests); (3) ask of each sentence on incomplete runs whether runner and comparers do the same, before a freeze (pages); (4) hold every descriptor's formulas against the paid prices, as `a4_descriptor.py` does (editions).
