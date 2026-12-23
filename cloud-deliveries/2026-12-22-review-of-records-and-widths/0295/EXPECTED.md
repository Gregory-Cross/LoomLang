# 0295 · Expected, before the author's findings, tables and scripts were opened

Read so far: the brief, EDITION.md, descriptor.json, PROGRAM-INPUT.md (PI), the other E3 pages, git history, the author's REPORT.md.
Not opened: JOINED, OWN-FINDINGS, BLIND-FINDINGS, the tables, compare.py and the rest.

## My own comparison so far

1. PI hash. `/sources/PI` 604b0a83.. is the exact file at commit dee02ea; `/sources/REF` 642b548f.. (program.ml) and `/sources/CMP`
   cdcdca6d.. (a1_compare.py) are also exact files of the history, `/predecessor` is E2's descriptor. So the hash is right and
   names an OLD page. The line numbers "PI 15", "PI 53", "REF 74", "CMP 262" fit the old files, not today's. Fault: no page says so.
   E2/EDITION.md line 5 does say so for E2. Refuted if any PI number of EDITION.md fits only the current page.
2. `/row_sources`: 7 DESIGN.md numbers do not name today's text or the text at the commit that added the descriptor; they fit the
   DESIGN.md of dee02ea. No DESIGN hash is among `/sources`. ADD, SUB, GET ... numbers are unmoved. `S3R3` has only two number
   lists for 25 rows, so it does not name lines per row.
3. No evaluator code reads the descriptor. The compiler reads its bytes only: digest against checks.json and the presence of the
   digest in EDITION.md (a1_emit.py edition()). No member is interpreted. So a wrong sentence in it changes no result.
4. Rows, prices, rules, profiles, prerequisites, priority, widths, S: I expect equality with EDITION 23-53 and with the quotes of
   the evaluator. Refuted by one reached quote that differs from the price string.
5. Pre-entry causes and loci: I expect 23 causes in both, and the 26 trial reports exact in the evaluator.
6. Schedule: `/schedule/after` and the two stage words as EDITION 122; the 12 trial stops exact in the evaluator.
7. `/standing` "PROPOSED, no freeze", `/revision` "draft": false on the day of the freeze if the bytes stay. E2 kept such words.
8. Pins of e72c0d21: EDITION.md, checks.json, byte-cases.json, SST-map.json (each start there). Nothing under compiler/*.py or
   reference/ holds the number itself; the emitter puts it in the manifest of an image.

## The claimed failure payload conflict

Expected no conflict in E3: only an ordinary call or a head can fail, the payload has the definition and all arguments in order,
held is empty. A sharing question can only be about pictures of shared slots. Refuted by a run whose payload lacks a repeated
argument, or by two sentences of the pages that demand different bytes for one start.

## Expected verdict

PASS WITH NITS if the arithmetic, counts and quoted places hold; RETURN if a claimed gap is stated as real though a page settles it
and the author had that page.

## Erratum, appended after the runs

- Point 5: the number of causes is 21 (3 configuration, 17 admission, 1 profile), not 23.
- The failure payload: my "no conflict" is half refuted. The runs give what EDITION and the descriptor say, but PROGRAM-INPUT.md 230
  does contradict them in words, and at 724fd4f its section covers a3b-pair too.
