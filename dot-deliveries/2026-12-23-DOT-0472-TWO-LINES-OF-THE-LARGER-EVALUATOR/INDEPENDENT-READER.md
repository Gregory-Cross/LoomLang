# 0472 independent page-only reader (frozen)

Read only READER-PAGE.md, not source, author results, starts' raw records, logs or other documents. The supplied cases concern a diagnostic build cap of 8 bits, not the actual 8,000,000-bit build limit.

Calculation: a=b=m=8, x+y=256 has width 9. 2(a+b+2)=36, whose width is 6. Add quote W=8+8+9+4*6+2*9=67; C=9. Entry and two reads cost (3,0). The full sufficient allowance is therefore (70,9), conditional on the given formulation.

| Start | Refusal/stop and precedence | Exit/output class | Target event line / projection | Add Commit? |
|---|---|---|---|---|
| W69 C9, none | After entry+reads remaining (66,9), only work insufficient by 1. Work allowance refusal precedes width limit. | Normal allowance-cut report, rather than nonzero build-limit exit. Predict ordinary report exit (likely 0; number unspecified). | Predict target refusal evidence line and public refusal projection; no build-limit diagnostic. | No |
| W70 C8, none | Remaining (67,8), work exactly sufficient; construction insufficient by 1. Construction allowance refusal precedes width limit. | Normal allowance-cut report; likely ordinary report exit, not specified. | Predict target refusal evidence line and public refusal projection; no build-limit diagnostic. | No |
| W70 C9, hold stop | Remaining (67,9) covers both axes; explicitly scheduled hold stop before Commit wins over width limit. | Controlled schedule stop, ordinary stop record rather than nonzero build-limit exit; exact code not given. | Predict target pre-Commit stop evidence and public stop projection; no build-limit diagnostic. | No |
| W70 C9, commit stop | Sufficient to quote; would produce width 9 > diagnostic maximum 8 before committing. Build limit wins and post-Commit schedule cannot fire. | Nonzero exit; outside-record diagnostic giving limit, add site and visit 1. Not an allowance cut or controlled post-Commit stop. | No target event line and no projection following the build limit. Earlier entry/read lines are not contradicted. | No |

The first three cases are predictions for a normal record-producing refusal/stop path. Strictly, the page establishes priority, absence of Add Commit and absence of the competing build-limit stop; it does not positively state the exact event-line/projection schema for refusal or scheduled hold interruption. Thus the presence predictions for those three rely on the contrast with the specifically recordless build-limit path. Likewise, the numeric exit codes of ordinary refusals/interruptions, literal site identifier, exact diagnostic spelling, whether the held grant gets released, terminal balance/record contents, and handling of earlier lines are not all supplied. In the fourth case the nonzero/recordless limit behavior *is* stated. No actual run inferred; no production cap claim.

Input binding:
ad3a56f4fc49870c8d9817ffb0ce51c85ab624fec81184b4d491ea57d903684e  q0472/delivery/READER-PAGE.md
