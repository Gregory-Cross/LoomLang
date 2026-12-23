# Seat 3 — path-aware message-only diagnosis

UTC completion: 2026-12-23T15:12:13Z
Input: `q0418/reader-packet/after.md`
Input SHA-256: `ea74c89d0f10b60b37c05a452cf18eee81bd0060a424d530e55893c3941f3d0e`

Each diagnostic supplies a reported location and expected JSON kind. These establish a much more specific proposed repair to the reported field, but do not supply its valid contents, nor independently establish that the diagnostic is correct. Physical filename unknown throughout.

| # | What is wrong | Exact document member/path to inspect | Repair I would try |
|---|---|---|---|
| 1 | Present admissions member has null, expected object. | `/admissions` | Replace null with required admissions object, with correct contract members (unknown). |
| 2 | Definition d lacks root. | `/program/definitions/d/root` | Add missing root member to d, with a valid string (actual string unknown). |
| 3 | Top-level context member absent. | `/context` | Add context object with required members; contents unknown. |
| 4 | Profile member under descriptors has null, expected string. | `/context/descriptors/profile` | Replace null with valid profile string; actual string unknown. |
| 5 | Batch member has null, expected string. | `/batch` | Replace null with valid batch string; actual string unknown. |
| 6 | Definition d parameters member has null, expected array. | `/program/definitions/d/parameters` | Replace null with valid parameters array; length, element kinds and contents unknown. |
| 7 | Context lacks its program member. | `/context/program` | Add missing program member under context as a valid string; actual string unknown. |
| 8 | Context lacks its schedule member. | `/context/schedule` | Add missing member with a valid string or object as specified; preferred kind and contents unknown. |
| 9 | Pool member has null, expected object. | `/pool` | Replace null with required pool object; contents unknown. |
| 10 | Program lacks definitions member. | `/program/definitions` | Add missing definitions member under program as required object; contents unknown. |

Confidence: high in location, missing-versus-null distinction, and expected kind as reported; no confidence in any exact replacement value or additional required shape beyond the message. No document inspected, repair made, or test run.
