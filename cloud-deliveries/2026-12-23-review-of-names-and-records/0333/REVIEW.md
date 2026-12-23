# Review of 0333: 145 starts on how a rule is chosen

**Verdict: PASS WITH NITS.** The starts and all forecasts are right under the old names. Under the decided names six forecasts, all of R16, need new names. The set leaves out many situations, so I add 28 starts. Reviewed commit: aed53d734abf28931628838fd8f2e1bf5516aee7.

## Is it right?

**Whole records by hand (SOURCE: my run).** My rule was one start for each different kind of course, across all endings: R02-R, R03-B, R06-C, R08-N, R12-N, R15-N, R16-N, R17-N, R18-IS, R21-N, R23-N, R24-N. That is twelve, not ten. I saw only the start documents. I took the values from EDITION.md and the member layouts from the source of the reference on main, not from the commit that the page names (it isn't in this clone). The derivation is `hand.py`; I froze it before any run.
- 24 of 24 streams (136 lines) were right at first, byte for byte, against the evaluator with the decided names. There was no difference to assign.
- One changed digit in my R15-N was seen (23 of 24).

**All 145 (SOURCE).**
- The author's forecasts against the old-name evaluator, with my own comparison: 290 of 290 the same.
- Against the new-name evaluator: 284 of 290. The six are R16-N, -R and -D under both observers, and only by names.
- Planted in the answers: the failure depth 1 changed to 0 in 12 streams, all 12 seen; the sampled debit changed in 63 streams, all 63 seen.
- The author's 290 captures equal the old-name evaluator byte for byte. 278 equal the new one unchanged. The other 12 (all of R16) are equal after mapping the two names and dropping `interned`.
- `model.py` is my own small evaluator, written from the page. It gives all 290 whole records byte for byte at the first run (I later added the arithmetic screen for the gap starts; the 290 stayed the same). This is the full byte check that the author lists as missing. Lean agrees on all 145 in prices, places, results and samples.
- The author's counts hold: 1,050 events, 872 commits, (896,36) paid, 94/48/6 selections, and the cover of 10 for the 25 made-up faults (from the author's fault table).

## Which situations have no start?

`SITUATIONS.md` is my list, written before I opened the table. The 26 rows cover the plain path well. `gap-starts.jsonl` has 28 starts (G01 to G28) for the rest; `gap-expected.jsonl` says why and what I expect. Frozen first, then run: 56 of 56 whole streams equal to the new-name evaluator, and Lean agrees on 28 of 28 (a planted 10 for 11 was seen in 2).

The most important ones, with a wrong decision planted in the answers of my model:

| Wrong decision | Streams of the 145 that notice | Gap starts that notice |
|---|---|---|
| the tags of `option` are not told apart in a head | 0 | G01, G02 |
| a payload ⟨7⟩ counts as the empty tuple | 0 | G04 |
| a payload that is a case counts as empty | 0 | G05 |
| a dropped binding from below a constructor is not listed | 0 | G07 |
| a none returned by a ruled call keeps its origin | 0 | G11 |
| a failure inside a subject writes a cut line | 0 | G12 |
| a later call goes on from the rule chosen last | 8 | G09, G10, G14 |

SOURCE, a second check: `tools/mut333.py` built two of these faults into the evaluator itself. With a payload tuple of any size counted as empty, 0 of the 290 streams of the 145 starts change, and 2 of the 56 gap streams. With a case as payload counted as empty, again 0 of 290 and 2 of 56. The unchanged evaluator gives 0 and 0.

Also added: `order` in a head, a self call in a field and one under let and branch, a failure in an operand, after a jump and behind a plain call, tuples and cases as failure arguments, a refused or stopped call inside a subject, a stop aimed at a rule that is not chosen, the grounds for empty rules, a repeated variable and an undeclared choice, a choice with count zero, two grounds at once, and the arithmetic screen before and after the first head of variables.

Still without a start: a very long rule list or a very deep pattern, and failed storage or sending.

## Are the "open lines" open?

| Author's line | Finding |
|---|---|
| Where reading stops | Not open. `compiler/m2/editions/E3/descriptor.json`, contract key 80: "On the first mismatch record its reason and position and discard the whole tentative substitution. Try the next head from position 1." Key 82 has the first complete head go straight to the line, the binding and the body. `docs/spec/evaluator/MATCH.md:13`: "Discard its tentative substitution on the first failure and try the next written rule." `EDITION.md:9`: "A rule that this edition or its contract cites counts as its own." |
| Tag and count; depth; restart | Settled, as the author says: `EDITION.md:19`, `:75`, `:112` |
| Stops while matching | Settled: `EDITION.md:75`, `:128`. Failed storage or sending is settled too (contract key 72), but nobody has run it |
| Names and members | Settled: `EDITION.md:150`, "What is not named here keeps the members that REF gives it". One real gap: no page spells the entries of `accesses` (`pattern-header` and two more). Only `reference/ocaml/src/program.ml` does |

PROPOSED: put the sentence of contract key 80 and the three spellings on the page beside `EDITION.md:150`.

## Can we use it, and for what?

Yes, as a regression set for choosing a rule, in the reference, in Lean and later in compiled programs. The documents depend on no old name: all use the labels K0 and H0. Take the expected records from `expected-145.jsonl` (SHA-256 of each whole stream under the decided names), together with the 28 gap starts. The set says nothing about ownership, cleanup or compiled code.

**To correct first:** `errata.patch` adds one file, ERRATA.md, to the author's folder. It has the two names of R16, the settled line and the missing rows. I checked that it applies. It changes no bound file.

Smaller points: the author's 25 faults are changes to a model and to copied records, not to an evaluator, and the author says so. The 145 are 26 situations with their stops and refusals, not 145 situations.

## NOT RUN

The other wrong decisions as changed evaluators; the author's scripts; compiled programs; failed storage or sends.

## Files

`hand.py`, `model.py` (needs `hand.py`), `SITUATIONS.md`, `gap-starts.jsonl`, `gap-expected.jsonl`, `expected-145.jsonl`, `errata.patch`. Rerun: `python3 -B model.py gap-starts.jsonl OUT`.
