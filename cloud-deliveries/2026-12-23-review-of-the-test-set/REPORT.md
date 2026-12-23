# Review of the test set for the freeze of edition 3

**RETURN.** The expected records are right, but the set lets too much through and its runner doesn't hold the page. The corrections are a patch, sealed again: `patch/set.patch`.

The exact faults (SOURCE, run):
1. **A breach of the decided rule for names passes.** If only formed *cases* share the name of an equal value, so that a formed none is `["builtin","none"]`, the runner says PASS. I planted this fault a second time myself, with the same result.
2. **Of our forty blind faults the set misses 11.** Over all parts we planted 405 faults, many of them aimed at suspected gaps. The set misses 195.
3. **Most refusals have no document.** Of 99 checks and answers that we dropped or changed one at a time in the evaluator, 94 pass. No wrong acceptance was found in today's programs.
4. **The runner doesn't hold page, descriptor and set together.** With one sentence more in EDITION.md it says PASS. It also says PASS to a program that answers from the set's own stored records.

With the patch the set has 288 documents. It sees all but 12 of the 195 missed faults, and the runner notices a change in the page or the descriptor.

**Still open**
1. **Owner: the page and the descriptor still state the old rule for names.** Four sentences of E3-c are overturned and eight more need other words; `6-sentences/FINDINGS.md` lists them. Contract 42, 44 and 50 in the descriptor say the old rule too, and the page binds the descriptor by digest. Either the descriptor changes with its digest, or the page says that the decision goes before it.
2. **Seal again after the page's last change.** The patch is sealed for the page and descriptor of commit 3240bc1. Until it is sealed again, the runner refuses any other page.
3. **The page doesn't name many members that the digests bind**, among them `width_evidence`, `order_witness` and `child_sites`. A stranger can't reach these records from the page alone. PROPOSED: a table of the members of a private event in E3-e.
4. **The patch has had no independent review.**
5. **Compiled programs:** 26 documents are NOT RUN, 25 for rules and one for its depth. Four refusals by their reader don't name the byte that PROGRAM-INPUT.md fixes.
6. **Twelve planted faults stay unseen**, all on refusals (part 2). One needs a document of about 2.4 MB.

## 1. The expected records

A program written from the page (`1-records/desk.py`) gave all 326 answers: 163 documents, two observers.
- **324 are equal**, with exit and record digest. No expected record contradicts the page.
- **The other two are one document**, `cut-of-work-in-sub-smaller`. The amounts agree. The record writes the one possible width as an interval from 1 to 1, the page as {1}. The page is silent on the notation, so the record can stay. PROPOSED: one sentence in E3-e.
- **The chosen thirty** (first 30 by SHA-256 of `review|` and the name): 58 of 60 answers were equal at once. The last two differed only in four member names that the page doesn't give.
- **Eight of the thirty were worked through by hand**, not all thirty; the program did the rest.

**Limit.** The reader of this part read about 1,900 lines of the evaluator's source, more than I had allowed, while looking for the lines that the page cites. Endings, prices, balances, names, results and samples had been frozen from the page before that (`FREEZE1.txt`) and agree. The *shape* of private events is therefore not independently confirmed.

Two file names were wrong and are changed in the patch: `report-an-empty-rule-list` gives 2 grounds and no report, and `two-grounds-a-repeated-branch-of-no-choice` gives 3.

## 2. The endings

Every kind of ending has a document. Many places and reasons had none:

| | The author's set | Added in the patch |
|---|---|---|
| Causes of a report that stand in no report | 5: `duplicate-choice-declaration`, `root-case-number-out-of-range`, `undeclared-analysis-choice`, `branch-number-out-of-range`, `empty-rule-definition` | all 5 |
| Loci that stand in no report | `builtin`, `definition` | both |
| Cuts, by row and axis | 9 of 33 places | 10 cuts |
| Stops, by kind of event and boundary | 9 of 33 | the other 24 |
| A stop that is never reached | none | one |
| Single document errors | 41 of our 315 | the ones that matter, see `2-endings/proposed.jsonl` |

Reasons that still have no document: `null` for a list or an object, `true` as a value, a missing `declarations`, an else of the wrong form, a plain definition with one parameter name twice, no handle offered, a `prim` with one operand, an unknown definition in a stop, a byte beyond the range of UTF-8, `truth` declared again, and the bound on reserved labels.

## 3. The runner

We ran 54 attacks and controls. 23 attacks passed the author's runner unnamed and are now noticed or harmless. The gravest, besides the page:
- `integration/child.c` is compiled into every program but isn't in the digest of the tree.
- A stale `.pyc`, or a file directly in `compiler/m2`, runs although no digest covers it.
- `seal.py` writes the seal before it checks the set.

The new mode `renamed` gives each document fresh names, and a table of the stored answers then fails. PROPOSED: the freeze asks for both runs and records the SHA-256 of `run.py`, which binds everything that judges.

