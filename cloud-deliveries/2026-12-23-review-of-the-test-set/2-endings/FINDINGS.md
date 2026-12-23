# Part 2 · Endings, refusals, stops and document errors

Question: which ending, refusal, stop or document error has no document in the set?

**Verdict.** SOURCE · No wrong acceptance today: on my 526 starts the decided evaluator does what the page asks, and the compiled side gives the same endings and records on all it can run. But the set would not notice if a program lost most of these checks. Of 99 faults planted in the evaluator, one at a time, the set passes 94. Of 7 planted in the compiled side it reports none. 75 small proposed documents see 77 of the 94 and all 7. 50 of them should go in before the freeze.

## Findings

**F1 · Must close. Five causes, two loci and one operation of the pre-entry table are in no stored report.** SOURCE, `set_endings.py` on the stored records. Causes: `duplicate-choice-declaration`, `root-case-number-out-of-range`, `undeclared-analysis-choice`, `branch-number-out-of-range`, `empty-rule-definition`. Loci: `builtin` and `definition`. Operation: `rule-selection`. The set has the causes only among several grounds, where the answer is a number without names. A wrong cause or locus passes: faults `cause-*`, `locus-*`, and three of them also at the compiled side. Correction: the six documents `report-a-choice-declared-twice`, `report-a-number-out-of-range-below-a-reserved-root`, `report-an-analysis-of-no-choice`, `report-a-branch-number-out-of-range`, `report-a-definition-without-rules`, `report-a-missing-row-for-rules`.
Three more report gaps: W missing alone (`grant-W`), a selected let or analysis (`select-structural`), a faulty literal in an uncalled definition (`literal-unused`). One document each.

**F2 · Must close. Most document errors have no document: 41 of my 315 single errors have one.** SOURCE, `coverage.jsonl` (pairs decided by reading). Many are siblings of one check. What matters is that these checks can be dropped and the set still passes (SOURCE, `faults-result.jsonl`):
- members: anything extra in context, descriptors, grant, rule or schedule; rule_mode, guard_mode, reading, statement, result_maps (only two of the seven excluded members are tested); a missing grant answered by a report
- values: export, scope, and every value of the wrong form. No document of the set has a string for a natural or the reverse
- pool: a cycle, a slot without an entry, a binary digit 2, a natural without digits, two equal cases
- names: five of the six marks, all marks in the object form, a dot in a definition key, site key or parameter, a parameter called like a site
- entry with rules or with two parameters
- tree and scope: two fields sharing a site, a let seen in its own initializer, an arm's binding in the subject or another arm, another rule's variable, a literal without an entry, a call with too few arguments or of no definition
- forms: a loop, the older `["add",l,r]`
- a stop at an unknown site or at an analysis
- reader: bytes after the document, a control byte, a leading zero, an overlong form, a lone byte
- bounds: the one bound for offered and literal walks together, the bound on reserved grounds, the bound on reserved labels

**F3 · Must close. Cuts and stops are tested at few rows.** SOURCE. Cuts: 9 of 33 places (19 rows by work, 7 by construction, 7 by both). Stops: 9 of 57 (19 rows, three boundaries). No cut at entry, local, literal, get, length or any wrong kind. No stop at get, length, sub, case, local, literal, a plain call or any wrong kind, and none after the commit of compare or of a ruled call. The evaluator has separate code for the refusal records of arithmetic, of compare with the wrong kinds, and of all other events, so these are not repeats. **No document has a stop that is never reached**: an evaluator that treats it as an internal fault passes the set (`stop-unreached-refused`). Correction: the nine rank 1 documents `cut-*`, `stop-*`, `a-stop-that-is-never-reached-changes-nothing` and `a-failure-passes-every-kind-of-place`.

**F4 · Good to have (rank 2, 25 documents).** SOURCE. The analysis as first operand of add and as second of sub and compare; siblings of rank 1 documents in the pool, in names and in members; 64 open containers accepted.

**F5 · Two names in the set say the wrong thing.** SOURCE. `report-an-empty-rule-list` is no report but 2 grounds. `two-grounds-a-repeated-branch-of-no-choice` has 3 grounds. Correction: rename both. The first name hides the gap in F1.

**F6 · Two limits of run.py.** SOURCE. (a) `ask_evaluator` raises UnicodeEncodeError if the surrogate stands in `batch` or `start`, and the run ends in a traceback. (b) For a natural of more than 4300 decimal digits Python's reader fails, so run.py sends the key `x/x` and the evaluator answers that the key differs. With the right key both sides give the same record (5000 digits, pool and grant). No document of the set meets either limit. Correction: catch UnicodeEncodeError, and call `sys.set_int_max_str_digits(0)`.

**F7 · A known limit of the image.** SOURCE. A pool case with number 10^39 of count 10^40 returns at the evaluator. The image ends with exit 3, "a case number beyond a machine word", so it is an incomplete run and no wrong answer.

## Rank

Rank 1, before the freeze (50): `proposed.jsonl`, `rank` 1. INFERENCE · The page names each rule, a program could break it silently, and no document of the set would show it. Rank 2 (25): the same rule has a tested or proposed sibling.
Left without a document on purpose: the bound on reserved labels (needs about 2 MB; I ran it, and it is refused today), 8,000,000 bytes, and the other wrong forms of single fields. Also not proposed, though the set passes the fault: cuts at literal, case, tuple by construction and length by work, a stop before the quote of compare, `truth` declared again, `true` as a value, null for a list or object, an unknown definition in a stop. My list has a document for each.

## What was checked

- `reasons.jsonl`: 526 reasons with source, made from the page, its contract and PROGRAM-INPUT.md before the set was opened. Afterwards I corrected only two sorts of my own documents: the reader's string errors now stand in `admission`, and the length limit was off by one.
- Evaluator, all 526, both observers: 0 answers differ from the page. I read the words of every document error, and each is refused for its own reason.
- Compiled side, both observers: 450 give the same ending and the same record bytes. 52 of the other 76, repeated beside a definition without rules, are refused alike. 24 NOT RUN (rules).
- Proposed documents: 75 of 75 as asked at the evaluator. Compiled side: 72 agree byte for byte, 3 NOT RUN (rules). Each was seen to fail with at least one planted fault (`fails_with`).
- Rebuilt from the sources with the decided edits, my evaluator has the same SHA-256 as the decided one.
- The set sees 5 of the 99 faults: `shared-get`, `reader-depth-64`, `grant-C`, `live-length`, `live-get-subject`.

Note: the given compiled tree had no `compiler/m2/editions`, so every start there was refused for a missing descriptor. I ran a copy with that folder from the repository.

## NOT RUN

- the proposed documents sealed into the set and run by run.py; their expected answers under `today`
- anything that needs rules at the compiled side
- the image's own framing (missing LF, 7,999,999 bytes, trailing data): the set sends counted text
- transport, storage and delivery faults (exits 3 to 5)
- faults in combination

## Files

`reasons.py` `reasons.jsonl` the list and its documents · `coverage.py` `coverage.jsonl` which document of the set tests which reason · `ask.py` `ask_compiled.py` `judge.py` `sides.py` `plain_variants.py` run and compare · `set_endings.py` `coverage_candidates.py` read the set · `faults.py` `merge.py` `faults-result.jsonl`, `compiled_faults.py` `compiled-faults-result.jsonl` · `new_documents.py` `new-documents/` `proposed.jsonl`
