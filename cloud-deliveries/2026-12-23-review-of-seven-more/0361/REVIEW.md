# 0361 · One library of 78 definitions for integers and fractions
**PASS WITH NITS.** The 24 public definitions gave the right answer or the documented refusal in every comparison, and extract.py never gave a wrong part. The faults are in the page: the hand copy it tells the user to make can silently change numbers (finding 1), and testing an answer for refusal in the obvious way loses good answers (finding 2). Apply both patches before anyone builds on the page. The price bounds are true and of no practical use (finding 4).

## What can be relied on
- SOURCE: the definitions as in LIBRARY.json (78 definitions, 2643 sites) for signed integers and reduced fractions of any size tried (integers to 3,300 bits, products and quotients to 1000), all refusals of the page, for every public name.
- SOURCE: extract.py as a copier from this library.
- With patch 0001, adding the part to an existing program. Without it, only if none of the user's definition names and pool labels occurs in the part.
- Not as a source of grants, except through the measured table in patch 0002.

## Findings
**1. Copying by hand can give a silent wrong number (page; severity: high for users, no fault of the library).** The page says "Copy its definitions/pool/declarations into your graph". The part brings private names without a prefix: diff, mixed, mulmix, nmul, ladder, packneg, divpp, divpn, divnp, divnn, checkpos, checkneg, check_core. Smallest example, run on the evaluator: a user who has diff(x,y) = zrow.0(x−y) and keeps it gets sub(2,5) = `zrow.0(0)`; right is `zrow.1(2)`. If the library's copy wins instead, the user's own diff(2,5) returns `zrow.1(2)` in place of `zrow.0(0)`. Own `mixed` = pair: add(5,−3) = `⟨5,2⟩`. Own pool label two = zrow.0(2): frac_add(1/2,1/3) = `option.0(⟨⟩)`, which is not even a fraction refusal. Two labels for one value (own n1:1 beside one:1) are refused loudly. Fix, PROPOSED: patch 0001 adds `--into MINE.json` to extract.py: it refuses a second definition of a name and a second count of a choice, and matches pool entries by content. Ran: 4 collision programs right, 2 conflicts refused, 24 programs with permuted pool labels (one per public name) right; the output without `--into` is byte-equal to the old on two samples. It also names private definitions that were requested, which today happens without a word (`extract.py LIBRARY.json ladder …` exits 0).

**2. Answers of three shapes, and no word on how to test them (page; medium).** Integer names return bare values, frac_ names qout.0(value), and frac_gcdpublic a bare natural, although the page says "qout.0(value) is success". A case analysis outside its choice returns option.0(empty) and skips else, so the natural test for refusal turns a good answer into the refusal. On the evaluator: `case_of frac_gcdpublic(6,4), qout, 0 -> v, else 99` gives `option.0(⟨⟩)`; `case_of add(2,3), option, 0 -> 99, else 7` also gives `option.0(⟨⟩)`, neither 99 nor 7. Fix: a table of calls, answers and refusals, and how to test each (patch 0002).

