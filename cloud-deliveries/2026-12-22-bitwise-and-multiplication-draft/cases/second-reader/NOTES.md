# Notes of the second reader

Line numbers are file lines. E3 = compiler/m2/editions/E3/EDITION.md. "Chose" says what reader2.py does.

## A. The pages contradict each other

**A1. A computed zero divisor has two possible names, and one classifies it as positive.**
B8-RECORDS 19 and 21: at width one the divisor's identity is compared with the canonical zero identity, "which exists even when no zero node was admitted or built". E3 59: with no catalogue zero, "the first computed zero takes ["formed",k]".
Smallest case: programs/computed-zero-divisor (7 divmod (5-5), no 0 in the pool). Under E3's names the divisor is ["formed",1], unequal to ["canonical","natural-zero"], so the literal identity test sends a zero to the positive arm (divide by zero, w=107 instead of 8).
DIVMOD-ZERO 7, 11 also puts the canonical zero in the quotient slot, so one run would hold two zeros of equal content under two names, against E3 13/59 (unique content).
The edition must say that every zero, seeded or formed, gets the canonical identity, or that the test is on content. Chose: classify by value; both seeded and unseeded starts give (8,3) and ⟨0,7⟩.

**A2. Wrong kind: which cases are admitted?**
WRONG-KIND 3 admits only naturals, tuples and `option.none` and says other combinations are "refused before execution"; WRONG-KIND-B8 7 and B8-RECORDS 13 likewise name only the admitted none. E3 24, 32, 45: "Every case contributes one."
Smallest cases: the *-case-tuple starts, and programs/divmod-of-a-case (compare yields order.2, then divmod). Chose E3's rule, as the task states: request (3,0), result none.

**A3. E3 itself excludes what a4-pair adds.**
E3 11 says to reject divmod; E3 15 limits `prim` to add, sub, compare; E3 9 fixes the descriptor digest and two profile names. E3 53 says "Natural arithmetic alone measures after work funding", with S only for Add and Sub. An edition for a4-pair has to replace these sentences, not just inherit E3. Any start here is a witness.

**A4. "S" means different things.**
SHIFT 64 and BITWISE 17: every member of S occurs. DIVMOD 27: S is only "a sound enclosure", and its members are construction totals (3 tuple cells included), not widths.
Brute force over operands below 40 confirms the claim for add, sub, mul, shl, shr, and, or, xor, and that c is always in S. For divmod, smallest unattained member: widths (3,2), S=[5,7], but 7 never occurs. So divmod-7-3-W (C=6) records D=[0,1], undetermined, although no operands of those widths can fall short.
Sound, but not tight. Chose the page's [5,R].

## B. Undecided for a compiled edition

**B1. Order of names when one divmod commits several new nodes.**
E3 59 has one counter advancing on committed misses, written for one new node per Commit. The positive arm forms q, r and the tuple in one Commit. DIVMOD 29 says "stage both naturals and tuple"; DIVMOD 15 (short arm) emits the remainder first, then zero. No page assigns the ordinals.
Smallest cases: 5 divmod 2 (q=2, r=1, both new: which is formed,1?) and 3 divmod 2 (q=r=1: is the second a hit within the same Commit, and is there one `interned` flag or three?). Does not affect answers.json.

**B2. Encoding of S and D pieces.**
SHIFT 105 and BITWISE 96 coalesce "overlapping" pieces and preserve gaps; adjacent integers are neither. SHIFT 69 itself writes the adjacent-looking {1} ∪ [1,2] as [1,2] (there they do overlap).
Smallest cases: mul 2·3 has S={3,4}, two points or [3,4]? shl with a=1, b=2, C=2: images {0} and [1,2] are disjoint but adjacent, two pieces or [0,2]?
Chose: only pieces sharing an integer merge; two-point sets (MUL 13, E3 53) stay two points, and equal image points become one.

