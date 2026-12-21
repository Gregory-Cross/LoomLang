# 0121 stopped-stdin predictions

Scope: the 48 original regular decoded comparer cases and 12 original contrasts, plus nine one-field matched controls. Preserve all 60 original inputs, expected and modeled comparer records, order and comparer first-check annotations. The completion-capture implications apply to the 48 matrix inputs, not to malformed or separately selected synthetic contrasts. No launcher or native process is run.

## Frozen comparer predictions

The original 48 order is status, marker pair `(final, EOF)` FF/FT/TF/TT, then exact / short-count-only / wrong-digest-only. The ATTESTED arm yields one PASS with row credit and eleven offer exceptions: six `offer-final`, three `offer-EOF`, one `offer-count`, one `offer-digest`. In each stopped arm (INCOMPLETE, CAPPED, MISMATCH) every marker pair yields PASS for the exact binding and FAIL for the two faults: 4 PASS, 8 FAIL, all withheld. Withheld means comparison and conclusion `incomplete`, `row_pass=false`, `first=null`; it does not mean the comparison established agreement.

The twelve contrasts retain, in order: withheld FAIL (`stopped-no-send`), exception (`offer-no-send`), withheld FAIL (`stopped-process`), withheld FAIL (`live-framing`), exception (`launcher-failure`), exception (`offered-wire`), before-decode withheld PASS, exception (`offer-final-missing`), decoded missing-final withheld PASS, unavailable (`unavailable-child`), unavailable (`unavailable-plan`), exception (`capture-stream-final`). A separate wrapper-only unit removes a sentinel first difference without changing cleanup or child reason.

## Frozen writer predictions

All 48 matrix cases supply the completed identity, not merely an equality produced by the comparer. The first inconsistent **required completion guard**, assuming earlier common prerequisites, is:

| `(final, EOF)` | Exact | Short count only | Wrong digest only |
|---|---|---|---|
| FF | sender join | sender join | sender join |
| FT | sender join | sender join | sender join |
| TF | exact stdin EOF | exact stdin count | exact stdin EOF |
| TT | none here | exact stdin count | transferred digest |

A send error, deadline or other off-table premise may stop even earlier; the table is not an observed trace. The table does not replace independent snapshot invariants: the count and digest come from the same written prefix, and a true EOF requires finishing the full send loop. This retains the producer exclusions for isolated bad bindings. Expect 44 matrix inputs excluded by these necessary guards, three exact TT stopped shapes with no contradiction here (not established as launches), and one exact TT ATTESTED shape not excluded by these input guards.

Exactly nine prior `not-established` classifications should be refused by the citation-bound necessary completion condition at zero-based matrix rows 12, 15, 18, 24, 27, 30, 36, 39, 42. FF and FT first conflict at the sender join (six rows); TF first conflicts at EOF (three rows). Removing only the completed field from each of these nine should remove that contradiction, not establish reachability. The stopped comparer defaults an absent completed identity to the spawn identity. All nine matched controls should therefore keep withheld cleanup PASS with the loaded identity still present and equal. No change to any original comparer result is predicted.
