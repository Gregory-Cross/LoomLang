# Random panel for programs with calls: result
Written 2026-12-24T20:05:44Z. Script `S/panel/panel4.py`, seed 2026; logs in `S/panel/logs`; documents, texts, counts in `S/panel/out`; starts in `S/panel/starts.jsonl`.
SHA-256: panel4.py 352925ae91881bc3…, textcheck (copy) dbbe3bfcf1769bd4…, starts.jsonl 494be69c484d2ecb…

## 1. textcheck (make.txt, check-*.txt): 3000 programs
- 2817 with a run and plain names: **all 2817 accepted** (938+936+943). Of these and the 107 below, 2843 have calls, 1422 a jump, 773 mutual recursion, 2163 a call of the entry, 1393 a definition that no run can reach; 12653 call sites, 2033 of them jumps.
- 107 with odd names (signs outside letters, digits, blank, _ . -): 106 "not read", 1 accepted (1226: its odd names are only parameters of a definition that nothing calls, and these aren't in the text). The emitter writes such signs in octal and `read` refuses them, as the comment at `plain` in Text/CText.lean says. Smallest example: logs/names.txt, script names.py (main calls f(x), f gives back its parameter; name %s or é for the definition, the site or the parameter).
- 21 refused by the screen (a choice as operand; evaluator exit 2): the emitter still gives a text; textcheck: "not read".
- 55 that only report: 30 "not of this kind: an undeclared choice", 25 "not read".
- Names with a dot, a quotation mark or a backslash: evaluator and emitter both refuse the document (names.txt).

## 2. Images against the evaluator (images-*.txt, sum.txt): 176 programs, 2851 starts, both observers
- 5702 runs: 5548 byte-equal, 154 ended by the image's 64 frames (77 starts, 8 programs), **0 other differences**.
- Those 154 were judged too: each is byte for byte the evaluator's record for the plan "stack guard after the hold of the 65th frame's call", but for the words of the plan.
- 7 of the 176 images have odd names.
- Reached, over 2774 starts, one observer (starts beyond 64 frames aren't counted). In brackets: the one whole run per program.
  - calls paid 32189 (2986): waiting 21195 (1781), jumps 10994 (1205); most jumps in one run 746; deepest nesting 63, and 64 in the starts that met the guard
  - waiting self calls 9159 (798), mutual recursion 3396 (246), calls of the entry 9680 (824)
  - calls standing in: argument 6837 (472), subject 3065 (286), arm 7278 (690), else 2623 (244), let initializer 8833 (716), let body 6052 (584), shared operand 1591 (158), operand 5358 (530), tuple 3149 (318), payload 3598 (339)
  - paths: arm 14922 (1367), else 6901 (657), none 14760 (1589)
  - ends: value 244 (122), work 1039 (46), construction 162, planned host 877, planned stack guard 452
  - stopped at a call 1156: before payment by the allowance 235 waiting and 59 jump, by plan 470 and 105, after the payment 235 and 52; stopped inside a callee 1455
- The counts add up runs of one program with several grants; the numbers in brackets don't. Whole runs are cut at W=1500 at most, so runs without end stop by the allowance.

## 3. Planted faults (plant.txt): 24 faults in 4 to 6 programs per kind, 14 starts-by-observer each
- pass cells exchanged 4 of 4 seen by the record, another callee 4 of 4 (3 by the record, 1 by exit 2), a jump's arguments exchanged 4 of 4 (exit 2, "Admission shape": the check at the start, not the record), the same with the rows of the arguments changed to fit 4 of 4 (3 by the record, 1 by the check at the start).
- wrong dest cell in the call's row: a parameter's cell 4 of 4 seen (1 by the record, 3 by exit 2); the cell before 2 of 4 (1 by the record, 1 by exit 2). The two others gave equal records: a1_return writes and a1_bind reads through this one column, and the cell before had just been emptied into the call (read in both texts), so the fault changes no behaviour.
- textcheck takes none of the 24 texts.

## NOT RUN
Images of the programs that only report or that the screen refuses; `textcheck --changes` on these texts; definitions by rules; image runs of programs 180..2999; pinned compiler and flags (this is a trial build with the machine's gcc); entry inputs over 90.
