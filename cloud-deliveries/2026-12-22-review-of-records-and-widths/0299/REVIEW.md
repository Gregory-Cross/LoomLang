# 0299 · Review of the random maker of edition 3 programs

**Proposed verdict: PASS WITH NITS**, as the PARTIAL that the report claims to be. Every program is accepted by the reference evaluator and every prediction holds. As a net for faults the maker is narrow: of 12 faults planted in the evaluator, 4 are noticed. Five small replacements in maker.py are proposed below before it is used as a standing test.

SOURCE (run) unless marked. Base: the repository at 724fd4f. The scripts of this folder made every number; the author's audit.py, static_check.py and reducer.py were neither run nor imported. maker.py and model.py were run as the object under test. Logs: RUNS.log, PLANTS.log; forms: FORMS.txt.

## 1. Does it do what it claims?

| Question | Answer |
|---|---|
| Stream digest of the 10,000 documents | 9c08dfa1...85bd9, reproduced |
| Accepted by the evaluator | 9,809 enter, 93 report missing-required-grant, 98 report unadmitted-handle. No exit 2, no other cause |
| Predictions against records | 10,000 programs, both observers, 20,000 runs: 0 differences in disposition, ending, result or failure, total pair, and for each event site, visit, row, request pair and status |
| The 31 single and 465 pair targets | 496 funded starts: 465 return, 31 unmatched, 0 differences |
| Compiled image against evaluator | all 6,764 starts without rules (2,687 a3a, 4,077 a3b), both observers, 13,528 streams: byte for byte equal. 400 of them in development mode: equal |
| Compiled, starts with rules | 3,236: the compiler refuses rules, NOT RUN |

Three points about the comparison:
- A get stopped before its position check cannot show whether it is inside or outside; both cost 2 + bits(i). There I accept either label.
- For an arithmetic work refusal the record gives the construction only when the interval of E3-b has one member. judge.py recomputes that interval and the shortage from the two widths and compares it with the record. My first version missed this and reported 6 programs; the fault was mine, not the author's or the evaluator's.
- **Labels.** The evaluator takes any descriptor labels, also the author's `E3` and the real hash. An image exits 2 ("image or offer") on them. panel.py sets `canonical` to K0 and `hash` to H0 and changes nothing else.

## 2. The model is worth more than the maker

INFERENCE. model.py is a second, independent evaluator of prices, values and endings. I ran it on programs it was not made for (wider.py with rules, recursion, jumps, widths to 129 bits, late stops): 3,931 starts within its own caps (2,520 with `--rules`, 1,411 with `--get`), both observers, 0 differences from the evaluator. 619 more starts passed its caps (128 events, 8 visits) and are left out. Raise those caps and it can judge any maker's programs. It does not model structure records, names of formed values, tickets, digit reads or samples.

## 3. What the maker hardly reaches, or never

Measured on the evaluator's records (forms.py). 377 forms for the maker, 378 for the repository's 200 starts; 96 are only in the repository, 95 only in the maker. The first 1,000 programs already reach 317. Ranked by the chance of hiding a fault, my judgment:

1. **The second observer adds nothing.** The marker is always the entry, visit 1, so the sample is always [1,0]. In the repository 195 of the 196 starts that enter have another marker.
2. **Cuts and stops fall only on the last event** (`eligible[-1]`). 652 of 818 cuts and 465 of 626 stops are at the outer tuple. A call is never cut or stopped, though E3-e has rules of its own for an interrupted ruled call and an unpaid one. No stop at visit 2 or later, none that is never reached. No run at exact funds.
3. **Widths.** Naturals are 1 to 5 bits; the one long literal has 71 bits and is never an operand. Nothing at 31, 32, 33, 63, 64 or 65 bits. Two equal widths differ only in bit 0. The refusal evidence is always "sufficient", never "short" or "undetermined".
4. **Matcher.** One self call per run, always from rule 0 to rule 1. Never back to an earlier or the same rule. No payload that a bare constructor must refuse. Failures always have one argument, one frame deep, with no open analysis.
5. **Nesting.** Operands are literals or one tuple; 54 parent-child places against 201 to 210 in wider.py. No primitive under a primitive, no analysis in an analysis, no call in a call argument. Right operands are always natural; no case is ever an operand.
6. Ordinary recursion: never. At most two frames, two visits, 21 events, three tuple fields, tags 0 and 1.
7. Pre-entry: 2 of the causes in the table of E3-d. Never B14, never two grounds at once. The input is always 1.

Good and not in the repository: get of a field that is not the first (none of the 200 starts would notice "get always takes field 0"), stops at a chosen step, tuple hits, bare none in a tuple, the second written arm, and calls of three arguments.

## 4. Planted faults

Number of programs whose stream changes. The healthy evaluator against itself: 0 everywhere. I chose most faults for the gaps above, so the count is no estimate of an average fault.

