# PARTIAL — self-contained Lean author proof and exact model evidence

**Verdict:** PROPOSED Lean 4 core text for decimal conversion, read-back, canonical digits, injectivity on numerical value, and the tight 96-bit rational allocation bound. The exact arithmetic certificate and bounded functional model passed. **NOT RUN:** Lean elaboration/kernel, C compilation/native or installed runs. The exact definitions from card 0250 cannot be copied verbatim: the sealed input is its HANDOFF.md, which describes the prior proof but contains no definitions. The submitted file reconstructs the same little-endian value convention explicitly stated in the sealed card 0258 proof; the reviewer must check correspondence with 0250 before calling it reuse of its definitions. The full C adapter source and m1_nat declaration are also not sealed in this card. No actual machine-checked theorem or runtime refinement is claimed.

## Source binding

SOURCE. Inputs arrived as Git blobs fetched from the public LoomLang repository at the card's full base and its two earlier Dot delivery commits. The actual bytes were checked with SHA-256 before use, independently confirmed against the complete four-entry source list, and copied as INPUT_BINDINGS.json. No other source files were used. Specifically:

- `compiler/m2/runtime/a1_nat.c` at the base, lines 29–40 (space/allocation conventions), 42–46 (high-to-low comparison), 49–52 (32-bit limb access), 75–90 and 92–115 (limb order, low 32-bit update, high carry and zero trimming).
- `compiler/m2/runtime/a1_nat.h` at the base, lines 1–14 (the header imports m1_nat.h, which is not a named input; the decimal converter is not declared there).
- 0258 `PROOF.md`, §§1–4, gives the precise 32-bit word representation, R=10^9 division, Q/S upper-bound constant, C scalar/extent obligations, and canonical decimal group emission. The candidate C source it describes is not among the sealed inputs.
- 0250 `HANDOFF.md`, entire file, says the prior multiplication proof was a paper Lean draft with 17,075 model runs, not a compiled proof. It refers to proof and definitions not included in the handoff. The replacement definitions in this card are therefore PROPOSED, not quoted 0250 source.

The base and two earlier delivery commits and hashes are in the public manifest; no PC sources or private records are required.

## Delivered answer

| Card obligation | Candidate answer | Standing |
|---|---|---|
| Core-only, standalone Lean | `DecimalText.lean` imports `Lean`; no imported mathlib, no sorry/admit or declared axioms; 75 theorem declarations and ten computation examples | PROPOSED, NOT RUN |
| Word values and reader/canonical form | `value`, `readDigits`, `Canonical`; numeric digits and explicit optional ASCII mapping `asciiText`, `asciiRead` | INFERENCE mathematical, PROPOSED Lean |
| Divide by 10^9 | `divWordsSpec`, `quotientIsExact`, `quotientDecreases`, `trimHighZero`; one structural high-to-low pass; high zero quotient words harmless | INFERENCE mathematical, PROPOSED Lean |
| Groups and top group | `padSpec`, `paddedLength`, `naturalDigitsSpec`, `highGroupLength`, `encodeFuelSpec`, `enoughGroups` | INFERENCE mathematical, PROPOSED Lean |
| Main theorems | `decimalReads`, `decimalCanonical`, `decimalZero`, `sameTextSameValue`, `tightLength` (d≤U≤d+1), independent coarse `simpleLengthBound` | INFERENCE mathematical and checked certificate premises; PROPOSED Lean |
| C integer bounds | `divisionFits64`, `mulAddCarryBound`, `mulAddSplitFits`, `assembleTwoWords`, `fiveWordProductFits`, `sizeHelperFits64`, `highTwoWords`, `topWidthBound`, extent/write/move guards | INFERENCE mathematical, PROPOSED Lean; no C semantics refinement |
| Human reading and ten examples | Comments, `HUMAN.md`, ten `by decide` examples in one Lean file | PROPOSED examples, NOT RUN by Lean; corresponding Python checks PASS |

