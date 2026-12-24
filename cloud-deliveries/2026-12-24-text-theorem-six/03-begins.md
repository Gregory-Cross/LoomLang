# When a run begins, and the digest

Written 2026-12-24T23:38:29Z. SOURCE, proved or run here, unless marked. Files: `Begins.lean`, `Digest.lean`, `Answers.lean` in [e4/lean/Text](e4/lean/Text), trials in [begins/](begins). Made by a subagent; I read all of it, compared the grounds with `m1_program_run` line by line, and extended it to rules.

## Open point 2: run or report

A start is now a whole start: observer, selection, both parts of the grant, handles, digest, declarations. `CText.orderly` says when the document is in order for the image, `CText.grounds` counts what keeps a start from its entry.

| Document in order | Grounds | Answer |
|---|---|---|
| yes | 0 | a run. Exit 0: the last line has `"kind":"public-projection"` |
| yes | 1 | a report, exit 0: the only line has `"kind":"pre-entry"` |
| yes | 2 or more | exit 2 |
| no | | exit 2 |

The grounds: visit 0; a selected place that is unknown or has no event (both with the observer `linked-exact` alone); a missing allowance; a handle that isn't admitted; and each fault in the offered value, the literals and the reserved values.

**Supposed by name**, all three only of starts that end with exit 0: `s_last` (the last line is one of the two kinds), `s_run` (a run: document in order, no ground, and it is the run of the start's own offer), `s_report` (a report: one ground).
**Proved:** `start_right`: exit 0 and the last line isn't a report, then the record is right; no `taken` in it. `start_runs`: a start without a ground isn't reported. `begun_admitted`: the runtime never runs an input or a plan that the language refuses. `whole_starts`: a machine has all of it, and gives both answers.

The other way round there is a gap that is no fault: the language admits starts that are only reported, for example with an unknown selection (`Shelf.answers`).

Tried: 2,400 random starts of the 16 texts: 713 reports foretold, all came; 489 runs foretold, 464 with exit 0 and 25 with exit 3; all 1,198 others exit 2. Another harness: 758 offers of one image, 400 runs of the set, 1,425 frozen records, no difference ([trial](trial/RESULT.md), 3). Planted faults seen: 4 of 4 and 6 of 6.

## Open point 3: the digest

`belongs text w`: `accepts`, and the digest in the text is the SHA-256 of the subject record of the start `w`. SHA-256 and the record (form P2-3, now also for rules) are written in Lean, and `textcheck4` asks for `belongs`.

- **The fifth wrong text falls**: "another start's digest". (Its edition 4 twin: `sum` with `one` = 2, one line differs.)
- `belongs_right`: such a text runs only starts with this digest. `foreign`: a text with another digest answers a start with this one, if at all with exit 0, only by a report.
- The digest agrees with the emitter's for every accepted text, 767 of them, 37 with rules. For the shelf's first program Lean's kernel computes it.
- 375 texts beside a document with the same program and another digest: all refused (without rules).

Outside stay: the way from the characters of the JSON to `Written` is compiled Lean and not proved; and that two different records have different digests, which nobody can prove.
