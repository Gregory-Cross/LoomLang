# Review of the third text of E4

PROPOSED, reviewer evidence only; no approval, adoption or freeze is claimed. **Verdict: the 17 corrections are in, word for word, and none is wrong about a record. Two sentences beside them are false (F1, F2) and should be corrected before adoption. No sentence tested makes the two programs differ.** EDITION.md read: SHA-256 `3e851118f27f5c861a5d162786928e6d967cfd58ab4cb3739d995adc6bdc4b81`.

Scripts: `corrections.py`, `run_cases.py`, `steps.py`; output `corrections.out`, `run_cases.out`, `control.out`. INFERENCE · 68 smallest starts, observer `linked-exact`, through `e4.mjs` and `cases/evaluate.py`: 68 equal, 0 different. The names below are those of `run_cases.py`. Control: with the evaluator of the second text in place of `e4.mjs`, exactly `T10-v0-v5` and `T10-v5-v0` differ, so the comparison can fail.
Agreement shows what both programs do. It doesn't show that a sentence has one reading.

## 1. The 17 corrections

All 17: old text once in the second text, new text once in the third, old text gone (`corrections.out`). MEMBERS.md, `members/table.py`, `members.json` and `render.py` carry the same words.

| | Right? | Evidence (INFERENCE unless marked) |
|---|---|---|
| T1 | yes | `T1-*`: 1 for a payload that is not empty; 0 for a wrong tag or no case; 1 for a wrong tag one level down. Each time the depth of the last access |
| T2 | yes | `T2-chosen`: origin d.i, the inner analysis |
| T3 | yes | `T3-chain`: origin d.o, payment d.t |
| T4 | yes | `T4-*`: no `rule-selection` line at all three stops |
| T5 | yes, but see F2 | `T5-refused`: call, `rule-selection`, cut, projection |
| T6 | yes | `T6-unmatched`: no cut line |
| T7 | yes for a read and for `add`; incomplete, see C1 | `T7-shared-twice`: visits 1, 2, 3, 4. `T7-shared-sum`: `formed` 1 and 2 |
| T8 | yes | it decides F1 |
| T9 | **its third sentence is false**, see F1 | `T9-*`; SOURCE TUPLE.md:21 |
| T10, T11 | yes | `T10-*`: 0·5 has emission 0..0 and 0..0, size pass 0..0 and 0..2; 1·2 and 1·1 are read whole. For a product above 0, c ≥ max(a,b) |
| T12 | yes for digits; silent on headers, see M1 | argued row by row: digits outside a range are shifted out, lie below the digit that decides, or meet a header's zeros. C functions NOT RUN |
| B1 | yes | 112 files, 56 starts |
| B2 | yes | Git has 724fd4f1, on `main`; 724fd4f0 is no object |
| B3 | yes | agrees with E4-g and the new step 12 |
| B4 | yes | `steps.py`: only `matched-rule`, `ruled-call-refused`, `unmatched-after-division` have rules; 85 starts of and, or, xor is right |
| B5 | yes | SOURCE: all four files plant a failed reservation; `a1_release.py` tests the release |

## 2. Second to third text, beyond the 17

| Change | In CHANGES.md | Right? |
|---|---|---|
| BUILD-ORDER steps 3, 10 (starts with rules) and 12 (freeze) | yes, 1 and 2 | yes |
| CHANGED-SENTENCES 25, the end of the second scan of MUL | yes, 3 | yes, agrees with T10 |
| `a4_nat.c`, `a4_nat.h`, README, `check-c/` | yes, 4 | text yes; C NOT RUN |
| `rows.py`, `check_random.py`, `plant_faults.py`, `e4.mjs`, paths, `check_against_draft.py` left out | yes, 5 | yes. `e4.mjs` has one changed line and a comment |
| `checks.json`: 4 digests; `records/`: 2 files, both `mul-0-5-F` | yes | yes (`mul-5-0-F` has no whole record) |
| Links with one more `../`, in CHANGED-SENTENCES and DIVISION-PRICE | only as "paths fit the new folder" and "the links" | yes |
| First line of EDITION, title of README ("third") | not named; only in DIGESTS.txt | yes, harmless |

MEMBERS.md has no change beyond the 17. The 24 new digests of changed files in DIGESTS.txt are right.

**Does another sentence contradict T10, T11 or T12?** Searched: EDITION, MEMBERS, table.py/json, CHANGED-SENTENCES, BUILD-ORDER, DIVISION-PRICE, `a4_nat.h`, README. None still says that the emission of a zero product reads the whole widths. One sentence is strained (C2).

## 3. Sentences to correct

**False**

