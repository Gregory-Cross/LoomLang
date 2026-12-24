# 1 · Where today's counts come from

SOURCE unless marked. "Decided" means: tagged `[decided]` in DESIGN or listed in DECISIONS with an owner record. The records are private; I saw only their names.

| What | Where | Standing | By whom |
|---|---|---|---|
| A price has the parts α + R + T + γ; γ pays the scheduled work, "including any additional pass required to determine exact construction" | DESIGN 15.6 | proposed | team |
| Check work first, then measure the exact size, then commit everything together | DESIGN 15.12, DECISIONS 2026-11-22 | **decided** | owner |
| The unit is the binary digit of a number | DECISIONS 2026-12-22 | **decided** | owner |
| New prices depend only on validated sizes and on fields already recorded | DESIGN 15.12 | **decided** | owner |
| **Price of division: "the exact count of Dot 0293", named by the digest of its report** | DECISIONS 2026-12-22, DESIGN 15.12 | **decided** | owner; the count is by Dot, who called it "PARTIAL … not an adopted tariff" |
| Its formula in DESIGN: B, K, R = a+4, T = B+8p, γ = 2B+2K(3B+1)+2b+3 | DESIGN 15.12 | proposed, though it spells out the decided count | team |
| Product: R = a+b, T = 8p, γ = 2(ab+R) | DESIGN 15.12, `MUL.md` | proposed | team |
| "One size pass and one emission pass account for the two scans … Reuse that workspace between passes" | DESIGN 15.12 | proposed | team |
| R+1 steps for `and`, `or`, `xor`; R steps for a short division; the range of a refused division; no room for a division; the order quotient, remainder, tuple | FREEZE.md of the draft, "the five decisions of 2026-12-23" | decided according to the draft. **Their rows in DECISIONS are still missing**, as FREEZE.md says itself | owner |
| "γ of a division by a positive number is the exact count of the steps that its schedule reserves" | DIVISION-PRICE.md of the draft | decided according to the draft | owner |
| Digits read are shown as ranges | DESIGN 15.9, DECISIONS 2026-12-22 | **decided** | owner |
| `L`, the decimal form, the repeat in the Commit | MEMBERS.md of the draft; the repeat and the decimal form come from edition 3 | proposed for edition 4 | team |
| `add` and `sub` pay each column on both passes | freeze of edition 3 | **decided and frozen** | owner |

**How the three sweeps came about** (SOURCE, `dot/0293-a-fair-price-for-division`). The older page `DIVMOD.md` had a rounds of shift, compare, subtract. Dot was asked for a fairer price and removed the rounds that can't subtract. The report proves that its schedule is right and that its count is exact. It doesn't ask whether shift, compare and subtract have to be three sweeps, and it lists one alternative only, division by words. So 3B+1 was inherited, never derived as necessary. INFERENCE.

## What each change reopens

| Change | Reopens | Leaves alone |
|---|---|---|
| 1 | **the decision of 2026-12-22 on the price of division**, since that names one report. Also the exact ranges that a record shows for a funded division | the principle "exact count of the schedule"; the unit; the short division; construction; every other row |
| 2 | the same decision, and the proposed row of `mul` in DESIGN 15.12 with the sentence on two passes | "work first, then the exact size, then commit"; `add` and `sub` |
| 3 | nothing decided for edition 4, but the form of a line that edition 3 has frozen for its own rows | the decided ranges |
| 4 | nothing decided. The proposed sentence "α prices the arguments" gets another meaning | – |
| 5 | nothing decided. DESIGN 15.12 already says "For a **nonzero** left shift the required digit count is the input width plus the shift amount" (proposed) | "A huge shift left has no answer of its own: the size of the result is priced first" (decided). The size of 0 shifted is 1 |
