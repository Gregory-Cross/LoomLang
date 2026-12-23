# Always positive? Try a trap in three minutes

A hundred correct answers need not prove the next one. Try
`q(x,y)=(7x−y)²−x²`. On every nonzero integer point in the box −5 to 5,
q is positive: if x≠0 then |7x−y|≥7|x|−5≥2|x|; if x=0 then q=y².
But at (1,7), q=−1. That single point disproves nonnegativity everywhere.

Expand q = 48x²−14xy+y². Put the square coefficients on the diagonal,
half the cross coefficient in each symmetric off-diagonal entry:

```
A = [48 -7]
    [-7  1]
```

The checker sees **only the matrix and evidence**, not the expression it came
from. The translation above is ours. Input is `[n,A,mode,certificate]`;
here n=2, mode=2, certificate is the vector [1,7]. Signed numbers are
`{"case":["zrow",0,a]}` for a≥0, and tag 1 with a for −a−1.
These are model value JSON, not the resolved Loom pool wire format.
The actual model inputs are in VISITOR-INPUTS.jsonl.

**Copy this command in this folder** (Python 3 on Linux):
```sh
(ulimit -v 1048576; timeout 60 python -B replay-model.py VISITOR-INPUTS.jsonl)
```
First line is `form.2(⟨⟩)`, W9587/C736; next tries (1,5), which is not
negative, and returns the refusal value 0 (a completed computation, not
an operational resource stop). Third line checks a strictly positive control;
fourth checks the nonnegative-but-not-strict difference (x−y)².
Fifth line is −2(x²+xy+y²), strictly negative at (1,0).
These are old-program exact paper-model results, not today's reference
evaluator. Three source locks differ there; native NOT RUN (REPLAY.md).

For positive evidence, provide a lower triangle T with diagonal h>0,
positive common denominator k and weights w. Prove the exact identity
h²k A=T diag(w)Tᵀ. If all weights positive, invertibility establishes strict
positivity at every nonzero point. If weights nonnegative and a nonzero
integer vector x has Ax=0, that establishes nonnegative but not strict.
Examples and full data in INEQUALITIES.md, FORMS.json and VISITOR-INPUTS.jsonl.

- `form.0`: positive away from zero.
- `form.1`: nonnegative with equality at some nonzero point.
- `form.2`: a verified negative point.
Any other result (including 0 or `option.0(⟨⟩)`) or incomplete run proves
none of these. The work and construction units aren't elapsed time or RAM.

Negative discriminant alone is NOT enough: −x²−xy−y² has discriminant −3
and is negative at (1,0), just as x²+xy+y² is positive there.
SOURCE: 0376 PROGRAM.json, original PROOFS.md, peer REVIEW.md.
INFERENCE: expansion and finite-box trap. PROPOSED: this bounded model visit.
