# Visitor pages on the day after edition 4 is frozen

Read against the tree `base` (commit `1c93949`), assuming only `compiler/m2/editions/E4/FREEZE.md` is added.
Classes: **F** false, **M** misleading, **S** silent where a visitor needs to be told. "Already" = wrong today too, whatever the freeze does.
Wordings are proposals. Paths of links are relative to the page named.

## 1. Must change: F

| # | Place | Quote | Why | Smallest cure |
|---|---|---|---|---|
| 1 | `README.md:11` | "It runs **edition 3**, the newest set of rules." | Edition 4 is the newest. That it runs edition 3 stays true. | "It runs **edition 3**. The newest set of rules, [edition 4](compiler/m2/editions/E4/WORDS.md), needs the reference evaluator." |
| 2 | `README.md:37` | "14 of them, from an addition to a certificate that a number is prime" | Already. `examples/` has 15 programs; `examples/README.md:13` says 15; `run.py all` gave 30 lines. | "15 of them" |
| 3 | `README.md:54` | "Edition 3 is frozen since 2026-12-23. The rest are drafts." | Edition 4 is frozen too, so "the rest" is wrong. The first cell links only edition 3. | "Editions 3 and [4](compiler/m2/editions/E4/EDITION.md) are frozen ([3](compiler/m2/editions/E3/FREEZE.md), [4](compiler/m2/editions/E4/FREEZE.md)). The rest are drafts." |
| 4 | `docs/start/SHEET.md:5` | "Edition 3 is the newest, and it is frozen" | No longer the newest. | "Edition 3 is frozen: … The newest is edition 4: everything on this sheet at the same prices, and seven more operations ([what it adds](../../compiler/m2/editions/E4/WORDS.md))." |
| 5 | `docs/start/WRITE.md:49` | "Loom can add, subtract and compare, but not multiply." | Already false of the evaluator: `mul` on `a4-pair` ran, 6·7 = 42. False of Loom without qualification once E4 is an edition in force. | "Edition 3 can add, subtract and compare, but not multiply; [edition 4](../../compiler/m2/editions/E4/WORDS.md) can." |
| 6 | `docs/start/MESSAGES.md:64` | "`prim` takes only `add`, `sub` and `compare`. To multiply, use a loop" | Already. True under `a3a-pair`/`a3b-pair` only. The same message also comes for a misspelt operation under `a4-pair` (tried: `pow`), where the advice is wrong. | "Check the spelling. `mul`, `divmod`, `shl`, `shr`, `and`, `or` and `xor` need the profile `a4-pair`; without it, multiply with a loop as in times.json." |
| 7 | `docs/start/MESSAGES.md:39` | "correct `profile` in `context` first: it is `a3b-pair` or `a3a-pair`" | Already. `a4-pair` is a third right answer. Tried: `a4-pari` gives this message, and the advice would send the reader to the wrong profile. | "it is `a3b-pair`, `a3a-pair` or, for edition 4, `a4-pair`" |
| 8 | `examples/README.md:68` | "Open one in the browser with **Open a file** to step through it." | Already false for program 15: the page refuses it with `"a4-pair" is not an edition 3 profile (a3a-pair or a3b-pair)` (tried on `playground/loom.js`). | Add "(not program 15: the page knows only edition 3)". |

## 2. Should change: M

| # | Place | Quote | Why | Smallest cure |
|---|---|---|---|---|
| 9 | `README.md:7` | "Edition 3, one fixed set of rules and prices, is frozen" | True, but reads as if it were the only one. | "Editions 3 and 4, each one fixed set of rules and prices, are frozen ([3](…), [4](…)): any change to the rules or prices of one makes a new edition." |
| 10 | `README.md:50` | "Edition 3 has no multiplication, no fractions and no text." | True, but in a table "What works today" it says that Loom cannot multiply. The evaluator runs edition 4. | "Edition 4 adds multiplication, division with remainder, shifts and bitwise operations. There are no fractions and no text." |
| 11 | `README.md:36` | "Edition 3 on one page: all expressions and prices" | "All" is all of edition 3; seven operations of the newest are missing. | "all its expressions and prices; [what edition 4 adds](compiler/m2/editions/E4/WORDS.md)" |
| 12 | `docs/start/MESSAGES.md:79` | "`case_of` and rules need `a3b-pair`." | `a4-pair` has them too (tried: `times.json` on `a4-pair` gives 42 for 639/55). | "need `a3b-pair` or `a4-pair`" |
| 13 | `docs/start/MESSAGES.md:40` | "`profile` is missing in `context`, or empty. Write `a3b-pair` there." | If the unknown primitive is one of the seven, this only leads to the next refusal. | add "(or `a4-pair`, for the operations of edition 4)" |
| 14 | `docs/start/RECORD.md:55` | "The price list gives the price of every step" | The list is that of edition 3; steps such as `mul` are not on it. | "the price of every step of edition 3" |
| 15 | `docs/spec/README.md:5` and `:13` | "The multiplication … rules", "The shift and bitwise rules give the paired prices used in …", "Batch 8 covers positive divmod …" | A visitor who looks for the rule of a product lands on trial pages (MUL, SHIFT and BITWISE are headed PROPOSED). `E4/EDITION.md:182-193` says those pages hold for `a4-pair` in nothing and lists differences in price and evidence. The page names no edition. | After line 3, one paragraph: "**The rules in force** are the pages of the frozen editions, [3](../../compiler/m2/editions/E3/EDITION.md) and [4](../../compiler/m2/editions/E4/EDITION.md). For multiplication, division, shifts and bitwise operations edition 4's page counts, not the trial pages below." |
| 16 | `docs/about/DESIGN-EXPLAINED.md:1158` | "except on `a3a-pair` and `a3b-pair`, where every formation makes a new value" | A true quotation of `reference/ocaml/PROGRAM-INPUT.md:85`, which is itself incomplete: line 143 there says the same of `a4-pair`. | After the quotation: "(`a4-pair` too, `:143`)". Better also mend `PROGRAM-INPUT.md:85` (outside my list). |
| 17 | `reference/lean/E4/README.md:131` | "The files of a frozen edition never change again … A slip found in it is mended in the newest edition" | From tomorrow the newest edition is itself frozen, so for a slip in E4 the two sentences contradict each other. | "is mended in the next edition" (and, if meant, say that the rule binds the Lean folder only once a later edition borrows from it) |

