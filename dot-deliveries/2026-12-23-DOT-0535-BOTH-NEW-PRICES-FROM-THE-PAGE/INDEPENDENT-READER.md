# Independent hand-price reader (pre-reveal)

Read GUESSES.md, filtered page-only 2-after-1.patch (DIVISION-PRICE and EDITION, no MEMBERS diff), and exactly bound cloud 2-STEPS.md and 4-STORAGE.md only. 2-STEPS SHA 011ac5ab9515d424306d805e091e3dd73e3fafd64bb26bd26735b1c9934988fd; 4-STORAGE SHA bf92ea5068cf209edb9d2f76c78e7779914dea8d36fc9b1887eb3cd60eca5dbe match card. Filtered patch SHA 421665bf8bb8008b5a7638cd23be9aaa80a166d6746c2d339d0073b79426372f. No changed evaluator or answer table inspected; no code execution for arithmetic.

SOURCE new mul: a=bits(x), b=bits(y), bits(0)=1, α=a+b, R=a+b, p=bits(2(a+b+2)), T=R+8p, γ=ab+2R, w=α+R+T+γ, c=bits(xy).
SOURCE funded divmod: B=b+1, K=a−b+1, α=a+b, R=a+4, same p, T=B+K+8p, γ=B+K(B+1)+b+R, c=3+bits(q)+bits(r). Short positive division: T=8p, γ=R=a+4=c. d=0: R3,T0,γ1,c3, p shown but unused, quotient standing zero and remainder existing dividend.

## Ten independent event prices (excluding entry/operand-read costs)

| Operation | a,b | p from bits | R | T | γ | Hand sum w | Result and c |
|---|---:|---|---:|---:|---:|---|---|
| 0×0 | 1,1 | bits8=4 | 2 | 34 | 5 | 2+2+34+5=43 | 0, c1 |
| 1×7 | 1,3 | bits12=4 | 4 | 36 | 11 | 4+4+36+11=55 | 7, c3 |
| 0×13 | 1,4 | bits14=4 | 5 | 37 | 14 | 5+5+37+14=61 | 0, c1 |
| 2×3 | 2,2 | bits12=4 | 4 | 36 | 12 | 4+4+36+12=56 | 6, c3 |
| 9×6 | 4,3 | bits18=5 | 7 | 47 | 26 | 7+7+47+26=87 | 54, c6 |
| 0÷1 | 1,1 | bits8=4 | 5 | 35 | 2+3+1+5=11 | 2+5+35+11=53 | (0,0), c5 |
| 5÷3 | 3,2 | bits14=4 | 7 | 37 | 3+8+2+7=20 | 5+7+37+20=69 | (1,2), c6 |
| 15÷4 | 4,3 | bits18=5 | 8 | 46 | 4+10+3+8=25 | 7+8+46+25=86 | (3,3), c7 |
| 3÷8 short | 2,4 | bits16=5 | 6 | 40 | 6 | 6+6+40+6=58 | (0,3), c6 |
| 7÷0 zero | 3,1 | bits12=4 | 3 | 0 | 1 | 4+3+0+1=8 | (0,7), c3 |

Long rows B,K respectively (2,1),(3,2),(4,2). All long positive even zero quotient/remainder form two new numbered naturals and tuple atomically, widths zero=1; zero-divisor forms only tuple, standing zero and obtained dividend are not freshly formed. If written as unary entry and two local/literal operand reads, add three work units to program total, construction unchanged; selection of operation returns debit exactly its row and available grant minus total. Separate actual start may have other paid prefix.

Independent algebra: product change relative to old two-pass Δw=R−ab, so width1 factor costs +1 including zero, both width2 equality, else lower. Division change relative to patch1's two-pass cloud reserve = K + [B+K(B+1)+b+R]−[2B+2K(B+1)+2b+3] = −(B+Kb). E.g. 0÷1 previous cloud price56 →53, 5÷3 previous76→69, 15÷4 previous96→86. For unchanged page example 13÷3, a4 b2 K3 B3 p5 R8 T46 γ25 α6=85, c7; confirms GUESSES.

## Refusal and wire predictions (balances at event)

- 0×13 with W60,C3: w61, widths-only S={1,4}, deficit image D={0,1}. Quote [61,null], event requested [61,null], deficits [1,null], WorkCheck refusal, no hold/size-pass/digits or event debit; classification undetermined. Actual result width1 would fit, but using zero mark here is forbidden by unchanged S rule. With same W,C4, D={0}, exact deficit0; still no exact construction because S has >1. With W61,C0 the size pass is reached, width1, ConstructionCheck deficit1, release [61,0], requested [61,1], deficits [0,1], no name/digit result/paid event; size ranges full factor widths. With W61,C1 full hold and commit [61,1].
- 5÷3 with W68,C6: S=interval max(5,a−b+4)..R = [5,7], D=[0,1], classification undetermined, requested [69,null], deficits [1,null] and no size pass. S provision deliberately includes impossible 7 at a3 b2, not tightened from actual result. With W69,C5 size pass q-width1,r-width2 and construction6, then refusal [0,1] and release [69,0] without formed result or debit. With W69,C6 commit [69,6].
- 7÷0 W7,C2 pair-known request[8,3], deficits[1,1], work priority, no holds. 3÷8 W57,C5 similarly request[58,6], both short [1,1], no size pass; short with W58,C6 commits.

Size pass ranges for mul: operand1 0..a−1 column then operand2 0..b−1 column. For long div after patch1/2: operand1 a−1..0 dividend then operand2 0..b−1 divisor; no compare/subtract split. Stage and Commit publication digit_ranges=[] (exact member). Short positive row uses operand1 a−1..0 remainder-emission only at Stage; zero has no digit_ranges member. Size pass records construction and ranges (also quotient/remainder widths for long div), not retained digits; no new scratch fields or members. No pass made twice is abstract priced schedule: explicit page allowance for alternate build recomputation at emission means do not record host-dependent operand reads instead of prescribed empty ranges.

Workspace caveat: WorkCheck first, then WorkHold, request bounded workspace before c measured. A build retaining product/quotient may fail storage there and release hold, incomplete not semantic construction refusal; may precede c=0 refusal or scheduled hold stop. No room for workspace is not the logical result-length limit, whose ordering differs. Model cannot manufacture allocator fault from price/width alone. Retained digits are scratch paid by T, not formed values nor observable result digits before Commit. Dividing 0/1 long stores K=1 and B=2; final correction uses low b only, top sign possibly stale; output from low b correct. The prose now defines one n digit AND one d digit per action (rather than either/or); no extra preload action in this candidate schedule. Product bit-pair local arithmetic and p-bit carry fields are assumptions of this abstract unit, not host time or observed memory.

Pre-reveal confidence: all ten formulas determined directly; unknown only whether updated suite changes grants/opaque context words and exact unchanged-document coverage, not the arithmetic equations. No evaluator, expected answers or actual storage behavior examined. No post-reveal adjustment yet.