**3. The author's direct inputs miss 17 losses of a guard (tests; medium; the library itself is right on all of them).** I replaced each analysis on order by each of its arms, one at a time (435 mutants), and dropped the payload test in each rule of the two isint definitions (4 more). Of these 439, 295 are noticed by the author's 7,016 inputs and 5 controls. By reading, 127 of the other 144 cannot change a value (equal arms, a natural below 0, shortcuts such as q = 1, the redundant v test, frac_solve's own final check). The 17 that matter:
- check, r < |b| in all four sign pairs (check_core s32, s84, s108, s188, s214 arm 0): without it check(20,8,1,12), check(8,−8,0,8), check(20,−8,−1,12), check(−4,8,−2,12), check(−8,−8,2,8) return 1. The author's false cases change r alone, so the equation already fails.
- check at b = 0 and mixed signs (s17, s88, s145, s150, s155): check(5,0,1,5), check(0,−16,1,0), check(−5,3,0,−5), check(−5,0,7,−5), check(−5,0,0,−4).
- check, the equation for negative a and |q| ≥ 2 (checkneg s64): check(−4,256,−2,252).
- frac_checkadd s0, frac_checkmul s0 and s6: unreduced a or b with a c that fits; frac_checkmul s18: u = zrow.1(empty) with c = 0/1 (the control exists for checkadd only).
- frac_rawstatus s16, s22: frac_read((zrow.0(empty),1)) and frac_read((1,option.0(empty))).
scripts/proposed.py holds 26 inputs with answers that notice all 17, on the model and on the evaluator. LIMIT: the 4,933 + 6,973 older inputs of 0332 are not in the folder (only their keys), so I can't say whether they notice any.

**4. The stated price is no price a user can use (PRICE, TERMS, page; low).** Every class contains K = (S+1)^(F+2) = 2644^80, about 10^274, and H = 2^K·(…). The bound for fromnat alone has about 10^273 digits, so it can't be written as a grant (a document has at most 8,000,000 bytes). It holds trivially (INFERENCE) and says nothing about which definition costs more. "Exact bound price table" on the page overstates it; the page gives no advice on grants. Patch 0002 rewords it and gives measured work. All numeric prices I could test are right (below).

**5. Small.** The page gives no arities (frac_read takes one pair) and does not say that the first bad argument decides the refusal (both in patch 0002). TERMS repeats "qout.1 zero where applicable; qout.3 singular solve" for all 13 fraction names that return qout; frac_fromint, frac_gcdpublic and the two harmonic names can return neither, and only frac_solve returns qout.3.

## (a) Page alone
PAGE-ALONE.md, written first. My program (mean of three integers, floor division, comparison with a raw fraction; 8 public names) worked at the first run on 4 inputs, one with 41 digits. I had to guess arities, answer shapes and the grant.

## (b) Comparisons
| | calls | wrong |
|---|---|---|
| Model of my own, seed 361: 14,290 calls, 11,037 distinct, 582 to 596 for each public name | 14,290 | 0 |
| of these: small 3,360, edges 3,360, to 70 bits 3,360, malformed 3,840, 330 to 1000 bits 370 | | |
| Every public argument position × 43 bad values × 2 (d.py): 4,386 calls, 4,312 refused, 74 answered (where the value is allowed) | 4,386 | 0 |
| **Evaluator**, values and [W,C] and commits against model and oracle, seeds 77 and 2026: 204 starts, 102 calls for each public name | 2,448 | 0 |
| **Evaluator**, frac_solve: 29 solved, 7 singular (seed 2026 had only refusals there) | 36 | 0 |
| **Evaluator**, large numbers, values only: 400 and 1000 bits for add, sub, cmp, mul, div, neg, size; 3,300 bits (about 990 digits) without mul and div; two fraction calls with 330 to 400 bits | 102 | 0 |

On the evaluator itself: 2,586 calls in all.
Evaluator calls of seed 2026 split 1,271 accepted and 937 refused or 0 (RESULTS.txt by name). Inputs above 1,500 model events were drawn again up to 15 times there, so large fractions are mostly model only.

## (c) extract.py (run, as it is the result)
400 random sets of 1 to 8 names of all 78: permuted names, repeated names, permuted library members, permuted sites inside definitions (same meaning), extraction from an extracted part, and the union of two parts against one extraction: 0 differences. Unknown name, old q_ name, entry not among the names: error, no file. Each of the 78 extracted alone under a unary main: 78 of 78 admitted; 76 returned the model's value and price, 2 stopped at my grant. The part itself is not a start (binary entry), as the page says.

## (d) Input that isn't allowed: answers that look right, most misleading first
1. div(a,0) = (0,a): reads as quotient 0; documented, no refusal mark. 2. check, frac_checkadd, frac_checkmul: 0 for malformed equals 0 for false; documented. 3. frac_gcdpublic(0,0) = 0: a convention the page doesn't state. Nothing else: no malformed value got a number, including zrow of an empty tuple, 3-tuples, 0/2, unreduced pairs, and refusals passed on as arguments.

## (f) Prices
My model computed W, C and events of all 7,016 author rows: 0 differ (5,000 distinct, as the author says; 2,984 in the first set). On the evaluator: the 2,484 calls above in batches, EXAMPLE 162/13, the four programs. mul(9,0) 250/20 against mul(0,9) 223/18 confirmed; 3,000 positive pairs cost the same in both orders.

## Checked that my checks can fail
298 of the 439 mutants are noticed by my inputs on the model; the 17 of finding 3 were built as programs and each differed on the evaluator. Largest difference from EXPECTED.md: I expected 3-tuples or passed-on refusals to slip through; they don't.

## NOT RUN
The author's scripts other than extract.py; the 0332 inputs (not available); fractions above 70 bits on the evaluator beyond two calls; the proof in PRICE.md beyond its size and call graph; linked-exact; a compiled image. The hash bindings were not re-checked. Applying the patches changes files bound in OUTPUT_BINDINGS.json, so the author must bind them again.

Commands (from a scratch folder holding L.json = LIBRARY.json, x/ = extract.py and integrate.py, auth_*.json = decoded comparisons): `cmp.py L.json 361`, `native.py L.json 2026 92 1500`, `solve.py`, `huge.py`, `d.py`, `ext.py`, `collide.py`, `mut.py L.json mut.json REVIEW-CONTROLS.jsonl`, `nmut.py`, `price.py`, `merge_test.py FOLDER`.
2026-12-23T11:14:47Z

Notes on order and limits. Before EXPECTED.md I had also seen the definitions add, mixed, z_isint, z_isnat and z_order_nat, which stand in EXAMPLE-START.json, and the first 900 characters of each of REPORT.md's first 30 lines, more than its headline. In mut.py a mutant that passes 30,000 events counts as noticed (endless recursion); inputs above 12,000 events were left out there: 73 of the author's 7,021 and 66 of my 3,740.
