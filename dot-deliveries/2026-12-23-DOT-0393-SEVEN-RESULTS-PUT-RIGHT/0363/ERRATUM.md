# Erratum to PROOFS.md, EXTENSION-PROOF.md and REPORT.md

The frozen files keep their bytes. Read them with these four corrections. No program changes.

1. EXTENSION-PROOF.md says that `code.2` of the definition `strong`, without a witness, proves "all nonzero weights ≥ d+1".
   That is false for q=4 and odd t. For the one row 1111 with claim 6, q=4, t=1, `strong` returns `code.2`; the least weight is 4.
   What `strong` proves alone: every nonzero weight is at least 2t+1 and divisible by q.
   The conclusion of mode 4 stands, because the root has checked a word x of C with wt(x)=d>0. Its extension lies in the span of X and
   weighs d or d+1, an even number. If q is 2 or 4, then 2t+q=d+1 is even, so d is odd and the extended weight is d+1. It is divisible by q,
   so no multiple of q lies strictly between 2t and d+1. If q=1, 2t+1=d+1 needs no divisibility.
2. PROOFS.md, "Thus for positive codeword weight w<d with q-divisibility, w≤d−q": this also needs q | d. It holds because the
   witness is a word of C of weight d. The same step without the witness is the fault in item 1.
3. The strong arm is not available for every code. If d is even and some word of C has odd weight, no strong certificate exists (q=1 needs
   odd d, q=2 and q=4 need all weights even). The smallest case is n=4, rows 1100 and 1011, d=2. Mode 4 accepts no even d at all:
   d+1 is then odd, so q=1 and t=d/2, while the extension keeps a word of weight d=2t. Among all codes with a nonzero word, 6 of 66
   at n=4 and 65 of 373 at n=5 have only the plain certificate.
4. The 259 refused author inputs are 133 with a false claim, 122 with a true claim and damaged evidence, and 4 that describe no code.
   Every false claim put to the original strong arm is the same code, [5,4,2], up to the order of rows and columns; none has q=4, a parity table that
   does not annihilate the generators, a zero witness, or a claimed distance below the true one.
