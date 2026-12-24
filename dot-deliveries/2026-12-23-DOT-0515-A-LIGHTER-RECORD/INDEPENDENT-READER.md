# Independent rule-only reader

I read only blind/RULE.md and blind/THREE.md and encoded the three supplied synthetic rows manually. This is a proposed transport, not an edition rule or a semantic agreement claim.

The light stream (each line ends in LF) is:

```json
[0,{"batch":"B","kind":"demo","observer":"ordinary","start":"S","start_context":{"x":1}}]
[15,{"kind":"demo","value":7}]
[5,{"kind":"demo","start":"T","value":8}]
```

Derivation:
1. Empty preceding context: no field can be copied, so all four bits zero. Keep all original members.
2. The four designated members exist unchanged from row one; bits 0–3 all set (1+2+4+8=15). Kind is not a designated member; retain it and new value 7.
3. The preceding full row is restored row two, not its light object. Batch and observer match, so bits 0 and 2 are set (1+4=5). Start changed, so retain T. start_context is absent in current row, so do NOT set bit 3 or insert it, although the predecessor has it. Retain kind and value 8.

Reconstruction gives exactly the shown object member set for each row, with sorted keys, compact UTF-8, and terminal LF.

No ambiguity affects the three examples. “Exactly equal JSON value and representation” might need a precise representation test (especially nested values or equivalent spellings) on a general stream; these examples use identical canonical spelling. The rule's “a missing expected member causes refusal” plainly applies to a bit demanding a member absent from preceding full row, but would benefit from naming the exact malformed-light cases (e.g. out-of-range or noninteger mask) and canonical validation policy. Third-row absence is not a missing expected member because its bit is unset. No malformed/noncanonical line appears in this three-row trial.