What no runner prevents: a table that ignores the names, a program that calls another, and someone who changes the runner or seals again.

## 4. Forty faults

22 in the evaluator and 18 in compiled programs, frozen before the author's lists were opened. The set sees 29. By our reading 20 of the forty were already in the author's 757 faults, and all 20 are seen. Of the 20 new ones it misses 11 (INFERENCE: the set fits the faults it was built from).

Each missed one has a small document in `4-faults/new-documents/`, not proved to be the smallest: `S` for Add at width two, `S` for Sub at a=b+2, order of pending frames, screen at a partly variable head, payment in an else, overlong UTF-8, two-word numbers compared from the low word, visit in an origin, `bound_at_prefix` after a call, stop after commit in a subject, and the definition in a selection.

## 5. The known gaps

| Gap | Before | Closed by |
|---|---|---|
| A value twice in one tuple | open for formed values | `one-formed-value-twice-in-a-tuple-a-case-and-a-call` |
| A branch variable holds its value | open in compiled programs | `branch-variables-outlive-their-subjects` |
| A field held after its tuple is gone | open | `a-tuple-dies-with-the-get-or-length-that-takes-it` |
| length and get on a dying tuple | only get inside was seen | the same document |
| A head that fails late | third position seen by one document; fourth position and failing at depth open | `four-heads-fail-and-a-self-call-starts-at-the-first-again` |
| Restart after a jump | seen already | the same document adds a case with more rules |

**Of the 145 starts of dot/0333 the set needs one:** R01-C, a ruled call stopped after its Commit. Without the new document on four heads it would need three (R01-C, R08-N and R11-N).

## 6. The sentences

- **28 sentences with a test:** each has at least one named document that fails when the sentence is broken. In 17 rows some named documents don't notice, or a claim has no named test.
- **12 without a test:** ten reasons are right. Of all 167 such reasons 13 are wrong.
- **`canonical-is-K0` and `hash-is-H0`** stood in 20 rows, but the decided rule refuses them, so they test one sentence only.
- **The tool** kept quiet when a sentence was deleted or the head row of a table changed. Both now count. It still doesn't notice changed link targets.

The patch replaces 52 rows and names a sentence for every new document. I chose those sentences by reading, not by a fault for each.

## 7. Size and README

- **The documents can be read:** in the author's set they are short, about 620 bytes in the middle. The patch adds 125, so reading takes longer. I took that price because each short document tests one thing.
- **The records can't be read whole.**
- **With the old README a stranger couldn't judge their evaluator.** It didn't say how the program is called, and right refusals in other words failed.
- **The new README says it**, and `--own-words` shows such refusals for a person to judge. Such a run never ends with PASS.

## 8. The patch

Apply it on commit 6f4992a from the root of the repository: `git apply set.patch`. The set then belongs in `compiler/m2/editions/E3/tests`; elsewhere it can't pass, since it looks for the page one folder up.

- Seal: `89b39d92055423bac30f7b97cfe3fab91d958fec035961e5b6f513c55bd0b074`
- SHA-256 of `run.py`: `320e0f7f3e9db73535f837661a4ad41941a7ad44198ab36a58420a16cacec55e`

| Check on the patched set | Outcome |
|---|---|
| Reference evaluator, decided names and today's, plain and renamed | 4 times PASS, 288 documents |
| Compiled programs, decided names, plain | 262 ran, 0 failed, 26 NOT RUN |
| Compiled, renamed and today's names, one document earlier (287) | 261 ran, 0 failed, 26 NOT RUN |
| Program written from the page | 574 of 576 answers equal; the other two are the notation of part 1 |
| The runner's own tests | 83 cases, 0 wrong |
| The 168 missed evaluator faults, compared directly with the unchanged evaluator | 156 seen |
| The 27 missed compiled faults, met by the runner | all seen |
| 16 of the 168 by a rule, again with the author's documents only | all 16 missed |

The new records come from the evaluator with the author's trial edits for the decided names. The program written from the page agrees with them.

**NOT RUN:** the pinned Windows build, rules in compiled programs, the image's own framing, faults under today's names, a timed human reading, and the author's 757 faults on the patched set. All 163 of the author's documents stay in with unchanged bytes.

## Files

`EXPECTED.md` was written before the author's checks were opened. Each part has a folder with FINDINGS.md and its scripts. `patch/` has the patch, the script that made it (`make_set.py`), the missed faults and what sees each one.

Lessons: a fault that breaks two things at once hides a gap, as the author's fault on tuples and cases did; and faults chosen by someone who hasn't seen the set show more than a long list does.
New ideas: (PROPOSED) generate the documents for cuts and stops from the table of rows and boundaries; keep in each sentence row the fault that proves its test; let a second evaluator written from the page, such as `1-records/desk.py`, check every new record.
