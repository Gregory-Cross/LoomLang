PASS WITH NITS

Both Lean programs prove what PAGE.md says. No fault was found in the Lean files. Four sentences of PAGE.md should change (`PAGE.patch`). The primary signs the verdict; this is the evidence.
Labels: SOURCE = seen in a file or a log here; INFERENCE = argued; PROPOSED = for a decision.

## Findings, most severe first
1. **PAGE.md:37, "So the cost grows like m·(log m + log S)" is false as a rate.** SOURCE (own price code, `runs.py`): with m = 2001 and S = 2^3000 the work is 24,445,442 if the large field comes first and 373,442 if it comes last. The bound is 30,491,330. Only "at most" is proved. REPORT.md says "of the order" too.
2. **PAGE.md:25 and :37 give `none` and a price for every other input, but Loom refuses some of them before a run.** SOURCE (`runs.log`, last lines): a marked value `colour.1` that the program doesn't declare, or `option.5`, is refused by the evaluator before entry. The Lean run is defined without that check (`Program.enters`), and `not_a_number`, `not_a_tuple` and `not_all_numbers` have no hypothesis about it. True in Lean, but there is no such run in Loom. The page doesn't say it. STATEMENTS.md and REPORT.md don't either. For naturals and tuples of naturals the check always passes (`enters` in both files).
3. **PAGE.md:19 writes two tests where the program makes one three-way comparison.** SOURCE: Parity.lean:19-23. A reader who counts prices from the page gets another number.
4. **PAGE.md:16, "one unit less, in either kind".** At a price (6, 0) there is no unit of construction to take. Lean has the hypothesis 0 < p.C.

## 7 · Do the statements agree?
SOURCE. `OWN-WORDS.md` was written before any Lean file was opened. Page beside Lean:
| Page | Lean |
|---|---|
| the common form | `Returns` (General.lean): for every k existence, uniqueness, both sides |
| n mod 2 at F(n) | `Parity.whole`, `fullPrice_sum`, `construction_closed` |
| not a number | `Parity.not_a_number` |
| the sum, exact recursion, bound | `TupleSum.correct`, `goPrice`, `price_bound` |
| a field that is no number; no tuple | `not_all_numbers`, `not_a_tuple` |

I went down through Returns, Price, Runs, Ends, Reach, step, pay, plan, the quotes, Value and Program. There is nothing below them but Lean's own naturals, lists and strings.
- Vacuity: none. Existence is inside `Returns`; `run_exactly_one` has no hypothesis. The hypotheses "no natural", "no tuple", "some field no natural" and n ≥ 2 can all be met, and were run.
- The grant is the whole budget; the entry's (1,0) is inside F and the tuple price.
- No interruption: built into `Returns` as the schedule `none`. The page says it only in its last section.
- If the grant is short in both kinds, Lean and page say only that the named kind is short. That is honest.
- The price of the tuple sum is written with the functions of the price table. So "exact" means exact for this table (see 10).
- The program terms carry fixed names of sites and definitions. No statement speaks of names.

## 8 · Build and trust
SOURCE. Lean 4.34.0 from the release archive (SHA-256 below). Everything builds with 0 warnings.
- `checks/Trust.lean` is my own walk through every constant that a statement or proof uses, down to Lean's library. 79 theorems of Proved: 8 rest on no axiom, 11 on propext, 9 also on Quot.sound, 51 on those and Classical.choice. None on another. In the 19 modules concerned there is no axiom, `implemented_by`, `extern`, `csimp`, `unsafe` or opaque constant (`trust.log`). The author counts 97 because internal names are included.
- `partial` occurs in Decode.lean and Main.lean only, which no theorem here imports.
- Lean's `leanchecker` replayed the Proved files, and with `--fresh` everything down to Lean's core: passed.
- Seen to fail: `plant.lean` has a `sorry`, a `native_decide`, an axiom, an opaque constant, `implemented_by`, `extern`, `csimp` and `unsafe`; all are reported (`trust-plant.log`). A false theorem slipped in without the kernel (`unchecked.lean`) passes Trust.lean and is refused by `leanchecker`. So one needs both.