| | F1 | F2 |
|---|---|---|
| Place | CHANGED-SENTENCES, Scope (T9) | EDITION E4-e, after the table |
| Quote | "Every sentence of a page holds for a4-pair too, except where this list gives another one." | "In the projection, `stop` has only the cause." |
| Why | TUPLE.md:21 (CASE.md:27 takes it over) says that an equal tuple "returns that node's reference". The list has no entry for it; E4-c gives a new name. SHIFT.md:76 (small ends written out) and COMPARE.md:19 ("or a qualified identity proof") are missing too. The last review named them; the 17 don't have them | Since T5 the two sentences before it speak of "any stop" and of a refused call. A refusal has only `axis` (MEMBERS, `stop` in `projection`) |
| Reading A / B | reference of the first tuple / a new name | `{"cause":…}` / `{"axis":"work"}` |
| Smallest start | the entry returns `⟨⟩`, formed, with `e` in the pool (`T9-equal-to-pool`); also ⟨⟨5⟩,⟨5⟩⟩. For SHIFT: 5 shifted by 5 at W = 0, C = 6 | a call refused for work (`T5-refused`) |
| Both programs | `["formed",1]`; 1 and 2; expressions, not 1 and 4 | `{"axis":"work"}` |
| Severity | must. T8 saves the records, so no byte is open, but the page misleads | must, one word |
| PROPOSED | "Every sentence of a page holds for a4-pair too, except where this list gives another one or where [EDITION.md](../EDITION.md) says otherwise. Among the latter are TUPLE:21 and CASE:27 (an equal value gets a new name), SHIFT:76 (ends on a certified stop are always expressions) and COMPARE:19 (equal widths always show the digits)." | "In the projection, the `stop` of an interruption has only the cause, that of a refusal only the axis." |

**Two readings**

| | R1 |
|---|---|
| Quote | MEMBERS: "one `analysis-subject-cut` for each analysis whose subject is still being evaluated"; EDITION: "the open analyses" |
| Reading A | A stop at `commit` of the event that yields the subject comes while the analysis is open: one cut |
| Reading B | The subject is obtained and paid, so it is no longer being evaluated: no cut |
| Smallest start | `stop-commit-subject`: `case_of` over a read of the parameter, stop at `commit` of that read |
| Both programs | one cut (reading A). E3-e supports it ("Interrupt before normal drops or transfer", "remaining open subjects") but doesn't say it plainly |
| PROPOSED, add to MEMBERS | "An analysis is open from its `analysis-enter` to its `analysis-select`. So a stop at `commit` of the event that gives the subject still has its cut." |

**Missing**

| | Quote and gap | What the programs do | PROPOSED |
|---|---|---|---|
| M1 | EDITION, T12: "Each word that it reads holds a digit of a range of the same pass". SOURCE: `nat_mul` calls `m1_nat_width`, which takes the top word. For 0·2^32 that is word 1, and the emission has only 0..0. The comment in `a4_nat.c` calls this a header read; EDITION doesn't | no record differs; it matters for a judge of an image | add: "Working out a width or the zero mark from a stored word is a read of the header, not of a digit." |
| M2 | BUILD-ORDER: no step names the starts `bare-none`, `branch-payload` and `never-selected` | they use only `or` and `and` | add them to step 3 |

**Clumsy**

| | Quote | Case | PROPOSED |
|---|---|---|---|
| C1 | "a child that forms a value forms two, with two names" (T7) | `T7-shared-divmod`: six values are formed, the operands are `formed` 3 and 6. A shared `get`, wrong kind or call of a read is neither case: the names are equal (`v5`, `none`, `v3`) | "Each reach gives its own value under E4-c. So a read gives the same name twice, and an operation that forms its result gives two names." |
| C2 | "The ranges are those of the schedule that the price counts." | 0·5: γ = 14 pays two scans of 7, but the second ends at column 0. CHANGES.md remarks it | add: "A price can reserve steps that are not made, as in the second scan of a product with a zero factor." |
| C3 | E4-e: at `before-quote` "the event has no phase" | the line has `phase` `"HostStop"` and `fragments` `[]` | "no phase is reached" |
| C4 | E4-f: `cases/records/` has "one file for each start and observer" | 56 of the 267 starts | "for 56 of the starts, one file for each observer" |
| C5 | CHANGED-SENTENCES 20 "the line SizePass"; 21 "only a, b and a+b" | SizePass is a phase; `e4_price` has `route` too. Found by the last review, not among the 17, still there | "the phase SizePass"; "only a, b, a+b and the name of the row" |

**Tried and found to have one reading** (both programs agree with it): all three bitwise rows on (0,0), (1,1), (5,1), (0,5), (5,2), with "none if min(t,v) < c"; the order of ranges; `shr` 0 by 0 (one copy), 5 by 7 and 1 by 2 (far, no SizePass); `shl` of 0; division 0/1, 1/5, 5/7; `compare` with equal and unequal widths; the certified stop at W = 0 for C = 0, 1, 6, 40, 500, with `minimum`, `sufficient`, and point and interval joined at 0; the same stop refused normally at b = 2; ⟨0,x⟩ with no zero in the pool; the empty tuple in the pool but unused, used only in dead code, or only inside `builtin_pool`; `hold` in `get` (no PositionCheck); a stop at `commit` of an initializer (no `let-extension`).

## 4. NOT RUN

The C functions and their drivers; the reference evaluator; any compiled Loom program; the author's check scripts; the observer `ordinary`; random populations; the proof in DIVISION-PRICE. E3's text was read for the passages used here, not reviewed.