The main theorems require each input word < B. The list may be empty or have redundant high zero words, unlike the successful C input domain in 0258 §1. Those extra word representations produce the same canonical value, not distinct decimal texts. The tight bound also needs the supplied width to be exact and in [1,2^64−1], with b=1 for zero. No unbounded-width tightness claim is made.

## A useful departure from the earlier paper proof

INFERENCE. The 0258 proof used real logarithm intervals. A self-contained natural-number alternative suffices. Let S=2^96 and Q=23850053418134191015272426711. Certify these two integer inequalities:

```
2^S ≤ 10^Q
10^(Q−1) ≤ 2^S
```

Computing either enormous integer would be unnecessary and inappropriate. Instead maintain a symbolic bound (m 2^e ≤ 10^k) or the reverse. With the next bit a∈{0,1}, replace k by 2k+a and e by 2e+s. For the lower chain, check the small integer inequality (m'2^s ≤ m^2 10^a); monotonic multiplication then gives the next symbolic lower bound. For the upper chain reverse the inequality, rounding the mantissa up. Fixed precision 256 bits sufficed: each chain has 95 rows, and the lower endpoint closes with s=252, the upper endpoint with s=256. The formulas and exact moderate integers are in POWER-ROWS.json, and each literal proof premise is repeated in DecimalText.lean. The independent replay reads the supplied row data rather than regenerating it. No logarithm theorem, floating point or giant power evaluation is needed.

This directly yields the allocation bound through exponent comparisons, described in HUMAN.md. It can serve as a small-core certificate pattern wherever a tight fixed-point logarithm bound would otherwise depend on a real analysis library. The novelty is methodological within this packet; no general priority claim is made.

## Frozen replay

SOURCE (generated logs). The prediction protocol `FREEZE.md` was written before model checks. In the final model, 2·word-count+1 is a sufficient group-recursion fuel; the highest group uses at most nine decimal positions. The first run used the identical mathematical recursion without an explicit bound; the final replay added the same fuel as the Lean definition and checked its invariant. No panel, constant, mantissa precision, or predictions were changed.

- Ten named numerical conversions matched, including 10^9 and both neighbours, 2^32−1 and 2^32, and a separated group at 10^18+1.
- All 2,801 word lists from the frozen alphabet (length 0–4) passed quotient, remainder, quotient bounds/length, read-back, canonical text, independent Python decimal formatting, and both length bounds. Maximum observed slack was one digit.
- Thirteen 64-bit symbolic width checks passed; no huge input integer or native allocation created.
- Each of three weakened-padding separators changed the number as predicted: 10^9→10; 10^9+1→11; removing the zero group from 10^18+1→10^9+1.
- Both 95-step symbolic power traces and close comparisons passed in the separate literal-premise replay. Maximum mantissa bit length 256. No actual giant exponent evaluated.

Checks completed serially with 1,048,576 KiB virtual-memory limit; exit 0 for both scripts, no memory-bound abort reported. Exact peak memory not measured. The Python replay substantiates the model and arithmetic premises only. It is not a proof assistant or compiled converter. See CHECK.log, ROW-CHECK.log and COMMANDS.md.

## Remaining work before acceptance

The independent reviewer should compile exactly the frozen Lean file under the designated Lean 4 core version, repair notation/proof-script elaboration only, verify all ten examples, and list the actual axioms/assumptions of the main four theorems, especially the power certificate. See CORE-AND-UNCERTAIN.md for the explicit proof-script risk points and alternatives. If Lean cannot elaborate a row without expanding huge exponents, use the already stated symbolic row lemma and checked numeric premises; no giant computation is required and no theorem may be weakened to make the review pass.

Obtain the actual 0250 definitions and, separately, the exact decimal C candidate bytes and header/layout if source correspondence or integration is wanted. The present proof is of a pure list algorithm and integer bounds for the paper C candidate; it says nothing about invalid pointers, allocation failures, ABI, host character encoding, actual record bytes or installed compiler behavior.