## 9 · Is it the program that runs?
SOURCE. `Dump.lean` writes the Lean terms as text; `same_program.py` turns the documents into the same text by the rules of PROGRAM-INPUT.md. Both programs are equal, sites included. 60 of 60 planted edits of the documents and one wrong Lean term are noticed.
Runs on the reference evaluator (built with OCaml 4.14.1, so not the recorded image), 246 inputs, 2,166 runs, 0 differences:
| Grant | Runs | Outcome |
|---|---:|---|
| exact price | 246 | returned; answer, both prices and nothing left, as computed here |
| more | 492 | returned, the same price, the rest left |
| one work less | 246 | cut for work |
| one construction less | 230 | cut for construction |
| other, below the price | 952 | cut: 386 for work, 566 for construction, always a kind that is short |

Inputs: 103 naturals (0 to 39, powers of two and neighbours to 4097, 5000), 120 tuples of naturals (lengths 0, 1, to 1000; zeros; entries to 2^400), 23 inputs outside the domain. 16 of these have a price without construction, hence 230. The prices of parity were computed from the page's closed form, those of the sum from the table in EDITION.md. The page's bound held on all 120. Three planted errors of one unit or one answer were noticed (`runs-plant.log`).
Not reachable: undeclared or out-of-range marked values (finding 2). A natural of 100 binary digits is only seen being cut: its price is about 3·10^32.

## 10 · Changes that should break a proof
SOURCE: `changes.log`, 17 changes and a control. Eleven were meant to break, and did:
| Change | Breaks first at |
|---|---|
| sum costs 3p, not 4p | TupleSum `nextPrice_le` only |
| difference constructs one digit more | Width `quote_range` |
| entry costs 2 | General `price_work_pos` |
| bits(0) = 0 | Width `bits_pos` |
| case outside the choice goes to else | Total `move_smaller` |
| less and greater exchanged | Parity `computes`, TupleSum `go_computes` |
| an event needs more than its work left | Allowance `step_down_go` |
| parity: base case 0 for 1; compare(1, n) | Parity `computes` |
| sum: t[i] + s; start with 1 | `go_computes`; `any_tuple` |

**What a reader may think is covered and isn't.**
- The price table. With 3p for 4p `TupleSum.correct` still holds, since its price is written with the table; only the readable bound breaks. The Lean text without Proved builds as before. Only `compare.py` and the evaluator see it.
- Names. Another site name breaks nothing. Another name of the definition, or one name for two sites, breaks only the `variant_right` lemmas of the wrong versions. The comparison with the document sees it.
- Visit numbers. Counting from 2 breaks nothing at all.
- Which kind is named when both are short. The change breaks proof steps in Allowance, but no statement here fixes it.

## 11 · General.lean and the text
`lean-text.patch` is one patch against reference/lean/E3 of e907dbfa. SOURCE (`text-checks.log`): it applies with `git apply`; quotes and pins pass; `build.py --fresh` passes with no warning, 1174 theorems, three axioms; `compare.py` has 0 differences on 132 documents, also with the evaluator; `faults.py` 24 of 24 noticed.
| File | What it gets |
|---|---|
| Width | `bits_double` |
| Total | `runFor`, `runFor_ends` |
| Refused | `total_append_le` (it also replaces an inner proof there), `cut_iff_short`, `cut_step_axis`, `cut_axis`, `price_work_pos`; `Behaves`, `behaves_of_price`, `behaves_of_finished`, `Behaves.price`, `.unique`, `.one_work_less`, `.one_construction_less` |
| Rules | `Returns`, `returns_of_price`, `Returns.unique`, `program_returns_whole`, `program_fails_whole`, `returns_of_computed`, `not_returns_of_cut` |
| THEOREMS, README, Audit | one entry, one table row and a paragraph; one line; three names |

