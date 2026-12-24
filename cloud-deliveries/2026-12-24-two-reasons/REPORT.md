# Two reasons to end at one event

**Edition 4's set had the same gap as edition 3's, and wider. It can be closed before the freeze by one more patch, which changes no older line.** The page names a winner for every pair inside the language. One sentence about a limit of compiled programs is contradicted by the contract and should be settled before the freeze.

## Verdicts

| | Part | Verdict |
|---|---|---|
| 1, 2 | The page | Two tables, made separately, agree on every winner inside the language. One real contradiction, on `stack guard`. Two winners follow only by putting sentences together |
| 3 | Starts by hand | 515, each pair with its neighbours, both observers |
| 4 | Do the programs keep the page? | **Yes, no difference anywhere.** Evaluator 1,030 of 1,030 runs, byte for byte. Compiled 1,916 of 1,916 that have an image. Lean 515 of 515 |
| 5 | The present 843 | 7 documents have a planned stop at an event that lacks something. **None has a stop at `commit` with too little work** |
| 6 | The addition | 52 documents, each with a key and a slip that only it notices |
| 7 | Edition 3 | one start for the second set, `commit-lacks-work-local`, with its planted fault |
| 8 | The series | a ninth patch. It fits the series of `last-lines-four` and that of `guard-exit` as they stand |

## Still open

1. **The owner: the order at `stack guard`** (sentence 1 below), and whether sentences 2 to 4 go in. None is in the patch. Each changes the page's digest, so `seal.py` must run after it.
2. **Windows and the pinned compiler: NOT RUN**, nor these that INSTALL names: `check_pins.py`, the probe image and its 13 suites, the source gate, `test_a1_import.py`, `older.py`, `gate_trial.py`, the long starts, the rows with a plan.
3. **Three of the 52 have no compiled image** (`meets-ruled-call-…-no-rule`): the compiler doesn't yet support a definition by rules that may not match. Three older documents stand in the list for the same reason.
4. **My own lines want a reader:** `set/w_meetings.py`, `set/gap.py`, and the changed lines of INSTALL and DAY (`tools/pages.py` has each as an old and a new text).
5. Main has moved by two commits, Lean text and front page. All nine patches still apply there; the checks were run on 8ba9ad83.

## The doubtful sentences

All PROPOSED. No price, answer or record changes. In full, with starts and both readings: [03-doubts.md](03-doubts.md).

1. **E4-e, "For any other limit no order is fixed."** Contract 114, which edition 4 keeps, fixes one: work, then an ordered stop, then the bound on open calls. Our compiled programs follow the contract, and three documents of the set show it. Before that sentence: *"The bound on open calls comes after a refusal of that call and after a stop ordered before its quote or at its `hold`, and before its Commit. `memory guard` doesn't come before a stop ordered at `hold` of the same event."*
2. **E4-e, "If the event is refused before the chosen `hold` or `commit` …"** says nothing of `before-quote`. After it: *"A stop before the quote comes before every refusal of its event, the certified one too."*
3. **E4-e, row `commit`:** *"The run ends here, also if this was its last event or a call that no rule fits: the projection has the cause, and neither `result` nor `failure`."* Today only E3-e says so.
4. **MEMBERS, `after`:** *"of the schedule; `hold` for a stop of the build."*

`guard-exit` changes other sentences of E4-e, so these fit beside it.

## The missing starts

SOURCE: [have-before.txt](results/have-before.txt), from runs and not from names. What the 843 have: a stop before the quote without work at one read; at `hold` without work at one `mul` and one `divmod.zero`, without construction at `add`, `sub` and `tuple`; at `commit` without construction at one `mul`. For a planned stop at a call that no rule fits: nothing.

**The addition.** A run ends once and a start plans one stop, so no document can show two of these pairs. I took thirteen kinds of event, the places where our evaluator or runtime has a check of its own. Each has its pairs, 58 in all, less the six that the seven documents show. A single start for each pair, whatever the kind, would be fewer, but a slip in one kind would pass again.

