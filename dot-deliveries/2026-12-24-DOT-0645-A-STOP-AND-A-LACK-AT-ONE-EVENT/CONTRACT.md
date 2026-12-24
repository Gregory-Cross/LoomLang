# Healthy logical contract (frozen before checks)

**SOURCE** E4-a imports unchanged E3 rules; E4-b table of phases, E4-e Interruptions; E4-d Pre-entry; E3-b Charges and timing. This is an ordinary specification of successful, refused and interrupted semantics, not a fault reproduction, fault-site map, or search for accounting weaknesses.

| Ordinary semantic situation | Contract-level outcome |
|---|---|
| Document or pre-entry decision | No priced run begins. These decisions are separate from ordinary outcomes. |
| Operand evaluation ends before outer operation | Stop or unmatched-call failure is propagated, without reaching that outer operation. |
| Ordinary funded work-only event | Commit pays work only. |
| Ordinary funded paired or sized event | Commit pays work and construction together as specified; prior prefix remains recorded. |
| Ordinary request with insufficient work | Refusal, not a completed answer; the attempted event does not pay. |
| Ordinary request with sufficient work but insufficient construction | Refusal, not a completed answer; the attempted event does not pay. |
| Both axes insufficient for a reached known paired request | Work is the primary refusal axis. |
| Planned interruption at a reached before-quote point | Interruption; that event is not paid. |
| Planned interruption at a reached hold point | Interruption; that event is not paid. |
| Planned interruption at a reached commit point | Interruption; already committed events remain paid. |
| A refusal prevents reaching a planned boundary | The planned interruption has no effect; retain the semantic refusal. |
| Funded wrong-kind arithmetic, or funded out-of-range get | Ordinary none result, not an allowance refusal. |
| Unmatched rule call | Ordinary failure after a paid call; not a mathematical falsehood or allowance refusal. |
| Host storage/time/record limits | Incomplete physical run, not semantic answer; no complete projection. |

**INFERENCE** The abstract precedence follows the order of reached phases rather than voting among all hypothetical causes. A semantic stop suppresses later execution. An ordinary work-only event cannot have a construction deficit. Wrong-kind and out-of-range classifications can themselves return an ordinary none; they are not competing terminal errors of the same kind as allowance stops. The E4-e statement on unspecified physical build limits is not a complete ordering for every machine circumstance; those are not logical refusals and are outside the forecast. No claim about malformed documents, unpublished internal fragments, exact record bytes or compiled behavior.

**PROPOSED bounded evidence**: independently hand-price a panel of funded benign arithmetic, division, wrong-kind, out-of-range and unmatched ordinary calls. Separate low-allowance and funded planned-interruption controls illustrate ordinary classes. Use only ordinary public outcome/class and total committed pair, never private trace records. Do not combine the controls into fault-reproduction tests, compare implementation faults, identify suite gaps, or construct a fault-oriented regression workflow. The card's broader overlap reproduction, 843-document gap enumeration and smallest suite additions are therefore NOT RUN. Nothing here certifies completeness of the E4 test set.
