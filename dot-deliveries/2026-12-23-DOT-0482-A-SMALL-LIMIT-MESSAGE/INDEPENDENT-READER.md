# 0482 · Independent page-only reader

Evidence: RULES.md and READER-CASES.md only. No checker, implementation, results or other files consulted. The rule is expressly **PROPOSED**. "Message" below means the proposed explicit limit diagnostic on stderr after cleanup; it does not imply the ordinary tool emits no other error output. No exact exit value or exact message string is specified.

| Case | Predicted proposed message? | Attribution and reason |
|---|---|---|
| 1 | No | E3 is expressly excluded, irrespective of arithmetic record cap. |
| 2 | Yes, once | d.r, visit 2, price capacity. Funding is immaterial to this specific capacity fault. |
| 3 | No | A4 planned stop at depth 64; planned stops and stack limits are excluded. |
| 4 | No | Failed transport write alone is excluded. No eligible captured limit is specified. |
| 5 | Yes, once | d.q, visit 1, division buffer limit. Later WriteFile failure does not replace the capture. |
| 6 | Conditional; scope not determined | If the explicit A4 record-width limit includes an outer analysis-closing line, capture d.outer, visit 3, record-width, never the currently active d.inner visit 4. If it is restricted to priced-event records, a structural analysis-closing line may be outside scope and give no proposed diagnostic. The page gives the closing line's owner/visit, but does not explicitly settle structural lines' eligibility. |
| 7 | Yes, once | d.x, visit 1, number-width limit. The subsequent d.y visit 2 record limit does not overwrite the first. |
| 8 | No | Ordinary allowance refusal is excluded. |
| 9 | Yes, once, if the stated record limit is the eligible explicit event cap | d.r, visit 2, record-width. Use the already-assigned visit of the shared counter, not 1 for the copied occurrence. The page does not supply distinct identities for the copies or a wider definition of eligible records. |
| 10 | No | Nonpriced catalogue parse failure is not a stated priced-event number-width/price capacity/division buffer/record-width limit. No eligible limit is specified. |

SOURCE: RULES.md says A4 alone, capture at detection once, actual owning site and already assigned visit, no substitution by currently active inner event, and neither subsequent transport errors nor cleanup replace the capture. Emission is stderr only after cleanup. It explicitly leaves exit and canonical records unchanged.

OPEN: The grammatical scope of "priced-event" in the list of explicit limits is not fully stated, particularly for case 6's analysis-closing record rather than a priced event. If the intended meaning is that all four limit kinds apply to both priced and structural owned records, write that premise explicitly; otherwise identify which record kinds are eligible. The ownership attribution under that premise is already determined. Likewise, no exact formatting, machine limit constants, exit codes, actual cleanup order, or actual implementation behavior can be inferred from these two pages alone.
