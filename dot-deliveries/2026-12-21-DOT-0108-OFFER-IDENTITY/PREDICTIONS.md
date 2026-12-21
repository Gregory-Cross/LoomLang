# 0108 · Predictions fixed before the check

**SOURCE** — Pinned `compiler/m2/machine/a1_emit.py` 59–97 and `compiler/m2/editions/E1/EDITION.md` 34–42. Here “accept” means that the named `prepare` transform returns, not that a reference reader, emitter, or compiler admits or runs the offer.

**INFERENCE** — The baseline subject is the one canonical `program` object; the baseline offers differ only in the observer literal. The four byte inputs to SHA-256 computations have distinct roles: raw start, serialized subject, serialized offer, and raw edition descriptor. Hashes bind those exact operands in these tests; the fixture key is a text label. Baseline lengths: raw 688, subject 157, ordinary offer 642, linked-exact offer 646 bytes. The exact literal tapes, their digests and expected metadata are fixed in `expected/` and `BINDINGS.json` before the model runs.

In the following table `R`, `S`, `O` are raw start, subject, and offer bytes. The last column lists all expected metadata fields that change (including the three corresponding digest fields); every unlisted dimension stays equal.

| Left → right, both predicted accepted | Bytes that change | Metadata fields that change |
|---|---|---|
| base → whitespace | R | source |
| base → top-order | R | source |
| base → nested-order | R | source |
| base → empty-list | R | source |
| base → linked | O | offer, observer |
| base → swap | R, S, O | source, subject, offer |
| base → grant | R, O | source, offer |
| base → reading-value | R, O | source, offer, key |
| base → reading-absent | R, O | source, offer, key |
| base → unicode-literal | R, O | source, offer |
| unicode-literal → unicode-escaped | R | source |
| base → mixed-good | none | none |
| base → wrong-key-unchecked | R, O | source, offer, key |
| base → key-absent | R, O | source, offer, key |

**INFERENCE** — Guard predictions; early guards take precedence, do not report a later return, and do not consume the second fault as a substitute.

| Predicted refusal | First guard |
|---|---|
| wrong-key-checked (same raw as wrong-key-unchecked, now mixed=true) | 89, mixed key |
| reserved-format | 84, reserved |
| reserved-subject | 84, reserved |
| reserved-observer | 84, reserved |
| nested-duplicate | 67, duplicate key |
| equal-pool | 82, two pool references hold one natural |
| bad-observer | 83, observer |
| nonempty-declarations (mixed=true, matching key) | 90, declarations |
| mixed-and-declarations (mixed=true, wrong key + same nonempty declarations) | 89, mixed key |
| named-mixed (synthetic MIX3 label, mixed=false, old AG01 key) | 89, mixed key |

No would-be refused row supplies a returned subject, offer, or metadata. The two isolated mixed=true faults and the mixed=true success control distinguish the simultaneous-fault row from unconditional rejection or checking declarations first. The nested duplicate repeats the identical value: silently converting its pair stream to a dictionary gives precisely the base object and would miss the refusal.
