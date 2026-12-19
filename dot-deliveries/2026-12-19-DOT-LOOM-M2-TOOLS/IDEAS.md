# Two implementation ideas

1. **PROPOSED · M2 measurement CLI, a1_bundle.py.** Use a duplicate-refusing typed parser shared by sizing and final bundle modes. Validate order-independent coverage only after the parser confirms uniqueness. This prevents silently resolving conflicts without widening any approved frame.
2. **PROPOSED · A1 frame regression, a1_frames.py.** Derive a finite expectation for each planted graph change (cycle, different B, equal B with changed caller), compare the exact responsible check and site, and retain the aggregate as a cross-check. Treat dependency failure as inconclusive rather than proof of the intended refusal.
3. **PROPOSED · Detached byte reviews.** Keep exact bytes and line endings but emit an early tailored anchor-mismatch diagnostic. Do not normalize sealed work or reclassify CRLF as a current bug.
