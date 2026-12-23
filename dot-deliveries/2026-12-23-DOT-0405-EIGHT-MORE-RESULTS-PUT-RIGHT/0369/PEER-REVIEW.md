# Review of result 0369: draw.py, a picture of one run with its prices

Reviewed: `draw.py`, SHA-256 `40bc2a7c0c45928c63f7385cf68143b77a1fb23195af965459421e9d7d6a6b6a`, with the twelve pictures, starts and records beside it. Reviewed by an independent reader; the author's check scripts were read, not run.

## Verdict: RETURN

SOURCE. The tool refuses true records and calls them damaged. The smallest example is the one that the newcomer page "Read a record" uses: `first.json` with `W` set to 35. The evaluator's record says `requested [33,null]`, `deficits [1,0]`, as EDITION.md E3-e asks. The tool prints `No picture: deficits do not fit price and balance` and exits with 2.
This is the usual case, not a corner. For x + y and x − y with x, y in 0..15, 10 work and ample construction, 336 of 512 true stops are refused (`ordinary_stop.log`). The reviewer's version that the author started from (`peer-draw.py`) draws all 512. The author's tightening broke it, and the author's eleven runs contain only 7 + 5, one of the pairs that still work.

No wrong number was found in any picture of a true record. `patches/draw.patch` repairs findings 1, 2, 4, 5, 6 and the wording of 3.

## What can be relied on (SOURCE)

- Prices, sums, balances, step order, charts and endings of a picture that does appear agree with the record: 3,965 pictures of true records from this review, and the author's twelve.
- Every text in them is accounted for: copied, computed or a fixed wording. Nothing in a picture contradicts its record.
- Cuts of long text are announced with a count. No overlap and no text outside the page in 25 pictures measured in Chromium. `<`, `&`, right-to-left and invisible characters are safe.
- Not for: showing that a run took place, that a price or a result is right, or that a record is whole.

## Findings, by weight

**1. True stops and interruptions are not drawn (fault).**
- (a) Work refusals of add and sub: above. `null` as construction price with shortage 0 means that every possible size fits. The tool demands `null` there too.
- (b) Every interruption with `after: "before-quote"`: `No picture: invalid requested/deficit pair`. EDITION.md E3-e prescribes `null` for `requested`. 224 of 224 such runs are refused. `peer-draw.py` draws them.

**2. In runs of more than 40 lines the refused step can vanish (fault).** The refused step gets its own entry only if it is the last line. If the stop lies inside the subject of a `case_of`, "case analysis cut" lines follow, and the step falls into a group. Then its site, its price and its shortage are missing, and there is no black bar. The head line still says "not enough work". The group's list counts the unpaid step among its events, next to "27 paid".
Example: `11-thousand` with `W` 12996. The last group reads "1331–1363. 24 paid", and nothing names `main.x1`. This happened in 42 of the 57 stops for work or construction in long runs, and in all 18 of the runs of 0372 and 0376. The note says that individual rows are omitted, but not that the reason for the end is among them.

**3. "Record consistency checked" says too much, and the docstring is false (fault in the claim).** The docstring says that the tool "checks that the record is whole". Leave out the last paid step of `01-repeat-add` (line 8, the tuple): it is drawn with "Total paid 81, 8; 7 paid events" and "Returned ⟨12,12⟩". The same holds for 02, 07 and 09. Drawn as healthy, among others (`damaged.log`):

| Change to the record | Drawn |
|---|---|
| price of one add raised from 38 to 48, later sums moved | yes |
| refused price raised from 3 to 9 with its shortage | yes |
| result ⟨12,12⟩ made ⟨12,13⟩; argument of a failure 7 made 8 | yes |
| events of one run, last line of another with the same names | yes |
| site renamed in every line; branch choice changed | yes |
| tuple slots point to values 98 and 99, never formed | yes |
| operand of an add says "nine", the read before it "seven" | yes |
| one price or balance changed alone; lines swapped; line missing in the middle | refused |

The foot of the picture does say that prices, branches and result are "repeated from record". It doesn't say that names are, nor that a missing last step goes unseen. The rows on the slots and on the operand are contradictions inside the record, so "consistency checked" is wrong for them. The word `linux-capture` in the second line comes from the person who calls the tool. A forged record gets it as easily, and the picture doesn't say so.

**4. Left out without a word (nit, but the most useful facts are among them).**
- add, sub, compare or length that gives none: the picture doesn't say what came out. Smallest: 5 + ⟨⟩ shows "paid 5, 0" and the operands only.
- compare and case: the picture says "forms new value" but not which, such as `order.2` or `option.1`.
- let: which value is bound. call: which definition is called. get and length: their operands. case analysis: its visit number, and that the else part was taken. A refusal whose construction shortage is unknown. The batch name.

**5. Only one cross when both allowances fall short (nit).** The construction chart shows none, although "× marks refused request". The text line names both shortages.

**6. A doubled "rules of f" line is accepted (nit).** Double line 4 of `07-rule-fits`: it is drawn twice. All other 39 doubled lines and all 32 swaps are refused.

