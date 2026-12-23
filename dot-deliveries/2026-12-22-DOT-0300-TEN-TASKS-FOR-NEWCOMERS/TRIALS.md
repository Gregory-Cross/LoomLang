# Two self-trials (author, not independent review)

**SOURCE**: frozen prompts in TRIAL-PROMPTS-R0.md; all line references refer to the exact pinned inputs. **INFERENCE**: the trials are desk derivations and finite arithmetic checks; no trace obtained from Loom and no unrelated source read. **NOT RUN:** a newcomer using a fresh assistant, native compiler, contributor code, independent review.

## Trial 1 — E01, evidence map
The prompt gives five rows but REFERENCE has many proposed obligations. I first used QUESTIONS as the five-row index (rather than choosing five arbitrarily from REFERENCE). The question “whether the named evidence closes that gate” could misleadingly invite judging evidence in a linked document that is not an input. In fact the provided text establishes neither a receipt nor closure. Revised prompt requires separate columns for evidence demanded, supplied by these inputs, and gate disposition, with the supplied column constrained to those documents only.

| Dependency | Question | Discriminating evidence sought | Supplied here and disposition | Source |
|---|---|---|---|---|
| P5 | All 46 starts, including pre-entry and G21; compare wrong-kind and paid form | Matched reviewed captures for both observers and funded index/zero/hit cases | Demand only; closure NOT ESTABLISHED | QUESTIONS 7; REFERENCE 9, 18 |
| E2 closing | Are changed bytes reconciled against predecessor pin? | Exact descriptor and reviewed P2/S2/P5 evidence; preserve earlier captures | Demand only; closure NOT ESTABLISHED | QUESTIONS 8; REFERENCE 7, 10 |
| Before reference capture | Which reviewed implementation binds reports and interruptions? | F/off pair for actual fresh constructor and equality operands, with identical inputs | Proposed controls; closure NOT ESTABLISHED | QUESTIONS 9; REFERENCE 11–13 |
| Reference runs | Both observers, mixed records, resource and storage exits | Independently captured full suffix, access and incomplete evidence | No run here; closure NOT ESTABLISHED | QUESTIONS 10; REFERENCE 14–16, 23 |
| Image and cleanup runs | Exits and live frame/ticket bounds | Clean/omission captures, separate bound and plant binding | Demand only; closure NOT ESTABLISHED | QUESTIONS 11; REFERENCE 21 |

QUESTIONS 3,13 expressly put closure on hold; REFERENCE 23 says no patch or run is included. No implication that the missing evidence is unavailable elsewhere.

## Trial 2 — E02, settled balance
**SOURCE**: BYTE-CASES 52–67; OBSERVATION 55–66 distinguishes committed debits from uncommitted events within hypothetical windows. The twelve Stop rows are predicted cases (BYTE-CASES 3).
**INFERENCE**: starting allowance is reconstructed as Paid + Available if Available is the settled pair. At hold, the source says the reserved pair is restored before projecting. Adding outstanding to that sum would count it twice. My starting credit reconstruction is not independent of these predictions; it is an internal consistency test, not confirmation of a run.

| Form | Boundary | Start (inferred) | Paid | Outstanding before release | Selected paid | Available after cleanup | Selected event paid |
|---|---|---|---|---|---|---|---|
| plain | before quote | 4,0 | 2,0 | 0,0 | 0,0 | 2,0 | no |
| plain | hold | 4,0 | 2,0 | 1,0 | 0,0 | 2,0 | no |
| plain | commit | 4,0 | 3,0 | 0,0 | 1,0 | 1,0 | yes |
| ruled | before quote | 3,0 | 2,0 | 0,0 | 0,0 | 1,0 | no |
| ruled | hold | 3,0 | 2,0 | 1,0 | 0,0 | 1,0 | no |
| ruled | commit | 3,0 | 3,0 | 0,0 | 1,0 | 0,0 | yes |
| addition | before quote | 27,1 | 3,0 | 0,0 | 0,0 | 24,1 | no |
| addition | hold | 27,1 | 3,0 | 24,1 | 0,0 | 24,1 | no |
| addition | commit | 27,1 | 27,1 | 0,0 | 24,1 | 0,0 | yes |
| tuple | before quote | 5,2 | 2,0 | 0,0 | 0,0 | 3,2 | no |
| tuple | hold | 5,2 | 2,0 | 3,2 | 0,0 | 3,2 | no |
| tuple | commit | 5,2 | 5,2 | 0,0 | 3,2 | 0,0 | yes |

The initial prompt asks to “verify conservation” using already supplied balances. That alone can be tautological: infer start separately per row and every row passes. Revised E02 fixes the start from the before-quote row and carries it unchanged through hold and commit. It asks for a planted wrong row (alter available at hold by subtracting the reservation) which must fail. Also clarify that outstanding at stop is *before* cleanup, final balance *after*; the table column meanings come from the description, not a proposed record encoding.

**Expected independent check:** 12 equalities (three per four groups), four selected-commit deltas, four deliberately incorrect hold rows rejected. See check-trials.py, trial-check.log for execution.
