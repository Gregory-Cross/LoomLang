# Secondary desk derivation of the ten ordinary refusal records
Frozen cause and locus are in REFUSED-EXPECTED.jsonl. E3-d table adds category, cause/detail, phase pre-entry, subject {kind:program,program:context.program}, and the extra fields below. Exactly one ground per document; all have exit 0 and only the pre-entry report (no debit/sample/projection). This table records predicted location/extra semantics, not byte-executed diagnostics. Both models agreed on cause and zero paid rows; they do not independently generate these extras.

|ID|Category|Cause|Locus|Extras|
|---|---|---|---|---|
|R01|configuration|missing-required-grant|export b|none|
|R02|configuration|missing-required-grant|export b|none|
|R03|admission|unadmitted-handle|map q0225-map, offered ["H0"]|none|
|R04|admission|built-in-choice-redeclared|declaration position 1|choice option|
|R05|admission|undeclared-choice|constructor main/s0|choice absent, alternative 1|
|R06|admission|case-number-out-of-range|constructor main/s0|choice box, alternative 2, count 2|
|R07|admission|duplicate-branch-number|occurrence main/s0|choice box, position 1, alternative 0, count 2|
|R08|admission|incomplete-case-coverage|occurrence main/s0|none|
|R09|admission|empty-rule-definition|definition f|none|
|R10|admission|rule-head-arity|rule-head f/0|expected 1, observed 2|

R07 includes an else so no extra incomplete-coverage ground, and both branch numerals are valid. R08 has branch 0 only, no else, leaving the valid ordinal 1 unmapped. R09 has positive arity but no rules; no body site to reject. R10 supplies exactly one argument at the call and two variable patterns only in the head, so call arity is valid while the head arity is a single admission ground. R04 has no rooted option case; auto-none setup follows the ground screen. SOURCE: E3-d (grounds count and exact positions).