| Evaluator with this fault | maker, 10,000 | repository, 200 | maker + 5 edits, 3,000 | wider.py with rules, 2,800 |
|---|---:|---:|---:|---:|
| compare: a wider left operand is equal | 294 | 5 | 74 | 54 |
| a case costs one more | 4,397 | 19 | 1,267 | 959 |
| get takes the first field | 654 | 0 | 174 | 0 (1) |
| difference forgets the borrow | 487 | 8 | 150 | 124 |
| matcher does not restart at rule 0 after a self call | 0 | 0 | 90 | 31 |
| a bare constructor takes any tuple payload | 0 | 0 | 0 | 34 |
| the sample ignores the visit | 0 | 2 | 27 | 440 |
| a stop ignores the visit | 0 | 0 | 2 | 153 |
| compare reads the lowest 32 digits only | 0 | 0 | 132 | 28 |
| "undetermined" said as "short" | 0 | 5 | 0 | 7 |
| failure arguments in reverse order | 0 | 1 | 0 | 56 |
| no line for a ruled call that is not paid | 0 | 4 | 5 | 11 |

(1) With `--get` (section 5): 108 of 1,750 starts.

Compiled runtime, 1,000 starts each, starts that differ (maker / wider.py): wider left is equal 23 / 39; digits from 64 up misread 0 / 4; sample ignores the visit 0 / 184; stop ignores the visit 0 / 101; a tuple of four or more costs one more 0 / 79; length constructs 1: 56 / 11.

The blind spot "wider left operand" is not one of this maker: it writes (8,2). The blind spot of the matcher is confirmed. By the bar in EXPECTED.md (at least half of the faults noticed) the maker alone falls short.

## 5. A wider maker, and compiler against evaluator

wider.py is a small recursive maker (about 130 lines): any form in any place that B14 allows, widths at the word limits, calls that recurse, jump or never end (the grant ends them), then variants that cut, stop and sample at a random event. edges.py adds grants and visits beyond 64 bits and uncommon names everywhere (outside the basic plane, `%s`, `??=`, combining marks, 300 letters).

**No difference between compiler and evaluator was found:** 11,170 starts, both observers, 22,340 streams, byte for byte equal (420 of the starts in development mode, 600 from edges.py). They reach frames up to 50 deep. The image stops at 64 and the evaluator does not; that is the known depth control, and wider.py keeps below it.

SOURCE (run), seen on the way: the evaluator's stream grows with the square of the call depth, since each record repeats all pending frames. A program that only calls itself gives 155 MB in 10 s at W = 1200. A maker with recursion needs a bound on depth, not only on work.

## 6. Smallest repair (PROPOSED)

extend.py makes it: five text replacements in maker.py. Cut or stop at a random event; put the marker on a random event; naturals at 31 to 65 bits; a first difference at any digit; half of the self calls land on the earlier rule. The author's own model still predicts all 3,000 programs (0 differences), and 9 of the 12 evaluator faults are noticed. Next, in this order: a tuple payload for a bare constructor, failures with several arguments, any motif as an operand, exact funds, the other pre-entry causes.

Text to correct in the report:
- Say that cuts and stops are always at the last event, and that the linked-exact sample is always that of the entry.
- "Repeat-prim and self-tail revisit sites": true, but no stop or sample uses the second visit.
- Name K0 and H0 as what an image needs.

## 7. What it can be used for

Now: a quick smoke set (1,000 programs reach 317 of its 377 forms), and model.py as a second opinion on prices and endings. Not: evidence for samples, late visits, word widths, rule restart or admission.

## 8. NOT RUN, NOT CHECKED

reducer.py and its example; audit.py, static_check.py, the pair tables, the v0 folder and the times in the report; compiled programs with rules; frames deeper than 50 in an image; pre-entry causes other than two, B14 and combined grounds; storage and transport faults; the Windows toolchain. The repository's 200 starts are my measure of "what is there already"; the conformance scripts have further starts of their own.

## 9. How to run again

~~~
python3 -B generate.py MAKER_FOLDER all.jsonl                      # digest
python3 -B judge.py TOOLS EVALUATOR all.jsonl judge.json           # 10,000 programs, about a minute
python3 -B panel.py REPO TOOLS EVALUATOR SHIM NEW_FOLDER all.jsonl --take 300
python3 -B wider.py TOOLS EVALUATOR w.jsonl 1000 100               # then panel.py on w.jsonl
python3 -B plants.py build HEALTHY_FOLDER OUT no-restart-after-self-call      # then plants.py count ...
~~~
MAKER_FOLDER holds a copy of the author's maker.py and model.py. TOOLS holds run_start.py and compiled.py.

## Addendum of the main reader

SOURCE (run). Digest and the 10,000 comparisons repeated: 0 differences. wider.py with new seeds, 420 starts without rules, compiled: 840 streams equal. The 13 bound suites on the twelve planted evaluators (SUITES.log, `suites_on_plants.sh`): **five faults are noticed by no suite**: wider left operand equal, get takes the first field, no restart after a self call, sample ignores the visit, stop ignores the visit. wider.py's fourth and fifth arguments are the first seed and the number of programs, in this order.