- PROPOSED change of shape: `Behaves P σ x e p` is `Returns` for any end e and any schedule. `Returns P x v p` is short for it. So a program that fails, as Search does on a number, gets the full statement too. `Returns` unfolds to the same formula as before.
- No SOURCE marks were needed: no lemma restates a sentence of the pages.
- Left out: `sumFrom1`, `sumFrom1_le`, `sum_bits` (plain arithmetic that only the parity price uses), `compareQuote_cons` (one line), `returns_of_runFor` (now `behaves_of_finished`).
- The Proved files: only General.lean changes. It keeps the four left-out lemmas and loses the rest (`proved-general.patch`, for f37773e8, after the other patch). Parity, TupleSum, both Wrong files and Examples build byte for byte as they are, with 0 warnings; Trust.lean and `leanchecker` pass. The author's Audit.lean prints axioms of `returns_of_runFor`; that line must go. The author's check.py takes the text at e907dbfa and plants two faults in lemmas that move, so it needs the new commit and the new places.

## 12 · Beside the authors' words
Opened after my draft verdict. The reviews 0348, 0353 and 0354 are about three other checkers, not about these two programs. So nobody but the author had checked this page before.
- I agree with STATEMENTS.md on the reading of the frozen statements, and its example ⟨7⟩ at (128, 10) ran so.
- I differ in "nothing is left open on any input" (STATEMENTS.md) and "on every other input" (REPORT.md): finding 2. And in "of the order": finding 1.
- The author's 456 runs have no input outside the domain. Mine have 23.
- STATEMENTS.md puts `cut_iff_short` and `price_work_pos` into Allowance. I put them beside `cut_axis` in Refused, so that the whole statement stands in one place. Either works.

## NOT RUN
The author's check.py, evaluate.py and Audit.lean. An independent kernel in another language. The recorded Windows image of the evaluator. The linked-exact observer in my own runs. Interruption schedules. Naturals above 5000 run to their end. `proved-general.patch` together with the author's check.py.

## To repeat
~~~
python3 -B reference/lean/E3/checks/build_reference.py OUT          the evaluator OUT/evaluator
copy reference/lean/E3 to W, lean/Proved into W; add to W/lakefile.toml:
  [[lean_lib]]  name = "Proved"  globs = ["Proved.+"]
cd W; lake build LoomE3 e3run Proved
lake env lean --run Trust.lean Proved.General Proved.Parity Proved.TupleSum Proved.ParityWrong Proved.TupleSumWrong Proved.Examples
lake env leanchecker Proved.General Proved.Parity Proved.TupleSum Proved.ParityWrong Proved.TupleSumWrong Proved.Examples
lake env lean --run Dump.lean wrong > dump.txt; python3 -I same_program.py dump.txt documents.jsonl
python3 -I runs.py OUT/evaluator documents.jsonl [plant]
python3 -I changes.py W EMPTY_FOLDER
~~~
Inputs: f37773e8 and e907dbfa. Lean archive caaa98356098c85dc0fcbbd28e1ec66f39eb6551829972b752ff20e1286b646b. documents.jsonl 92daf7248933f989f075fd94116f78bc016d153429bf68c3b4f0c458bae08e24.
lean-text.patch 5a1eedb58151f125c2fa84cb8d990fbe1513841810152b17a031ea320fbd2258
proved-general.patch 72b5865dbbbe87925b5f7b535c8826bb96a642d99beea43bba8a884188403d50
PAGE.patch bf60c706f9218826849b73f3426c3b73b6fdc80c8d45823acd7a3db3adc07782
OWN-WORDS.md ddb4534506a170f5e9ab635cb16518663638e7a1adc4f48acd0f3f4835e95806

Written 2026-12-23T11:22:41Z
