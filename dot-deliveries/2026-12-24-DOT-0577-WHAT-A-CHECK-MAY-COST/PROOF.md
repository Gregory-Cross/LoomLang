# Arithmetic cost bound, exact E4 program 08

## Standing

SOURCE: E3-b in `compiler/m2/editions/E3/EDITION.md`; E4-b and the division schedule in `cloud-deliveries/2026-12-24-edition-four-final/read/{EDITION,DIVISION-PRICE}.md`. Exact constructor tree `dot-deliveries/2026-12-24-DOT-0572-THE-FIRST-PROOF-ON-EDITION-FOUR/e4/Generated/P08.lean`; `Shelf4/Prime/{Program,Arithmetic,Tree}.lean` has the reviewed body equations with the same definitions. The numerical proof below uses the body walk, not an assumption that the whole certificate is correct.
INFERENCE: this is a bound on the sum of committed reference price pairs, and on an adequate grant for an uninterrupted intrinsic ending of the exact program. It is not a resource guarantee for a physical machine, a native frame/record cap, a promise that every raw document admits, or a new claim about semantic prime/nonprime answers. The Lean module `Bounds.lean` establishes reusable arithmetic/composition lemmas; the application of those lemmas to actual emitted Loom E4 Runs is the following hand proof. It is not a kernel-checked whole-program cost theorem.

## Size and formula

Use binary bits(x) (zero counts one), maximum input natural width and tuple arity width, D = max(3, these widths), and structural counts L,I,R. Do not count distinct backing addresses; repeated positions count separately. Exclude grant and context: fuel is not an input operand. Decimal characters, written source length, only n's bits, and whether a proof is valid all fail to measure the relevant costs. The extra minimum 3 covers literal 4. Arity widths include tuples even in malformed content.

Root dispatch inspect only content constructors, not arithmetic: if input is a 2-tuple and second field is claim.0, count its payload as a possible prime certificate. For claim.1 use the composite arm; all other shapes use the unknown/common-prefix arm. Exact choice name and declared tag count required. A potential prime node is internal (I += 1) iff its tag is pcert.1, even when malformed. If its payload is a pair and field 1 is a tuple, count every row slot R += 1 including malformed rows. Only a row which is a 4-tuple has a potential child: recurse on field 3 regardless of its numeric fields. Every other potential prime node is a leaf L += 1, including wrong-kind or pcert.0 with malformed payload. No arithmetic check of primality, g, q, k or t is made by size calculation.

Pair addition/scaling are coordinatewise. For given D let p=bits(2(2D+2)), p'=bits(2(3D+2)). Upper pair prices:

| row | upper W | upper C |
|---|---:|---:|
| read, call | 1 | 0 |
| get | D+2 | 0 |
| length | D+1 | D |
| ordinary compare | 4D+4+4p | 2 |
| one product compare | max(ordinary compare W,3D+4+4p') | 2 |
| sub | 5D+2+4p | D |
| add index | 5D+3+4p | D |
| mul | D²+10D+8p | 2D |
| divmod | D²+14D+13+8p' | 2D+4 |
| shr by 1 | 3D+2+4bits(2(D+2)) | D |
| band with 1 | D+4+4bits(2(D+3)) | 1 |

All maxima are bounds, not exact requisitions. `get` uses valid tuple and natural index, selected after shape guard (or internal pair result). `length` and `compare` wrong-kind h(x)≤D (tuple/case contributes 1) give smaller W and zero C. Sub, add, mul, shr, band, divmod only occur after the relevant natural guards; their values are bounded as below.

For a body B define A(B) from the static count vectors in STATIC-COUNTS.json: sum read, call, get, length, compare, sub, add, mul, divmod, shr, band upper *local* prices at those counts. Exclude the call-ID columns, since the call fee is already counted once and their body cost is accounted separately. In rows, prod, check1 one compare may see a product, so replace one compare price by product compare. Static path count algorithm in syntax_bound.py: sequence adds componentwise, case evaluates subject then takes componentwise max of continuation counts (wrong choice takes none), loc/lit add one read, primitive evaluates both operands then adds quote, call evaluates all args then adds one call and target occurrence. It counts no transfer/body-entry event. Branch-restricted counts for check0/1/2 use site s27; prime0/1 use s18; rows_end uses s0 ordinal1; prod_end uses s0 ordinal1; powbin_end uses n0 ordinal1. Ancestor guards can fail sooner and no such restriction excludes their prefixes. The source excerpt list is via this reproducible parse of all nine exact body terms.

Let:
- M = A(mul), U = A(mmul) (mul is primitive here, no extra M).
- P = A(pow) + D·(A(powbin) + 2U) + A(powbin_end).
- Q = D·(A(prod)+M) + A(prod_end).
- B0 = (1,0)+A(check0), B1=(1,0)+A(check1)+M, B2=(1,0)+A(check2).
- L0=A(prime0), I0=A(prime1)+A(rows_end)+P, R0=A(rows)+M+P+Q.

Then allowance **B_route + L·L0 + I·I0 + R·R0**; for nonprime arm counts are zero. This counts entry exactly once. See bound.py, frozen before measurement.

## Why widths and turns stay bounded even on rejected and malformed certificates

SOURCE: exact program08 main check and helper body terms, see above.
INFERENCE: every active row loop was initialized by prime after the natural n, n>2, g natural and 1<g<n, nonempty tuple fs guards. Invariant lim=n−1, 0≤i≤len(fs), prev≥1, 1≤acc≤lim. Index increment only after i<len, so i+1≤len(fs); all indices and arities use ≤D bits. Access to q,k,t,subproof requires row length 4. The three compare-against-zero guards ensure natural q,k,t; strict q>prev and q<n, 0<k≤lim, 0<t≤lim, and q*t=lim are checked *before* the child prime, modular power, and capped product. The q*t comparison sees at most one 2D-digit product; that result never becomes a larger argument to a recursive arithmetic procedure. Initial acc=1; product returns 0 on overflow of lim, and rows recurs only if it returned positive. The next prev=q, i is incremented, acc≤lim remains. If any guard rejects (including wrong kind), only the prefix already counted is paid. This argument is independent of whether the certificate is correct.

prod(lim,acc,q,k) (numeric roles in the exact source argument order): it tests k=0, else calculates acc*q, compares to lim, returns 0 if product is too large, otherwise recurs with k−1. q≥2 because previous q starts 1 and strictly rises. After j successful products acc ≥ 2^j. As lim<2^D there can be fewer than D successful products. One final over-limit attempt adds at most one, giving at most D nonterminal activations and one k=0 terminal activation. The product has ≤2D bits, and the only product comparison uses the larger envelope. The cap test is essential: using k's bit width as a count of decrements without q-growth is false. Lean `mul_growth` and `cap_turns` kernel-check this inequality.

pow(g,e,n) starts powbin(g,e,n,1). The modulus n>2, exponent 0≤e≤lim, base and accumulator below n. The e=0 branch returns acc. The modulus=1 branch in source is unreachable from this entry chain. Otherwise a positive binary exponent is replaced by floor(e/2); its bit bound drops one per iteration (Lean `halving`). Each turn calls mmul at most twice: square and optionally multiply accumulated residue. mmul is exactly get(divmod(mul(x,y),n),1). Both x,y<n, product ≤2D bits, positive divisor width≤D, quotient/remainder pair valid, remainder<n. Thus the invariant renews; ≤D nonterminal turns and one terminal. All add/sub/shr/band outputs used as subsequent loop arguments are within D-bit bounds; the only potentially 2D-bit temporaries are products immediately compared or divided. The few constant literals and tuple/case payloads are covered by D≥3.

For composite arm, check shape len=2, natural factors, 1<each<n, then compares exact product with n. One mul and one product compare suffice; no recursive function. For unknown or malformed root, common-prefix and optional unknown arm bounded by B2. If tag name/count matches but payload malformed, branch's bound includes the prefix and all potential further work; early stop never adds a new priced child.

### E4 division maximum

Source E4-b funded case uses a=bits(product)≤2D, b=bits(n)≤D, a≥b, B=b+1, K=a−b+1. N=K(B+2)+3B+1. It increases in a; at a=2D, b=D−t, difference from N(D)=D²+7D+7 is t²+t≥0 (all integers). Therefore w=3a+b+6+8bits(2(a+b+2))+N ≤ D²+14D+13+8p'. C≤a+4≤2D+4. Short division w=a+b+2(a+4)+8bits(2(a+b+2)) is lower than this (a<b≤D); C=a+4. Divisor zero cannot occur on this path; even if quoted, its price a+b+4/3 would be smaller (this does not authorize using a zero modulus in residue invariants). Multiplication W=a+b+R+(R+8p)+ab+2R = ab+5(a+b)+8p≤D²+10D+8p, C≤a+b. Ordinary arithmetic bounds follow from monotonicity of widths and p. For shr the amount is 1, width 1, reserve a, w=a+1+a+4bits(2(a+2))+1+a; band amount 1 yields reserve 1, w=a+1+1+4bits(2(a+3))+2. These derivations use actual E4 work, not E3 prices for these seven ops.

### Structural count and ending

INFERENCE: prime recursion from rows follows the fourth field of a distinct row of the currently examined pcert.1 payload; the root calls prime at most once. Each rows invocation either ends, fails, or advances i strictly until len(fs), at most one row-processing activation per slot plus one end activation. Each valid 4-tuple row is visited at most once and invokes its child at most once. The new child certificate is a proper structural subtree of finite value content. Shared equal contents/physical storage are irrelevant; a repeated row slot is counted twice by the size rule. No call cycles except structural child recursion, row increment, capped multiplication and positive exponent halving. By induction on this finite structural tree, all potential prime invocations are contained in the L/I counts, all row bodies in R, with one rows_end per internal node. Each internal prime has at most one final pow; each row at most one pow, one prod and one separate mul. Every prefix uses no more than these counts.

At each reached event cost is nonnegative, and branches choose one continuation. Induct on expression structure for local price maxima, then on numeric turn count and structural tree for callee sums. This proves the claimed sum bound for all admitted finite input values, without requiring certificate acceptance. For uninterrupted semantic execution choose both grants at least that sum. Each later request lies within remaining grant because its successful full quote and all preceding committed debits are part of the same finite intrinsic path, and all skipped arms are nonnegative. A refused budget under a smaller grant or an ordered host stop is a prefix and cannot spend more. Build-cap incomplete output is **not** an adequate-grant counterexample nor a successful ending. Physical work/constants and admission are separate.

Kernel scope: Bounds.lean proves the coordinatewise addition/call/loop composition, arithmetic growth, halving, and funded-division inequality. This hand application binds the source's particular control-flow paths; **NOT RUN**: full Lean theorem connecting exact generated program08 operational Runs (every trace, every malformed input) to this bound. No additional axioms or sorry license that missing bridge.

Additional kernel bridge (PriceBridge.lean): actual LoomE4.mulQuote and divmodQuote work/construction are bounded by the table using actual Width lemmas (positive/short/funded/zero quotes), under input width hypotheses; div bound allows D≥1. All audited declarations have only standard axioms. Reused E4 compiled core after rechecking 53/53 prior bound E4 stage source hashes and 14/14 bound E3 cache hashes. This does not mechanize per-site width invariant or program08's global Runs trace/count embedding.