| Evidence | Result |
|---|---|
| Records of the 52 | the reference evaluator and both programs that were written from the page alone say the same bytes |
| 52 slips, one for each key, in the page-made evaluator `ev4` ([slips.txt](results/slips.txt)) | the old set misses all 52; exactly one new document notices each |
| Four of these exchanges in the reference evaluator itself ([plants.txt](results/plants.txt)) | new documents notice all four; one of the four passes the whole old set, the other three each fail one or two old documents |
| The slip of `runtime-sentences` in compiled programs of edition 4 ([compiled.txt](results/compiled.txt)) | **all 843 older documents miss it, 13 new ones notice it** |

The slips ran against the documents that plan a stop, since they touch nothing else.

## The patch

[series/9-two-reasons.patch](series/9-two-reasons.patch), with [INSTALL.md](INSTALL.md) and [DAY.md](DAY.md) for the series of `last-lines-four`. If the owner says yes to `guard-exit`: [INSTALL-guard-exit.md](INSTALL-guard-exit.md) and [DAY-guard-exit.md](DAY-guard-exit.md). A patch more costs one step and one line in the table. Folded in, four patches and six rows of names would change, for each of the two series.

| What changes | From | To |
|---|---|---|
| documents, small set, keys | 843, 457, 1002 | 895, 509, 1054 |
| runs of the set by an evaluator | 1,686 | 1,790 |
| `a4_set.py`: match, no image | 2,492, 12 | 2,688, 24 |
| `e3_gaps.py --evaluator`: starts, cases | 117, 470 | 118, 474 |
| `compiler/m2/editions` after the last step | `07edb0d` | `7ed8c98` (`guard-exit`: `7953676`, `ee146c2`) |
| `tests/SHA256SUMS` | – | `0a681d84…` |

The page, MEMBERS, descriptor, evaluator, runtime and the pins of the Lean text stay as they are. FREEZE.md needs no change: its script fills in the number of documents and the digest.

**Checks on the result**, all passed ([checks.txt](results/checks.txt), [lean.txt](results/lean.txt)): every test of the nine steps; the set plain and renamed; edition 3's set plain and renamed; the texts; edition 3's second set; the 13 suites of the regular evaluator; `a4_ends`, `a4_storage` and `a4_limit` on the evaluator; the 23 kept tests that build images; all of section 5, the Lean text, with Lean 4.34.0. On `guard-exit` with the ninth patch: the set, `a4_set`, `e3_gaps`, `broken_off_test`. **Both install pages rehearsed** in PowerShell 7.4.6 on Linux with `core.autocrlf=true` ([rehearsal.txt](results/rehearsal.txt)): nine times `committed`, all names as in the table. Not on PowerShell 5.1.

## How it was done, and what went wrong

- The first table and the 515 records were pushed before I opened evaluator, runtime or set. "By hand" means: prices worked out by hand, records written by a small program made from the page ([hand.py](tools/hand.py)). Two of my 39 prices were wrong and the program right (`compare` of unequal widths, `shr` near); I worked both out again.
- My table missed contract 114. The second reader found it.
- `a1_rules` and `a1_hand` first failed because the MinGW compiler was missing here; with it both pass.
- My first rehearsal ran in this clone in place of the scratch one and made three commits here. I took them back before anything was pushed. The cause: `rehearse.py` goes on when it can't enter the clone.
- The 65 starts of dot/0645 weren't needed: the 515 have their own neighbours.

Lessons: ask of each planned stop what the event would have done without it; the set had a stop at `commit` for every row, and by the names nothing was missing.
New ideas: PROPOSED (1) `tools/have.py` as a kept check on every later set: it lists pairs of reasons from runs; (2) `rehearse.py` stops if it can't enter its clone, else it installs into whatever folder it stands in; (3) the compiler's support for rules that may not match would open six documents of the set to compiled programs.
