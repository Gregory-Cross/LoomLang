# Verdict on the five changes

Written with parts 1 to 6, before the building. Changes 1 and 2 are now built, tested and proved in Lean: see [REPORT.md](REPORT.md). No verdict changed.

| Change | Verdict | Why, in one line |
|---|---|---|
| **1** · one sweep a round | **BEFORE THE FREEZE**, with one sweep less than the reader wants: **γ = 2B + 2K(B+1) + 2b + 3** | proved for all naturals; two thirds of a long division are steps that nobody needs |
| **2** · nothing twice | **BEFORE THE FREEZE**, as a yes of its own | halves products and the rest of a division; breaks no promise; a product can then also end for lack of storage |
| **3** · shorter lines | `L`: before the freeze, along with 1. The repeat and the decimal form: **LATER EDITION**, for all rows at once | edition 3 writes the same and is frozen |
| **4** · digits nobody can read | **LATER EDITION**, together with `compare` and `tuple` | under 0.5 % in most programs, and five rules in place of one |
| **5** · shifting 0 | **BEFORE THE FREEZE** if 1 or 2 opens the files, else later | takes away more rules than it adds |

**Is division priced too high? Yes.** 200 by 100 digits: the draft counts 61,813 steps, multiplying back and adding the remainder 21,004, our division 21,009. It is always the check plus 5.

**The crux.** A sweep that shifts and adds is one step for each place. It is the column of `add` that edition 3 sells for one step: one kept digit, one digit of the divisor, one carry, one digit written. The draft's page says "at most one digit of n **or** d" for a step. That must become "one of each", as `add` needs too. Whoever insists on the old words pays 2 steps more for a whole division. ([2-STEPS.md](2-STEPS.md), with a machine that took 1,772,520 divisions step by step)

**What programs gain** ([5-PROGRAMS.md](5-PROGRAMS.md)), in percent of all work:

| | 1 | 2 | both |
|---|---:|---:|---:|
| modular power, 256 digits | 50 | 49 | 74 |
| gcd, 256 digits | 40 | 34 | 54 |
| trial division near 10^5 | 41 | 30 | 51 |
| cutting planes, coefficients of 64 digits | 20 | 43 | 53 |
| cutting planes, coefficients 0 and 1 | 1–2 | 0–1 | 0–2 |

**What it reopens.** The owner decided on 2026-12-22 that a division costs "the exact count of Dot 0293". Changes 1 and 2 need a new yes for that. Change 2 also needs one for the proposed row of `mul` in DESIGN 15.12. ([1-DECISIONS.md](1-DECISIONS.md))

## The strongest case for freezing the draft as it is

1. **It is right.** No reader has found a wrong meaning, price or record. The price is the exact count of a schedule with a proof. "Too high" is no fault: a price is a unit, not a time.
2. **It has been read and tested:** two independent evaluators, 552 documents, tens of thousands of drawn runs, over a thousand planted faults, a Lean text. Any change of a price makes the evidence for two rows void: descriptor, both evaluators, records, planner, runtime, Lean, and all reviews of the changed bytes.
3. **A later edition can lower prices** without harm to old records. "For ever" binds edition 4 only.
4. **There will always be a better count.** I found two while checking one. If each opens the page, nothing is ever frozen.
5. **Small programs don't notice.** The shelf gains 0 to 4 percent.

**Why I still say change it.** To 3: a second price list for the same operations is a second profile that every build carries for ever; that is the dearest place to fix it. To 4: there is a natural end, and ours reaches it: a division costs what checking it costs, and no pass is made twice. To 2: the void evidence is of two rows out of 41, and the freeze isn't due today anyway: its list still has open points, among them Windows. To 5: the seven operations were added for long numbers.

**If time decides:** change 1 alone brings most of it for division. It alters one term, "3B" to "B", removes the skipped steps, and adds no idea to the page.