**7. Names are printed without quotes (nit).** A site named `t, visit 2 (selected)` looks like a second visit of the selected step.

## Where each text comes from

| In the picture | Source |
|---|---|
| Run, observer, profile | `start`, `observer`, `start_context.descriptors.profile` |
| linux-capture, E3, current naming | the caller's options, not the record |
| Returned, Failed, Stopped | `projection` |
| Refused before the start, and its lines | `report` |
| Allowed; left; paid; requested | `initial`; `settled` or `available`; `requested` (checked equal to `event_debit`) |
| short by | `deficits`, checked against price and balance |
| Total paid; group sums; paid events; counts per kind | computed, right in all runs, except finding 2 |
| forms new value, existing name | worded from `interned` in `publication` |
| recorded natural; ordered slots; existing reference | `publication` |
| operand and input references | `source` |
| activation n calls m | `activation` of the event and of the `publication` |
| self-call | worded by the tool from `source.target` = `definition`; the limit is stated |
| case analysis, rules, no fit, goes to | `transition`, `subject_header`, `selection`, `rejected` |
| Selected event | `selected_debit`, `available`, checked against the event |
| lines, dots, ×, ticks | `settled` over the line number; end points recomputed, all within 0.01 |

## The mode for the planned names

SOURCE. The invented picture says "synthetic; future fresh-name candidate (not an E3 runtime run)" in the small second line. Its foot says "repeated from record" like all others, and its two values 12 with names 1 and 2 look like any real run. With `--provenance linux-capture` the same line reads "linux-capture; future ... (not an E3 runtime run)": the tool accepts the contradiction. So it is marked, but not clearly. PROPOSED: leave this picture and the mode off all visitor pages. When the evaluator has the new rule, the label becomes false and must go.

## For visitors

SOURCE, by looking at 375 and 1000 px: sharp, about 12 px letters, no sideways scrolling. At 1000 px the picture stays 480 wide. A legend is there, but it is ten lines long and stands before the charts. With large allowances both charts are flat lines (`11-thousand`, no-solution), so they show nothing.
INFERENCE. Somebody who has read only the newcomer pages knows the pairs, the steps, sites and allowances. They don't know: E3 current naming, a3b-pair, reference tariff, activation, recorded natural, ordered slots, canonical natural-zero, private lines, linux-capture. "name 1" and "value 1" are the same thing in two words, and "ordered slots: value 1, value 1" under "Returned ⟨12,12⟩" reads like the number 1.

PROPOSED. Worth showing after a repair, not before. Page: "Read a record", under its table, because the picture is that table with a chart.
1. First `first.json` as it stands: 40, 5 allowed, 7 returned. The drop at the add is visible.
2. Then the same with `W` 35: the step that was not paid. The tool can't draw it today.

None of the twelve pictures is needed there; not the front page, and not 01, 08, 11 or the invented one. Before that:
- findings 1 to 3;
- a legend of two lines ("Pairs: work, construction. × = could not be paid"), below the charts;
- the page's words: "price" for "requested", "gives 7 (value 1)" for "recorded natural 7", nothing on activation, naming or profile;
- the member `interned` will go when names change, so draw again then.

## Coverage

| Check | Count | Differences |
|---|---|---|
| author's twelve, drawn again and read | 12, all byte-equal | 0 |
| planted: one shown number raised by 1 | 899 in 11 pictures | 899 seen |
| random programs, seed 7 | 1,500 programs, 3,318 pictures | 16 with one × of two; 182 not drawn |
| starts of 0375, the author, the newcomer pages, with cuts | 611 pictures | 24 hidden refusals, 14 × |
| starts of 0372 and 0376, up to 11,891 lines | 36 pictures | 18 hidden refusals |
| not drawn, all three panels together | 240 | 224 before-quote, 16 null price |
| one value of a record changed | 3,116 | 1,382 refused, 1,690 same picture, 44 drawn changed |
| lines dropped, doubled, swapped | 40, 40, 32 | 4, 1, 0 drawn |
| measured in Chromium | 25 pictures | 0 overlaps, 0 outside |

Random programs cover results, none, both stops, failures, all three interruptions, both observers, and names that are long, with `<&'>`, accents, emoji, right-to-left, combining marks and blanks. `panel.py` adds cuts one short of a random step.
With the patch: the same small and large panels and 1,000 random programs give no refusal and no difference. The four forgery classes of finding 3 stay possible; the picture then says so.

## Belongs into the tests

- `first.json` with `W` 35, and x + y with different widths; add and sub over 0..15 (`ordinary_stop.py`).
- An interruption before-quote, hold and commit, each.
- A stop inside a `case_of` subject in a run of more than 40 lines.
- A dropped last step, as a stated limit; a doubled rule line, refused.

## NOT RUN

The start `Nim-123` of 0372 (20,484 lines) through the full panel; the modes ledger and timeline; Safari, Firefox, a real phone, a screen reader; the author's scripts; a real reader. The planned names were judged on the author's one invented record only.
