# Independent page-only rational-system reader

Read only PAGE.md and READER-INPUTS.md; no checker, generator, proof, implementation results, or program execution inspected. All predictions below are hand arithmetic, conditional on the page's mathematical contract and enough grant for a legal encoding.

## Soluble (evidence tag yes, code1)

Take the two equations (2/3)x+(1/2)y=5/6 and (1/3)x−(1/4)y=1/12. Here n=2, m=2, common D=12. Augmented integer rows B=[[8,6,10],[4,−3,1]]. Give witness w=[9,8], d=12, corresponding to x=3/4 and y=2/3. Exact checks:

- 8×9+6×8=120=12×10.
- 4×9−3×8=12=12×1.

Expected code1. By the stated checks, x solves the ORIGINAL rational system because multiplying each entire equation by the same positive D preserved equality. This is not merely evidence for a numerical residual near zero.

## Insoluble (evidence tag no, code2)

Take (1/2)x−(2/3)y=1/6 and (3/4)x−y=1/2. Here n=2, m=2, common D=12, B=[[6,−8,2],[9,−12,6]]. Give v=[−3,2], d=1. Exact checks:

- column x: −3×6+2×9=0;
- column y: −3×(−8)+2×(−12)=0;
- right side: −3×2+2×6=6≠0.

Expected code2. The weighted row combination in the original rational system would read 0=6/12=1/2, impossible. No rational solution exists. Dividing the witness by its positive d cannot invalidate the nonzero contradiction.

## Incorrect evidence and interface limits

For the soluble case change only w to [8,8]: the first row sum is 112, not 120. Expected code0 if this is encoded as well-shaped evidence and the verifier completes. It is not an insolubility verdict. For the insoluble case, v=[0,0] gives zero RHS; likewise expected code0, not evidence of solubility.

The page provides enough mathematics to write these inputs and certify expected outcomes by hand. It does not give a literal syntax for canonical signed integers, constructor tags or exact serialized input layout, nor tariffs to calculate a terminating grant. Thus I cannot independently produce a resolved start or exact price from the page alone. A compact wire-shape example could help a beginner. A verified mathematical result is conditional on legal encoding and ordinary completion; a budget stop or physical cap cannot certify either verdict. Nothing in these examples establishes compiler agreement, host memory bounds, or the comparative price claim.
