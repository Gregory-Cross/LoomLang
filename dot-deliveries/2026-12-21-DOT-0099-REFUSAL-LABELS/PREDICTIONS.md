# Predictions recorded before executing the checker

UTC: 2026-12-21T15:41:59.942715+00:00

PROPOSED. Ten constructed positive pairs pass. The mutations are pre-labelled below.
'Bare' intentionally omits row and byte bindings; 'whole' means exact equality to the separately constructed synthetic changed stream, not the project gate.
Source-selection population: 186, select 10. Per stream: at most eight lines.

| Case | First result | Bare detector | Whole changed bytes equal |
|---|---|---|---|
| pair-114 | accept | accept | True |
| pair-115 | accept | accept | True |
| pair-116 | accept | accept | True |
| pair-117 | accept | accept | True |
| pair-118 | accept | accept | True |
| pair-119 | accept | accept | True |
| pair-120 | accept | accept | True |
| pair-121 | accept | accept | True |
| pair-122 | accept | accept | True |
| pair-123 | accept | accept | True |
| a5-earlier-byte | preceding records | preceding records | False |
| a5-bool-visit | site or visit | site or visit | False |
| a5-wrong-axis | wrong refusal record | wrong refusal record | False |
| a5-second-field | wrong refusal record | wrong refusal record | False |
| a5-earlier-fragment | earlier fragments | earlier fragments | False |
| a5-noncanonical-line | site or visit | site or visit | False |
| a5-later-projection | accept | accept | False |
| a5-later-suffix-absent | accept | accept | False |
| a6-exchanged-target | earlier source | earlier source | False |
| a6-exchanged-fixture-key | row fixture_key | accept | True |
| a6-exchanged-source-label | row source | accept | True |
| a6-exchanged-entire-actual | preceding records | preceding records | False |
| a6-wrong-axis | wrong refusal record | wrong refusal record | False |
| a6-missing-event | missing event | missing event | False |
| a6-wrong-site | site or visit | site or visit | False |
| a6-observer-in-record | earlier observer | earlier observer | False |
| a6-observer-in-selection | row observer | accept | True |
| a7-just-delete | missing event | missing event | False |
| a7-not-commit | missing report | missing report | False |
| a7-altered-batch | missing report | missing report | False |
| a7-altered-reading | missing report | missing report | False |
| a7-altered-observer | missing report | missing report | False |
| a7-altered-unchecked-context | accept | accept | False |
| a7-bool-visit | site or visit | site or visit | False |
| a7-later-projection | accept | accept | False |
| a8-retained-reader | reader suffix | reader suffix | False |
| a8-replaced-reader | reader suffix | reader suffix | False |
| a8-altered-prefix-same-count | preceding records | preceding records | False |
| a8-same-prefix-wrong-healthy-reader | synthetic healthy binding | accept | True |
| a8-omit-projection-too | preceding records | preceding records | False |
| a8-observer-in-selection | row observer | accept | True |
