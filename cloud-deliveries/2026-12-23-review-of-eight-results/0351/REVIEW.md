# Review of 0351, "edition 3 on one page"
**PASS WITH NITS.** Every price and every rule on SHEET.md is right; no line is false. As it stands it should not be shown to strangers: it does not say how to run a start, and line 9 departs from the owner's decision on value numbers. With SHEET.patch both are repaired, and it can go into the repository as a companion of EDITION.md, still marked draft.

## 1. The sheet alone (done first, see PREDICTED.md with its hash and clock)
Three programs written from the sheet only: P1 let/call/add/sub (a3a), P2 tuple/get/case/case_of/length, P3 rules with tail recursion (both a3b).

| | predicted and got | one less work | one less construction |
|---|---|---|---|
| P1 | 5, 96/8 | work stop at the last event, short by 1 | construction stop, short by 1 |
| P2 | ⟨3,3⟩, 39/11 | same | same |
| P3 | 2, 61/3 | same | stops earlier, at the second add, short by 1 |

All results, both prices, all selected debits and all six stopping places were as predicted, on both observers (18 runs). No start had to be changed.
Where the sheet did not suffice:
- **Running it.** The sheet names no command. The form came from my assignment, and I still got the first argument wrong: all 18 first runs gave exit 2 ("the key differs from the document's batch and start"). The key is `E3/` plus the start's name. I found that from the message, not from the sheet.
- **Guessed, rightly:** that `d.l` is definition.site; that a pool number is a plain JSON number (line 5 suggests otherwise); that a pattern variable is written bare; that a constructor in the pool carries the count but in a site does not; that matching costs nothing; that `declarations` can be copied unused.

## 2. Findings, by weight
1. **SHEET.md:9, the owner's rule on value numbers.** "The k-th committed formation miss is value k …; hits and seeded catalogue zero do not advance the counter." The zero is singled out as if it were an exception. It is none: a computed 0 is value k like anything else, and where 0 is in the pool, meeting it is an ordinary hit. Smallest example, input 5, `⟨p−p, p+p⟩`: without 0 in the pool the values are 1, 2, 3; with 0 in the pool the difference is the pool's zero, and 10 and the pair are 1 and 2. A 10 in the pool behaves in just the same way. Corrected line: "The k-th value formed in a run is value k, without exception, a zero included. A result equal to a pool, built-in or earlier formed value is no new value." Line 8's special *name* for a pool zero concerns a pool value and stays.
   *EDITION.md:63 does not depart* in substance ("One counter from 1 advances only on committed misses", first computed zero "like any miss"). QUESTION: this reads "formed" as "newly formed". If the owner means that a repeated result also takes a number, then EDITION.md:63 and the evaluator depart too (the same tuple formed twice gets 1 and 1, the next value 2).
2. **SHEET.md:59, labels K0 and H0.** They stand only inside the example, with no word on what they are, and a newcomer will look for a digest to put there. Corrected in line 11. EDITION.md:15 ("K0 and H0 are labels") agrees, but does not say "only", and the evaluator does not enforce it: `K1`, `H9` and the empty string all run, exit 0, same result.
3. **How to run and what comes out is missing** (see section 1). Added as line 3.
4. **SHEET.md:16, else may be null** without saying when. Smallest example: `["case_of","a","option",[[1,"b"]],null]` is refused before entry, `incomplete-case-coverage` (EDITION.md:112).
5. **SHEET.md:17, 43, binder names** unexplained; **:5** describes the digit form of a pool number without showing it, and hides the plain one; **:52** omits the member names of the schedule object; **:55** "none proceed to the B14 screen" can be read as "no start proceeds"; **:7** omits that two pool labels with equal content are refused.
6. Lines 7, 10, 38, 39, 40, 51 are true, but of use to an implementer only. The patch takes them off to make room; they remain in EDITION.md:53–69.

LINES.md has every line with its verdict and EDITION.md line.

## 3. What holds, and how checked
- Prices: 1962 runs of the evaluator against the sheet's formulas, 14 groups (16 naturals up to 2^64, 3 tuples, 2 cases, all pairs for add, sub, compare and get), each with result, selected debit and total paid: 0 mismatches. Planted fault (get inside 3 for 2): exactly the 7 inside runs mismatch.
- All 118 starts in prices/ and all 20 in derived/: total paid and linked pair as in checks.json (folders.py; with a planted +1 in work all 138 fail).
- Rows per name, counted in descriptor.json: 22 and 25; the difference is the three rows line 2 names.
- Other lines: about 50 one-purpose starts, RESULTS-LINES.txt, read by hand against the edition (the script asserts nothing).
- The sheet's own example runs as printed: 2/0, result 0; at W 1 it stops for work.

## 4. Patch
SHEET.patch, for `dot-deliveries/2026-12-23-DOT-0351-EDITION-3-ON-ONE-PAGE/SHEET.md` on the author's branch. Applied with `git apply` on a copy; both examples in the patched text were taken out of it by script and run (second one: 5, 96/8, stops at W 95 and at C 7). 60 lines become 58, but 7376 bytes become 8568, because of the second example: one page in small print, as before. AGENTS.md forbids editing a delivered folder, so apply it to the copy that enters the repository; the delivery's SENTENCES.md and bindings describe the old text.

## 5. NOT RUN
A human newcomer (I knew the project's habits, though not the edition). The installed Windows evaluator and compiled programs. Lines marked without "ev" in LINES.md are by reading. Internal faults, storage and transport endings. The author's replay.py (read, not run).
