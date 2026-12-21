Freeze UTC: 2026-12-21T22:46:38.907980138Z

# Predictions before executing the finite desk check

- **PROPOSED:** Order: all length 0, 1 and 2 byte strings (length then unsigned
  lexicographic); all Unicode scalars in numerical order (surrogates omitted);
  then each specified seed in card order, nonempty prefix length ascending,
  five suffixes in card order. Duplicate byte strings have independent labels.
  Expected family sizes: 65,793, 1,112,064, 120; total 1,177,977. Run limits:
  1,200,000 labels, 16 bytes of input, 128 quoted bytes; no population retained.
- **INFERENCE, predicted:** The short-byte family has 18,433 valid cases and
  47,360 invalid (empty + 128 + 128² + 30×64 valid). The 1,216 distinct legal
  two-byte prefixes of longer scalars (960 three-byte and 256 four-byte) are
  precisely its policy divergences. Earliest short divergence: E0 A0. Every
  scalar input is valid; the focused panel should give both valid and invalid
  cases and show divergence at legal, truncated prefixes.
- **INFERENCE, predicted:** Every modeled quote will be strictly decoded and
  consume exactly one JSON string with no raw CR/LF. All valid strings agree
  byte-for-byte with a separate serializer. Both conditional invalid policies
  agree with separately configured decoder error handlers. The formatter's
  literal U+FFFD bytes differ from its ASCII hex escape for a replacement, but
  the parsed character is the same. Two different invalid bytes already
  collapse as raw quotes. U+0085/U+2028/U+2029 stay literal in valid input;
  raw physical LF/CR, not every Unicode line concept, is the framed check.
- **INFERENCE, predicted:** Bare LF, quote or backslash alters parse
  behavior; uppercase hexadecimal and escaping solidus are byte-only; double
  escape and swallowing the next ASCII byte change the value. Re-encoding a
  literal U+FFFD as an escape is a byte-only change; assigning it a different
  internal origin without changing its output has no observable difference.
- **PROPOSED:** Independently use Python's UTF-8 decoder with two error-handler
  advancement rules and Python's JSON serializer/parser; write the branch
  model from the pinned quote and do not use its thresholds in the oracle.
  Compare one-byte vs legal longest prefix (maximal subpart), not two claimed
  OCaml behaviours. Field/path inspection is source evidence; neither an
  installed host decoder nor a real driver or channel is under test.
