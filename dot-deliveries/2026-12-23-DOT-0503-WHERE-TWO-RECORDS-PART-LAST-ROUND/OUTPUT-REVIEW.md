# Independent output-only review — 20 cases

**Verdict: PASS WITH NITS for the boundary of the wording, not a verification of the comparator or its byte offsets.** Only 20-outputs.txt was read. I did not inspect either compared file, the supplied start, the implementation or the edition clauses. I cannot affirm that the comparison, reported paths, claimed first byte, line numbers, digest, or clause selection are correct. All twenty end with explicit no-cause language and distinguish equal supplied bytes from a complete/correct run. No explicit verdict that a side is right, a cause is proven, or an invoice is reconstructed was found.

Two recurrent presentation nits:
- “transport” in 11, 13, 17 could be read as the cause of the fault rather than a classification of the comparator's failure to parse a line. Prefer “line not comparable (parse/limit)” then report the exact local observation. A missing LF does not prove a record was ever cut.
- “paid (event_debit)” and “missing (deficits)” can sound like a confirmed debit or actual deficit. The preceding phrase “from this side's record”, the absent markers and “no estimate” help. Prefer “reported event_debit” and “reported deficits”; even present values are not proof of an event. Likewise “left/right step” is reported identity, not proof of correspondence.

The recurring “Consult E3-...” lines are directions to read a clause, not findings about correctness. Their relevance is NOT VERIFIED in this review, and the output should not say they identify the relevant rule conclusively. The start digest explicitly says supplied bytes only. It cannot bind either run to the start. The final instruction to work from the start is an invitation for further checking, not a completed check. For parsed-object labels, “parsed by this tool” is safer than wording suggesting valid E3 records.

## Cases
| Run | Displayed distinction | Output-only assessment |
|---|---|---|
| 1 | 0 versus 0.0 | Numbers by spelling; no numerical or semantic inequality asserted. |
| 2 | 1 versus 1.0 | Same limitation. |
| 3 | 2 versus 2.0 | Same limitation. |
| 4 | 3 versus 3.0 | Same limitation. |
| 5 | 4 versus 4.0 | Same limitation. |
| 6 | 5 versus 5.0 | Same limitation. |
| 7 | 6 versus 6.0 | Same limitation. |
| 8 | 7 versus 7.0 | Same limitation; these eight are one kind of contrast, not eight different duties. |
| 9 | Left EOF, right unmatched object | Correctly says later lines unchecked. EOF need not mean an evaluator omitted a step. “Parsed object” is not a valid-record assertion. |
| 10 | Equal bytes | Explicitly content not validated, no claim that either execution is correct. |
| 11 | Left line not decodable | “Transport” is potential causal label; say parse classification. “As a record object” can imply record validation on right; only parsed-object result shown. |
| 12 | Opposite one-line lookahead matches | Explicitly possible explanations only, and one line ahead. No proof of omission/repetition/swap; coincidence possible. No overclaim. |
| 13 | Missing LF or cut | Missing LF observable; actual cut is not shown. Prefer “missing LF; possible incomplete line”. Same transport-label nit. |
| 14 | Array index absent on one side | Reported sorted path and absence; no causal or validity claim. |
| 15 | Distinct escaped unpaired surrogates | Field comparison is a tool-level representation; not proof that either string is admissible E3 text. Explicitly label parser acceptance as such. |
| 16 | Long digit display truncated, displayed hash prefix | Clearly abbreviated display, not full value. “display sha256” should be labelled prefix of digest and state what bytes were hashed. |
| 17 | Nesting limit (400) | Local tool limit, not an assertion of invalid record or evaluator fault. “Transport” nit; classify as comparison limit. |
| 18 | Same parsed members, spelling/order differs | Restriction to parsed comparison is appropriate; no canonical-wire or E3-equivalence verdict. |
| 19 | Escaped newline in reported step, differing field | No evidence that the reported step identity is true; escape kept visible and distinct from a line break. |
| 20 | Requested pair differs | Reports values from each respective record, no payment or deficit proof. Use reported-field labels rather than “paid/missing”. |

No additional tests run. No private record bodies read.
