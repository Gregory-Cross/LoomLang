# EXPECTED (0362), written before opening RULE-AND-PROOF.md, kernels, checkers or check scripts
Time: 2026-12-23T10:44:28Z. Read so far: EDITION.md, HANDOFF.md, first ~6,000 bytes of REPORT.md.

## What must be true for the claim
1. Hypotheses, all needed: (H1) the bytes are an admitted E3 document with zero pre-entry grounds; (H2) the offered value lies in the certified domain of the entry; (H3) the certificate is accepted, for this program and this map; (H4) ideal run (unlimited grant, no interruption) for lower bounds; upper bounds must hold for every grant and schedule since the paid prefix is a prefix of the ideal run.
2. (H4) is a real lemma: a cut run pays exactly a prefix of the ideal run's commits. It needs non-negative charges and grant-independent control flow.
3. Nontermination: a self jump at the same abstract key must be refused, or need a strict rank. Depth of frames is no measure.
4. Failure (unmatched) must be a separate outcome beside "return" at EVERY composite: fields, payload, arguments, operands, let initializer, subject. After it no later charge happens, so the LOWER bound must drop to the prefix; the upper must still include the longest continuation.
5. Result width: h(v) = natural width, 1 on tuple and case. Width 0 does not exist: bits(0)=1. A domain that says "natural of width 1" is {0,1}.
6. Row prices that are easy to get low:
   - add: a+b+(m+1)+4*bits(2(a+b+2))+2(m+1); C up to m+1; C can be a+1 only when a=b=1 gives {1,2}.
   - sub is not symmetric (a+b+a): max width a dominates; C is bits(max(x-y,0)), up to a; W is monotone in a and b, but C is anti-monotone in b.
   - compare: same-width adds 2m. NOT monotone in (a,b): (4,4) costs 2*4 more than (4,5). An upper bound taken only at the corner (amax,bmax) with amax != bmax loses 2*min. This is my first candidate for a too-low bound.
   - get: inside 2+bits(i), outside h(t)+h(i)+1 = 2+h(i): equal for a tuple subject. wrong kind on a natural subject h(t)+h(i)+1 can be larger.
   - length: 1+bits(j) work, C bits(j) also at j=0 (1). Wrong kind h+1 / 0.
   - tuple.form s+j+1 / j+1, empty (1,1). case.form h+2 / 2.
   - case_of outside subject returns none and skips else: result domain must include none (width 1), and lower bound must not count else.
   - bare none as an argument, field, operand; h=1.
   - call 1/0 with matching structural; the call is paid before a mismatch.
7. Calls: entry is one event (1,0); a jump pays the call once.
8. Abstract domains must be closed under join; a tuple of mixed shape, or repeated field, must keep every alternative; `get` with an index interval must take all reachable fields plus none.
9. Rules: rule i is reached only if earlier ones don't match on SOME value. A claim "rule i always matches" or "unreachable" must be checked, not trusted.
10. Choice of declared count 0 admitted when unused. In a3a-pair analysis and rules are absent (pre-entry).

## Which cases I expect to be missed
- compare same/different width at unequal maxima; get with index width domain crossing j; sub where the lower bound of C uses equal widths; add result width step at 2^k-1; failure inside operand two; a tuple subject joined with natural subject in get/length; case payload none; nested let returning none.
- lower bounds with failures or interruptions; the reader of the first page may miss that the lower bound is for ideal runs only.
- the certificate not bound to grant/offer: a certificate for one offered value reused for another.

## Shape expected
A certificate = finite table (definition, argument domains) -> (interval W, C, E, result domain, may-fail, rank), checked row by row by abstract interpretation. Intended guarantee: actual <= upper always on admitted starts in the domain; bounds loose by joins, exact on ground programs.

## What would make me RETURN
- any admitted start in the domain whose paid W, C, number of commits or result width exceeds an upper bound accepted by either checker (or is below a claimed lower bound under the lower bound's own premises);
- a hand-made false certificate accepted by either checker;
- a proof row or monotonicity statement that is false and carries the conclusion;
- a first page that a reader would take as unconditional.
A too-high bound, a refusal of a good certificate, or two kernels not being independent are lesser findings.
