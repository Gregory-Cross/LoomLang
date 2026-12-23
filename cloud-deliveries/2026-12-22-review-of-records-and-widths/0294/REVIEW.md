# 0294 · Review: whole records written from the pages alone

**Proposed verdict: PASS WITH NITS**, as what it says it is: a ledger of the logical facts, PARTIAL. It is not a set of expected records. Only A12 is that.

The author worked at base 7bae139e. The evaluator here is of 724fd4f1. All runs are mine, on the Linux build.

## Decisive facts (SOURCE: run, compare_facts.log)

- All 12 documents run, exit 0, both observers. The line counts are the evaluator's: 123 lines, 88 paid, 7 refused, 16 structural, 11 projections, 1 report.
- A12 equals the ordinary stream byte for byte, 282 bytes. That is the only claim of exact bytes.
- 11,198 settled values of the other eleven equal the evaluator's: amounts, balances, order, rows, prices, producers, visits, frames, digits, headers, holds, matcher tests, bindings, endings, printed results. 36 values the author left OPEN. 1,237 have no member in the record (helpers of the worksheet).
- 26 values differ. None is a price, a balance, an order of events, a result name or an ending.
- The linked-exact lines differ from the ordinary ones in the label and the two sample members alone. The author wrote only ordinary.

| Difference | How many | Whose |
|---|---|---|
| Activation 1 in the entry's event, the record has null | 11 | Silence S-2 |
| `ConstructionCheck` after a successful size pass | 3 | Silence S-10 |
| `PositionCheck` missing in the list of fragments | 2 | Silence S-12 |
| Second digit pass listed, the record shows two `natural-payload` rows | 3 | Silence S-12 |
| Symbolic deficit: operator text, row name, shape of the binding | 3 | Silence S-10; E3:53 says other things than the record holds |
| Origin of a rule variable: the call's ordinal, the record has the argument's | 2 | Silence at the author's base. PROGRAM-INPUT.md:128, newer, names `argument_paid_event` |
| Empty contributions of the wrong-kind Add and Sub (A02, lines 17 and 20) | 2 | The author's slip. The same record's headers have [1,2] |

One more, among the 1,237: for a bare none as a field A03 gives the subject's payment beside the origin (8 places). The record has the origin alone. PROGRAM-INPUT.md:132 settles this, added after the author's base.

## The silence is real, and larger than the author says

- The author speaks of about 270 private members. Over 1,163 start documents the evaluator writes 1,008 member paths with 215 different names. 259 paths are settled by a page, 125 by name only, 624 not at all (138 names). CENSUS.tsv.
- Pages outside the author's 22 files help little. BYTE-CASES and byte-cases.json settle the envelope of a stopped projection. E2 EDITION.md:114,120 names eleven more members. RULES-RECORDS.md and OBSERVATION.md give no key.
- For the rest the pages point to lines of program.ml. The pointers are right at commit dee02ea, which no page names. Today only REF 74 is right. It was so at the author's base too.
- SILENCES.md has 18 sentences and a table of the pointers. With them `writer.py` gives 2,090 whole streams, all equal byte for byte. The first full comparison was already equal: I looked nothing up in evaluator output. But I had read the writers in program.ml. Every member in S-1 to S-18 comes from there.

## What it can be used for

- As an independent desk check of prices, order, producers and endings, for the ordinary observer, of these 12 starts.
- The 12 documents are good starts for the reference suite: every priced row, all five structural lines.
- Not as expected bytes. Not as evidence for interruptions, linked-exact or the other 20 causes of a report.

## Corrections first (smallest repair)

1. In A02 lines 17 and 20 write contributions [1,2].
2. In the report say "215 names in 1,008 paths", or no number.
3. Put the section E3-h of SILENCES.md into EDITION.md, or a page it names, and replace the REF pointers. This is an owner or Claude A step. It changes no byte of any record.

## Findings beside the card

- SOURCE. At a hold stop Add says its route in `primitive`, Compare says `unreached`. A paid Compare has no `position_check`, all others have. Neither is on a page. See SILENCES.md, last section.
- PROPOSED. Keep writer.py (about 300 lines, no evaluator code) as a second oracle. It runs every E3 start in under a minute and covers rules, which the compiler refuses today. It would show a fault that evaluator and compiler share.
- PROPOSED. The blind test: give SILENCES.md, without the source, to the author and ask for the bytes of A01–A11. That proves the sentences readable, which I can't.
- PROPOSED. CENSUS.tsv counts how often each path occurs. Rows with a small count are the members that few starts test.

## Controls

plants.log. One wrong value gives one more DIFF. Four broken sentences (S-2, S-6, S-10, S-18) each fail. An evaluator with a planted fault (`failing_position` one too low) fails on A03 and A04 only. The other 14 sentences have no plant of their own; there each compared byte is the control.

## NOT RUN / NOT CHECKED

The author's scripts and their counts 1,891 and 842. NAME-SENSITIVITY.jsonl. 82 long development runs. Pre-entry reports in my writer: the evaluator's equal the 26 lines of byte-cases.json, and all 12 interruptions there agree (112 values, page_examples.log). The compiler. Failed storage and failed sends. That the census reached every path the source can write is INFERENCE from reading the writers.

## Run again

    python3 -B compare_facts.py EVALUATOR AUTHOR_FOLDER
    python3 -B writer.py REPOSITORY EVALUATOR AUTHOR_FOLDER [--all] [--plant N]
    python3 -B census.py REPOSITORY EVALUATOR AUTHOR_FOLDER PATHS.tsv ; python3 -B classify.py PATHS.tsv CENSUS.tsv
    python3 -B page_examples.py REPOSITORY EVALUATOR

## Addendum: the blind test was made

See `../blind-writer/README.md`. A reader without the source wrote the records from the pages and E3-h. Three sentences misled the reader (S-7, S-9 twice), a fourth place came up on more starts (S-4, against `/contract/68`). SILENCES.md has the corrected text. With it 7,850 streams with a record are equal byte for byte and none differs.
