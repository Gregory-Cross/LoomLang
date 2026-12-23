# Seat 5 — before

Evidence: message-only packet. Python exceptions identify an operation or lookup, not which document supplied its data. A missing key could be in internal data rather than the user's document. No unique document path is established for any item.

| # | Document path | Mistake established / plausible cause | Member or repair to try |
|---|---|---|---|
| 1 | Unknown | A mapping lookup for `context` failed (notably, this is not evidence that its value was null). | Inspect the mapping expected to contain `context`; if required and missing, add/correct the key with the contractually valid value. Unknown shape. |
| 2 | Unknown | A None value and a string were supplied to addition/concatenation in that order. Which field, or whether missing input or a bug, is unknown. | Inspect the producer of the left operand; supply a valid string if the contract requires one, otherwise guard the operation. Concrete member unknown. |
| 3 | Unknown | Mapping-like iteration via `.items()` was attempted on None. | Inspect the receiver and replace missing/null mapping with the required mapping if appropriate. Do not assume an empty mapping is valid. Unknown member. |
| 4 | Unknown | Identical message to #3; there is no evidence to distinguish the underlying case. | Same diagnostic as #3; unknown member. |
| 5 | Unknown | Mapping lookup for `program` failed. | Inspect expected mapping; if required and absent, restore/correct `program` per schema. Unknown shape or nesting. |
| 6 | Unknown | A string was concatenated with a None right operand. | Inspect the producer of that operand; supply the expected non-null string if required, otherwise handle absence before concatenation. Unknown member. |
| 7 | Unknown | Mapping lookup for `definitions` failed. | Inspect expected mapping; restore/correct key `definitions` if required. Unknown shape or nesting. |
| 8 | Unknown | `len()` was called on None. | Inspect the argument and its contract; supply the required sized value (sequence/string/mapping) if required, or handle absence. Unknown member and type. |
| 9 | Unknown | Mapping lookup for `root` failed. | Inspect expected mapping; restore/correct key `root` if required. Unknown shape or nesting. |
| 10 | Unknown | Mapping lookup for `schedule` failed. | Inspect expected mapping; restore/correct key `schedule` if required. Unknown shape or nesting. |

Uncertainty: high as to paths, user-side cause, and valid replacement values; low as to literal exception operations. I would not alter any document solely on these messages. A field path and schema requirement would separate a malformed document from an implementation defect.

Recorded UTC: 2026-12-23T15:12:25Z
Packet SHA-256: bb46ee59a8f4bf7217e16a883fdc6502bfe91ba636066cab2119b572bc4e47e7