## 3. Should be told: S

| # | Place | Quote or gap | Why | Smallest cure |
|---|---|---|---|---|
| 18 | `docs/start/WRITE.md:87` | "You have whole numbers from 0 up … Subtraction stops at 0" | No page of `docs/start` names `a4-pair` or says how to ask for the seven operations. This is the most useful single addition. | "For multiplication, division, shifts and operations on binary digits write `a4-pair` in place of `a3b-pair` as `profile`: [edition 4](../../compiler/m2/editions/E4/WORDS.md). The browser page doesn't run it." |
| 19 | `docs/start/SHEET.md:92` | "`profile` is the set of prices: `a3b-pair` has everything on this sheet, `a3a-pair` lacks …" | True; the third profile is missing. | add "`a4-pair` is edition 4" |
| 20 | `docs/start/RUN.md:15` or `:17` | "To run a file of your own, open …" | A start of edition 4 is refused in the browser. | "The page runs edition 3 only; for edition 4 use the reference evaluator." |
| 21 | `docs/start/MESSAGES.md:62` | "Add, sub and compare go into `prim`." | True, incomplete. | "Add, sub, compare and the operations of edition 4 go into `prim`." |
| 22 | `docs/start/MODEL.md:5` | Page gives the model edition 3 (`:11`, `:86` "There is no multiplication and no division") | Right for what it asks, but the person isn't told that a newer edition would do products directly. | Above the line: "It asks for edition 3, which the browser runs too. Edition 4 also multiplies and divides: [what it adds](../../compiler/m2/editions/E4/WORDS.md)." |
| 23 | `docs/start/CHECK-A-RECORD.md:1`, `:33` | "How to check an E3 record" | Limited to E3, not wrong. Edition 4 replaces E3-h, writes ranges of digits, and `a4-pair` has `meaning_manifest` as well (compare `:19`, "Only `a3b-pair`"). | At the end: "Records of `a4-pair` differ: see [edition 4](../../compiler/m2/editions/E4/EDITION.md) and its [members](../../compiler/m2/editions/E4/MEMBERS.md)." |
| 24 | `playground/README.md:3` | "stepping through runs of Loom, edition 3" | True; nothing says that it isn't the newest. | add "Edition 4 is newer; the page doesn't run it." |
| 25 | `playground/README.md:25` | "Profiles of earlier editions are refused." | So is `a4-pair` (tried). | "Profiles of other editions are refused, also `a4-pair` of edition 4." |
| 26 | `examples/15-divisible-by-three/README.md:11` | "The program asks for edition 4 (profile `a4-pair`)." | True; a reader who wants to step through it isn't warned. | add "The playground doesn't run it." |
| 27 | `examples/README.md:38` | "a machine with three states that call each other, in edition 4" | True; "edition 4" isn't explained or linked on the page. | link the words to `../compiler/m2/editions/E4/WORDS.md` |
| 28 | `reference/ocaml/README.md:92` | Section "Case analysis and rules on edition 3"; suite table `:30-44` | The page never says that the evaluator runs edition 4. No suite there covers it; the set is in the edition's folder. (My run on a Linux build: small set, 457 documents, 914 runs, 914 match.) | "## Edition 4. The profile `a4-pair` adds seven operations ([program start format](PROGRAM-INPUT.md)). Its tests are in [the edition's folder](../../compiler/m2/editions/E4/tests/README.md), not in a suite here." |
| 29 | `README.md:55` | "A second text of edition 3, written in Lean" | True; `reference/lean/E4` exists and isn't mentioned. | "Texts of editions 3 and 4, written in Lean, come with proofs about those texts ([E3](…), [E4](reference/lean/E4/README.md))." |
| 30 | `reference/lean/E4/README.md:5` | "The rules of edition 4 are in one document" | True; doesn't say that it is frozen. | add "It is [frozen](../../../compiler/m2/editions/E4/FREEZE.md)." |
| 31 | `docs/about/WHERE-TO-PICK-UP.md:23` | "The OCaml reference pilots I1 to I4 cover …" | The page names no edition at all, so a person who wants to continue isn't told which rules are in force, nor that a playground for edition 4 is open work. | "The rules in force are the frozen editions 3 and 4 (`compiler/m2/editions`). The playground runs only edition 3." |
| 32 | `docs/about/DESIGN-EXPLAINED.md:1166` | "`a3b` runs edition 3." | True; edition 4 has no suite and isn't mentioned. | add "Edition 4 has its own test set (`compiler/m2/editions/E4/tests`)." |

