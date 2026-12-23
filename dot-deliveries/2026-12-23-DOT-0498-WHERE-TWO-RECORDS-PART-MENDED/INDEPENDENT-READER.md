# Independent reader — 0498 record-diff

**RETURN with localized corrections.** Inspected only the author's script and help. No real records or other inputs were read; all cases below are newly constructed, deliberately incomplete or malformed synthetic data. Review began at roughly 22:20:33 UTC on 2026-12-23; 20 subprocess cases finished before 22:21:01 UTC, plus report writing. This is a brief review, **not** an hour of use. The reproducer sets 4 GiB address-space limit, 10 seconds per invocation and was run under an 80-second outer timeout; observed test wall time about 1.1 seconds.

Reviewed SHA-256:
- record-diff.py: 0fcaf2a5daa1b1a7d5fcd2e992360bd361487f11fef29cb68873c6fe3486e431
- HELP.md: 652b96f0de9934c64b54c66c7921659602b4a266d973447cd4153bb3f05c7977

Reproduce `python -B adversarial.py` (from reader folder; the script resolves the author file relative to itself). Exact stdout/stderr saved in ADVERSARIAL.log.

## Findings

### R1. Display changes the JSON kind inside containers

`{"a":[1,2.0]}\n` versus `{}\n` prints:

    first member that differs, in the order of the page: $["a"]
    left ["1","2.0"] | right <absent>

A genuine string array `["1","2.0"]` has that identical representation. The issue is that `pretty` handles Number only at the root; json.dumps treats Number instances inside lists and dictionaries as strings. The scalar comparison of numeric 1 versus string "1" is correct, but the missing-member case (and nested values in requested/debit, step labels, wrong-type objects) misrepresents what the reader sees. This contradicts the help's promise that numbers retain exact written spelling and strings are escaped distinctly. Fix: recursively produce a JSON display with raw Number lexemes and escaped real strings, before abbreviation. A test should compare two absent-container cases with otherwise identical nested number and text content; both output bytes and displayed digest must differ.

### R2. A contradicted size is presented as derived

Deliberately false chronology, add width 2 and 2, with a SizePass whose construction is 999 placed before Quote:

    {"event":"add","fragments":[{"phase":"SizePass","construction":999},{"phase":"Quote","operand_headers":[{"kind":"natural","width":2},{"kind":"natural","width":2}]}],"requested":0}

Compared against the same Quote alone, the output is:

    left ... derived W=29 C=999 from Quote widths; read SizePass construction
    right ... derived W=29 C=3 from Quote widths (singleton)

The script's own singleton rule for 2+2-bit naturals gives construction 3, independently obvious from 2≤a,b≤3, 4≤a+b≤6. Reading SizePass 999 cannot establish 999 as the resulting construction, and that fragment is even placed before Quote. Help's "Derived means the listed formula used reached evidence" does not separate applying a formula to alleged fields from checking their premises. A calculated *candidate* based on width fields is defensible; presenting C=999 as derived is misleading even if nonconformance remains unjudged.

A second case places a call Quote after Commit with nonsensical debit; tool still prints derived W=1,C=0 with no warning about the fragment order. This may be acceptable as an unverified formula suggestion if explicitly labelled that way. Recommend identify independent calculation and fields read separately, validate minimum phase/order premises, cross-check any independent singleton implication against read SizePass, and report conflict rather than blindly preferring the reported size. Without an exact schema, do not assert arbitrary malformed records are admitted.

A zero-arity tuple is also priced by the implemented formula. I did not check its admissibility, since the edition was outside review scope; this is an example of unvalidated inputs, not a proven semantic bug.

### R3. Start is accepted but unused

The parsed start argument is passed to compare and never read by compare at all. Start text `[]`, or `{"d":2,"d":3}`, or `{"d":NaN}` all return exactly the same first-field report for the same two records, without warning. The duplicate row parser is strict, yet the start parser accepts duplicates and NaN. If the intended diagnostic genuinely requires start facts, this cannot meet that purpose. If its intended purpose is just a raw witness comparator, the help and final prompts should state clearly that the start is not validated, not consulted, and is for human derivation only (or remove the argument). Otherwise reject malformed/nonobject start envelopes with the same strict parser and clearly report unsupported semantic start checks.

### R4. EOF obscures a visible malformed last record

Empty left vs right bytes `{"a":2}` with no final LF returns EOF with detail "Possible omission or extra final line." The surviving bytes are not a complete LF-delimited line; parser already detects this as "missing LF or cut record" but EOF branch drops that information. Report EOF and surviving-side transport status together. No incorrect claim of completeness is made; help already warns EOF is not evidence of completion.

## Useful controls / boundaries

- Two conflicting lines exchanged between files trigger *possible* alignment for both sides, not certainty: appropriate. No proof of alignment can follow from local byte equality alone.
- Identical malformed records return equal bytes, and final caveat correctly denies establishing correctness/completeness. This is permitted by diagnostic scope.
- Differing malformed duplicate-key JSON and differing cut line are called transport errors; a string numeric width is not converted into a natural.
- Long 1001-digit numeric differences are correctly abbreviated with digest without integer-conversion failure. Scalar signed-zero spelling differs distinctly; control characters in path escaped; long key digest abbreviates path; lone surrogate key gets an escaped display, no console exception. UTF-8 BOM difference is called encoding not semantic difference; not a claim of canonical validity.
- Every subprocess exited zero (including malformed diagnostics); no executable return-code contract was stated in HELP. No crash observed under these small bounded cases. No attempt at stress or exhaustive adversarial coverage was made.

Recommend fixing R1/R2 before relying on display or pricing. R3/R4 are clarity and transport improvements; a purposely limited first-difference tool is not an evaluator or conformance checker.
