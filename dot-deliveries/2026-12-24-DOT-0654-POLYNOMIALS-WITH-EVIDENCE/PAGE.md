# Evidence about a monic integer polynomial

Write coefficients from the constant upwards; last coefficient 1, positive degree. Rational factorization is the same question as monic integer factors (Gauss).

- **Factors:** give two positive-degree monic integer coefficient lists. The checker multiplies and compares exactly. answer.0(⟨⟩) means reducible.
- **Eisenstein:** give p=2,3,5,7 and shift 0 or 1. All but leading coefficient after x↦x+s divisible by p, constant not by p². answer.1(⟨⟩) means irreducible.
- **Mod primes:** give one or two rows with primes in {2,3,5,7}, complete irreducible monic factors modulo them, repeated with multiplicity. Verify each factor/product and rule out every proper degree up to half polynomial's degree. Supported degree at most 6. answer.2(⟨⟩) means irreducible.

Natural 0 is **nothing shown**, not a factorization, and not opposite of the claimed statement. A cut or incomplete run is likewise unknown. Finder searches only stated primes/shifts and bounded factor enumeration. Loom encoding uses low-first linked coefficient chains, zrow.0(n) for n≥0 and zrow.1(k) for −k−1; field factors have residues 0..p−1. JSON adapter handles representation. Mathematical inputs to candidate are known typed data, not arbitrary graphs or documents.

Example: x²+2, coefficients [2,0,1], p=2 shift0, establishes irreducibility. For x⁴−10x²+1, reduction modulo every prime leaves degree2 possible and neither offered Eisenstein choice works: this true irreducibility claim may remain unknown. Checker separate from finder.

Proposed E4 author evidence only; no installation or universal graph-level proof.