Lesser, optional:
- `docs/start/RECORD.md:49`: "The second number, or the second part of `requested`, can be `null`". Under `a4-pair` both can be, for a refused `shl` (tried, `[null,null]`).
- `docs/start/MESSAGES.md:15`: `No answer:` can also mean a number above this build's 8,000,000 binary digits (tried, `shl`). "Usually" keeps the sentence true.

## 4. True, no change needed

- `docs/start/SHEET.md:1` title "Edition 3 on one page"; its prices also hold on `a4-pair`.
- `docs/start/MODEL.md:11` "in Loom, edition 3", and `:86`, inside a prompt that is for edition 3.
- `docs/start/WRITE.md:82-83` exercises (power, quotient and remainder): still good exercises.
- `docs/start/LONG-LOOPS.md:76` "can't be an operand of `add`, `sub`, `compare`, `get` or `length`": true; holds for the seven as well.
- `docs/start/RUN.md:48`, `:54`: 13 sets, 936 runs. Rebuilt here: 13 lines `PASS`.
- `README.md:52`, `playground/README.md:7`, `:13`, `:19-20`, `:43-52`: edition 3, counts of the playground's own tests.
- `examples/README.md:13` "15 programs … 30 lines", `:40`, `:62` (08 to 13), `:74` ("except 07, 14 and 15"). The folder, the table and the run agree.
- `examples/07`, `09`, `10`, `12`, `15`: "divisible", "multiply" and so on are mathematics, not claims about the language. Example 15 uses none of the seven operations, and doesn't claim to.
- `reference/ocaml/README.md:5` "Multiplication … shifts and bitwise operations are outside that receipt" (of R2 only); `:66` "frozen B4/G28 report"; `:68-72` candidates; `:92-100` edition 3; `:104` "sealed set of edition 3".
- `docs/spec/README.md:3` "DRAFT": true of the pages in that folder.
- `docs/about/HOW-IT-WAS-BUILT.md:7` "edition 4 settles them": true. `:34` "newest AI models": unrelated.
- `docs/about/DESIGN-EXPLAINED.md` (`:16`, `:63`, `:820`, `:870`, `:1043`) and `docs/about/IDEAS.md`: "proposed", "multiplication", "division" speak of DESIGN.md, milestone B's one-fuel prices or the trial pages. "frozen" at `:1472` is about a slice.
- `reference/lean/E3/README.md`: edition 3 throughout, never called the newest.
- `reference/lean/E4/README.md:120` "843 documents of edition 4's own test set, beside its frozen records": 843 lines in `starts.jsonl`.
- `compiler/README.md`: names no edition (`docs/about/WHERE-TO-PICK-UP.md:12` already calls it out of date).

**Edition 4's own folder: leave every byte alone.** It has no README; `FREEZE.md` will be what a visitor meets.
- `E4/EDITION.md:3` "This page is frozen once a record of the freeze names its hash, and not before": becomes true by the record. E3's page has the same sentence.
- `E4/EDITION.md:182` "When this page was frozen, they differed from it": becomes true.
- `E4/tests/README.md` is silent on the freeze, but is listed in `SHA256SUMS`; no change is needed. Its "knows edition 3 alone" (of `contrib/evaluator-rust`) is true. Counts 457 and 843 agree with the runner and the files.
- `E4/WORDS.md`, `MEMBERS.md`, `DIVISION-PRICE.md`: no statement of status that goes stale.
- `E3/FREEZE.md` says of itself that it never changes, and it doesn't call edition 3 the newest.

## 5. How this was checked

- Read whole: README, `docs/start/*.md`, the shelf's pages, the playground's, spec, evaluator and compiler READMEs, both Lean READMEs, WHERE-TO-PICK-UP, HOW-IT-WAS-BUILT, `E4/tests/README.md`, `E4/WORDS.md`.
- NOT read whole: `DESIGN-EXPLAINED.md` and `IDEAS.md` (searched, passages around hits read), `E4/EDITION.md`, `MEMBERS.md`, `DIVISION-PRICE.md` (heads and hits).
- Searched on all of them: edition 3/4, E3/E4, newest, multipl, divis, shift, bitwise, a3b-pair, a4-pair, frozen, freeze, proposed, "14 of them".
- Ran: a Linux build of the evaluator outside the tree, its 13 suites, the shelf, E4's small test set, and small starts for the messages above. NOT RUN: the playground in a browser (only its `loom.js` under Node), E4's large set, `docs/start/check_pages.py`. That script runs these pages' commands, so run it after editing them.
