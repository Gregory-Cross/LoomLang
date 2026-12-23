# Review of 0383: every small program up to a size, model against evaluator

**Verdict: PASS WITH NITS.** The set is complete for its own grammar, the counts are right, and every purchase repeats here. The nits: DEFINITION.md does not name the forms it counts, and the report's bold first sentence reads wider than the panel. `corrections.patch` mends both.

Paths: S and R as in the brief; DD = the delivery folder; REF = S/ref-base/ref. "Own" means written by me from the edition's page.

## What one can rely on
| Claim | Standing |
|---|---|
| 5, 35, 410, 5525 programs of sizes 1 to 4 (5975) | SOURCE: recounted by listing. Sizes 5 (81640) and 6 (1284305) are right too; I listed them, the author did not. |
| The author's set is the set the grammar describes | SOURCE: equal program by program at sizes 1 to 4, after one reading was corrected (below). |
| 17,988 purchases, all agreeing | SOURCE: all 17988 archived rows are marked as matching, and all 17988 output hashes came out the same on the reference here. |
| The evaluator is right on these programs beyond the fields he compared | SOURCE: my own model predicts more fields, and agrees on every listed program and on his whole panel (below). |
| "No difference up to size 4" says something about branches, else, a second field, recursion, two parameters, or refusals inside a call or an analysis | **No.** None of these is in the panel. |

Use it as a base check of prices, visits, balances and stops for one operation on small values. Don't cite it as coverage of analysis.

## 1. The count and the set
- `python3 -B enum0383.py` was written and run before lister.py was opened (EXPECTED.md).
- The first comparison of the sets failed although all counts were equal: 1, 7, 106 and 1733 programs on each side only, at sizes 1 to 4. Cause: DEFINITION.md names five labels (0, 1, 2, empty, none) and then counts four closed one-site forms without saying which. I took the literal `empty`; the author means the formation `["tuple",[]]`. FREEZE.md says it, DEFINITION.md doesn't.
- With that one form exchanged, the difference is 0 on both sides at every size (`python3 -B setcmp.py DD`). So a count alone would not have shown that two readers meant different sets.

## 2. What the grammar leaves out
Every "no" row has a program in `beyond.py` unless marked. My prediction agreed with the reference on all of them, both observers (44 runs, 0 gaps that differ).

| Part of the language | In the listing? | Smallest program left out (sites) |
|---|---|---|
| literal | 0, 1, 2 only | literal none (1) |
| pool | five fixed entries | large natural (2), tuple in the pool (3) |
| input | 2 only | any other input: NOT RUN as a row, drawn documents only |
| local, let | yes | none |
| tuple | 0, 1, 2 fields | three fields (4) |
| case | c.0, c.1 | truth.1 (2), second declared choice (2) |
| case_of | on c, three layouts | on option (4), else only (3), arms written 1, 0 (5), all arms and else (6) |
| add, sub, compare, repeated child | yes | none |
| length, get | yes, but no get of a second field before size 5 | get of field 1 (5) |
| call | at the top, one argument, one call | inside an expression (4), call of a call (4), two parameters (4), longer callee body (7) |
| self call | no | endless self call with a cut (4), self call by rules (9) |
| rules | heads c.0(x), and x as fallback | nested head (5), head without subpattern (4) |
| unmatched call | only as the whole result | inside a primitive (5) |
| several definitions | main and f | as for call |
| declared choices | c of 2 | second choice (2); count 0 or 1: NOT RUN |
| grants | every pair up to total+1 at sizes 1 and 2; at sizes 3 and 4 only 10000/10000 | one work short at a call (3) |
| stops | every event at sizes 1 and 2; none at sizes 3 and 4 | hold at a get (3): NOT RUN as a row, covered by my census |
| selection | the entry, or the stopped event | an inner event with no stop (2), one never reached (4) |
| side conditions | c.2, unknown local, missing W or C, visit 0, unknown site, a3a-pair | the other rows of the E3-d table and B14: NOT RUN here |

**Main gap inside the listing.** 480 programs of size 4 contain a running analysis, and all 480 take the structural none (`reach.py 4`). No branch, no branch binder and no else is ever used. A branch needs a c-case as subject, so 5 sites. The first rule matches in only 5 programs. The report says part of this in its section "Form frontier"; the table "written/reached minima" (analysis-select at 4) can mislead.

## 3. What the sentence is worth: planted faults
`plant.py` builds a copy of the evaluator with 16 faults of mine. `faultrun.py` runs each on the author's whole panel. I picked faults near the edges, so the share seen is no rate for faults in general.