**B3. Record form of the shl certificate.**
SHIFT 60, 72: the refusal carries (row, b, W) instead of w, an unevaluated deficit and tagged endpoints a+2^e+δ. E3 51 only covers "a known request (w,c)"; E3's one null `requested` (E3 124) belongs to before-quote. No key names or byte form are given.
Smallest case: shl of 1 by 4 (b=3) with W=1 left. SHIFT 76 even fixes a mixed form: endpoints not certified above C are written out as numbers, others stay tagged.
Chose: request and deficits [null,null]; S and D as evaluated integers (at most 201 digits here).

**B4. The certificate threshold depends on W, not on size.**
Exact w is required up to b=β(W)+1 (SHIFT 60). For shl of 1 by 4, W=1 gives a certificate and W=2 gives an exact w; these are different private records for the same operands.
At W=2^64-1, b=65 the exact w exceeds 64 bits (R alone is at least 2^65), and SHIFT 56, 74 call overflow a build fault. So 64-bit work fields are not enough even though the answer is a refusal.

**B5. The hold stage on rows with no size pass.**
SHIFT 61 on b>β(a): hold (w,0), no size pass, then a construction check. E3 53 always measures after the hold, and E3 124 keeps "sizing where applicable".
Smallest case: shr of 1 by 2, C=0. It ends at ConstructionCheck with a live work hold but no size fragment; c comes from the headers. The edition should list this sequence. Chose ConstructionCheck.

**B6. Pair rows and sized rows inside one operation.**
divmod is refused at PairCheck for a<b or d=0 (DIVMOD 15, 29; DIVMOD-ZERO 21), at WorkCheck or ConstructionCheck otherwise. For b=1 the headers already give c=a+4 (DIVMOD 9), yet the row still takes the funded arm and size pass. Clear, but easy to get wrong.
Smallest cases: 1 divmod 2 (short) and 1 divmod 1 (funded). Chose exactly that; S and D are null on the pair rows.

**B7. Origins for divmod.**
DIVMOD-ZERO 11 attaches the quotient slot to the canonical zero, which no paid event produced and which may not be in the catalogue. E3 65 requires written position producers for quoted positions; E3 does not say what origin a later `get` of field 0 should report. The same question arises for the fields q and r, which share one Commit.
Smallest case: get(divmod(7,0),0). Does not affect answers.json.

**B8. B14 for the new operations.**
E3 112 applies the let-peeled "operand is an analysis" screen to Add, Sub, Compare, get and length only. Whether mul, divmod, shifts and bitwise operations join is unstated.
Smallest case: mul(case_of ..., 1): exit 2 or run? No supplied start contains case_of.

**B9. Host-stop names.**
B8-RECORDS 31 has after_full_hold and after_commit only; E3 122 adds before-quote and spells them "hold" and "commit". The spec pages give no before-quote rule for the new rows. Chose E3 throughout.

## C. Reading choices in answers.json

- **C1. before-quote:** the interrupted event quoted nothing, so `request` is that of the previous event ([1,0], the second literal) and deficits are [0,0]; `phase` is HostStop. E3 124 itself records null for the stopped event, so a reader reporting that would give [null,null]. Affects the 7 *-stop-before-quote starts.
- **C2. hold and commit stops:** request is the full pair, deficits [0,0], phase HostStop (E3 122), also where the event did commit.
- **C3. null and singletons:** on a sized work refusal, request c is given only when S is one point, and deficit c only when D is one point (MUL 13). So deficit c can be 0 while request c is null, e.g. mul-1-5-W. DIVMOD 27 and BITWISE 61 agree.
- **C4. wrong kind and pair rows:** S and D are null (WRONG-KIND 13, DIVMOD 27).
- **C5. paid on an interruption after Commit** includes that event, and `linked` keeps its sample (LINKED-EXACT 5).
- **C6. visits** are counted at the event across the run (E3 3); only fourth-power selects visit 2, which is the outer call.

## D. Checks made on this reading

sanity.py: E3 134's MixA figures (24,2) for 1+1 and (28,2) for a same-width compare are reproduced; c lies in S for all operands below 40; the certificate inequality holds for W<300 at a in {1,2,7}. These check the reading against the pages, not against any implementation.
