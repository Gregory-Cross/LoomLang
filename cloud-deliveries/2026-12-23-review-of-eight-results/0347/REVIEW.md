# Review of 0347, "an event-by-event drawing"

**Verdict: RETURN as delivered. With `draw.patch`: PASS WITH NITS, from its author only; the patch needs its own reviewer.**

`draw.py` turns one record of the reference evaluator (edition 3) into an SVG picture. The idea is sound and most damaged records are refused. But as delivered it cannot draw any run that forms a new value, its text is unreadable on a phone, and some false records are drawn. Line numbers below are those of the delivered `draw.py`.

## Findings, by weight

**1. No run of the evaluator that forms a new value can be drawn.** Line 74: `require('interned' not in z,'legacy interned member unsupported in fresh-name subset')`. The evaluator writes `interned` with every tuple, case, comparison and arithmetic result it forms. My start `A-calls-ok`, which forms the pair ⟨7,5⟩, is refused with that sentence. Of the 488 records I made from all 246 start documents of edition 3 and the `a3b` suite, under both observers, 353 are drawn and 135 refused: 74 for this reason, 53 for finding 2, 8 for finding 3. The author's own formation pictures come from records with that member removed by hand; the report says so ("removed two false interned flags"), but the refusal message doesn't tell a user that the fault lies in the tool. *Corrected:* `interned:false` is a new value and takes the next name; `interned:true` is a value already there.

**2. A start refused before entry gets a wrong message.** It prints `line limit or missing body` for a complete, correct record (53 records). The report names the omission; the tool does not. *Corrected:* the picture says "Refused before the start" and repeats the report.

**3. A correct failed run is called cut off.** When a call without a fitting rule stands in the subject of a case analysis, the tool says `cut off: open analysis subject` (8 records, e.g. start `S3B/N-x2`). The evaluator writes no closing line there. *Corrected.*

**4. False records are drawn.** Of 36 planted faults, 24 are refused and 12 drawn. The worst: a stop with changed `deficits` or `requested` (the picture then states a false shortage); a failure turned into `result: 5`; a missing rule selection; a changed site or visit; a record whose profile is `b4-pair`, headed "declared E3". Raising each whole number by one, one at a time, gives 23 false pictures out of 504 copies. *Corrected:* 36 of 36 refused. Three of the 504 still give a false picture: the result, the arguments of a failed call, and the case that a branch was chosen on. A record alone cannot settle the first two; the picture now says these are repeated and not checked.

**5. The price of a paid event is never shown.** The rows show only the balance after it. All 14 of my own records that the tool draws lack it. In long runs the groups lack the sum too. *Corrected:* `paid 9, 3; left 38, 17`, and in groups the number paid and their sum.

**6. A name can turn the row round, so that it reads falsely.** The evaluator accepts U+202E and Hebrew letters in names. Row 3 of my start `K-direction` reads `call e{1 :'llac'} 1# r.c ...ba` (`delivered-direction-lie.png`). *Corrected:* invisible and direction-turning characters are written out as `\u{202e}`, as in `playground/`, and rows are always drawn from left to right.

**7. Unreadable on a phone.** The picture is 1200 units wide with letters of 12 to 22. At 375 px that is 3.8 to 6.9 px, both inside a page and opened directly (`delivered-phone.png`). *Corrected:* 480 units wide, letters 15 to 20: 11.7 to 15.6 px at 375 px, 11.3 at 360 px, in a page and opened directly (`patched-phone.png`).

**8. Smaller points, all corrected**
- A long result runs out of the picture: 530 characters reach x = 4442 of 1200, with no mark. Now wrapped, and the number of characters left out is stated.
- `… (hover for exact details)` cannot work in an `<img>` or on a phone. Removed.
- Rows show Python dictionaries (`{}`, `{'stop': 1}`), and `L1–1` for one line.
- The right-hand axis number stands at x = 1100 while the axis ends at 1150.
- A refusal goes to standard output, so `draw.py r > p.svg` leaves a 46-byte "picture" with a sentence in it. Now standard error, and the file stays empty.

## Seen in the pictures
Rendered in Chromium at 1240 px and 375 px, in a page and direct, in greyscale, simulated red blindness and a dark page. Contrast on white: text 15.6, work line 7.9, construction line 5.9, alarm red 7.8, base line 3.1. No meaning rests on colour: both lines are labelled, and refusals carry a word, a cross and a bar. Dark mode: the ground is white in both versions, so everything stays readable, but the picture is a bright patch. No overlapping lines in any of the 879 pictures measured; clipped text only in the delivered version (2 pictures).

## Against `playground/`
The playground steps through a run it computes itself and exports nothing. This tool draws what a *record* says, in one still picture that fits in a document. That is a real addition once corrected. For exploring a run, the playground is better.

## What holds, and how it was checked
- Refused as delivered: cut in mid-line, last line or an event missing, two events swapped, changed balance, wrong JSON, repeated member, NaN, two runs joined, false selected sample.
- Own records: 12 starts under both observers (`make_records.py`): calls, tuple and case, work cut, construction cut, refusal, nothing paid, 124 paid events, odd names, failure, 41-digit allowances, case analysis, long result. The first ten were worked out by hand in `EXPECTED.md` before any run, and the evaluator agreed with all ten. `K-direction` and `L-long-result` were added later: names of binders, where I had first put U+202E, are not drawn.
- Patched pictures against their records (`check_picture.py`, which shares nothing with `draw.py`): 24 own records, 640 facts; 488 edition records, 9,089 facts; no difference. The checker caught 18 of 18 faults planted in pictures.
- A run of 9,006 lines (17 MB) is drawn in 1.0 s and agrees.

`RESULTS.log` holds the output.

## Patch
`draw.patch` applies with `git apply` to `dot-deliveries/2026-12-23-DOT-0347-AN-EVENT-BY-EVENT-DRAWING/draw.py` (SHA-256 `b8018f4d…`), and was tested on a copy. It rewrites the drawing half. The author's three complete `reader-audit` records are still drawn and the truncated one still refused. Two consequences: the author's stored SVGs, `audit.py` and `MARKS.md` describe the old layout; and records from the author's `generate.py` are now refused, because they name no profile.

## Still open (nits)
- Over 40 record lines the picture shows groups of lines, not single events, so it is "event by event" only up to 40.
- Prices are not computed again; the picture says so.
- `--edition` and `--provenance` are required words that a stranger must look up. A short README is needed before it goes into the repository.

## NOT RUN
Firefox, Safari, a real phone, a screen reader, other fonts than Chromium's here, Windows; a human reader; runs with a `reading`; records near the 64 MB limit; the author's own check scripts (read, not run). My patch has no review by another person.