| Fault | On the author's panel | Smallest program that shows it |
|---|---|---|
| unmapped number gives none, not the else | no byte differs | 5: `case_of(c.1(0); 0: 0; else 1)` |
| wrong written position of an arm in the record | no byte differs | 5: the same with arm 1 |
| get always takes field 0 | no byte differs | 5: `get(<0,1>, 1)` |
| carry lost from bit 4 on | no byte differs | 5: 2 doubled four times |
| linked sample of an inner event gives the final balance | no byte differs | 2: `length(0)`, leaf selected |
| no "unreached" line after a refused ruled call | no byte differs | 3: `f(0)`, W=2 |
| wrong width bound of sub from width 3 on | no byte differs | 3: `sub` on the repeated child 2+2, C=8, W one short |
| subject cuts in the wrong order | no byte differs | 7: an analysis in an analysis, W=1 |
| equal compound content gets a new name | bytes differ, his comparison silent | 3: `add` on the repeated child `<0>` |
| rule variable bound one Commit too early in the record | bytes differ, his comparison silent | 4: `f(c.0(0))` |
| compare from the low bit | only the order of digit reads differs, his comparison silent | 9: 5 against 6 (`lowfirst.py`); 3 with 5 and 6 in the pool |
| three-field tuple priced one low | not in the grammar | 4: `<2,1,0>` |
| second argument replaced by the first | not in the grammar | 4 |
| activation number stays 2 | not in the grammar | 4: `f(f(p))` |
| inner tag of a nested head ignored | not in the grammar | 5 |
| analysis of a built-in choice always gives none | not in the grammar | 4 |

- **His comparison sees none of the 16.** For 13 no byte of any of the 17988 outputs differs; three change bytes that he stored and did not compare.
- The witnesses at 2, 3, 4 and 5 sites are smallest in the listing's grammar for their kind of purchase: INFERENCE from the silent passes and the forms needed. The 9 is from a search over arithmetic and lets; that analyses and calls give nothing shorter is INFERENCE.
- "carry" and "second argument" end in an internal failure (exit 5), not a wrong answer. That counts as seen.
- The sentence can never show: a fault that needs a larger number, a third child, a second call or a branch; a fault under a short grant or a stop from size 3 on; a field outside his normal form (names, interned, payers, binders, activations, holds, accesses, pending frames).
- His own 20 of 22 faults were planted in the model only, not in the evaluator. The report says so.

## 4. Own prediction of the records
`own.py` predicts beyond his form: activation, reference names, interned, each operand with its payer or origin, binder with its binding, holds, commit ordinals, the choice in each structure line, projection accesses.

| Runs | Result |
|---|---|
| every program of sizes 1 to 4: full grant, one short on each axis, one stop | 0 differences |
| his panel, all purchases that enter | 160, 4876, 822, 11052 agree at sizes 1 to 4; none differs |
| every 37th program of size 5, same grants and stops (branches are taken here, 52 refused by B14) | 0 differences |
| 1500 drawn documents outside the grammar | 1227 agree, none differs, 273 did not enter and are not predicted |

The check can fail: with a planted fault it reports 123 differences up to size 3 ("nohit") and 5 ("unreached").
Three repairs were made after a comparison: my reader looked for call arguments in the wrong member; a call stopped before its quote names no arguments (E3-c); and what a call returns is supplied by the call's Commit, also a bare none. The last was my misreading of E3-c, and **only the drawn documents showed it**: in the listing no callee returns a bare none. That is the clearest measure of what the grammar can't see.

## Corrections (`corrections.patch`, passes `git apply --check` in S/b/0383)
1. DEFINITION.md: name the four closed forms, the seven, the five, the heads and bodies of f; say that no literal reads empty or none.
2. REPORT.md, first paragraph: sizes 3 and 4 have one grant, no stop and one selection; no branch or else is taken up to size 4.

## Which inputs belong into the tests
- The 16 witnesses in `beyond.py` (table W) before his hundred. HUNDRED.jsonl has 4 documents of size 4, three with a stop or a short grant, and none of size 5.
- From `beyond.py` (table G): else only; arms written 1, 0; call of a call; two parameters; nested head; failure inside a primitive; selection never reached.
- One new: a callee that returns a bare none, used as a call argument and as an operand of add.

## NOT RUN
Exact diagnostic texts; fragments beyond holds, stage name and commit; pending frames, digit reads and held accounts against a prediction; most rows of the E3-d table; storage and transport faults; a whole pass at size 5; the author's scripts, except lister.py, compare.readplan and compare.norm, imported because they are the result.

Lessons: equal counts do not mean equal sets; compare the sets, and name every leaf form in the definition.
New ideas: PROPOSED: list by what must be reached (a branch, an else, a second field, a second call) and take the smallest program for each, with one-short grants and one stop at every size. At size 5 a branch runs in 660 of 81640 programs, an else in 300 and an inside get of a later field in 25 (`reach.py 5`, my model only), so a selected layer of about a thousand programs would do.
