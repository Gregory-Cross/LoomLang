# Card 0262 · Check a Pratt proof in Loom

**PARTIAL · Strong paper result; successful-grant desk model passes 734/734 runs.** The ordinary E3a3b candidate and the proposed later primitive form agree on all 367 frozen educational certificates (323 genuine primes, 30 composite claims, 14 malformed proof values). A complete candidate start for 3 is included. This is author evidence about a resolved graph, theorem, and conditional meter, not an installed E3 evaluator run. The named sources do not include the descriptor bytes or installed evaluator contract dependencies; I did not run or inspect a compiler. Exact private records, admission receipt, storage/cleanup, fuel refusal trace and cross-evaluator/public byte agreement remain unverified. No branch or release claim follows.

## 1. Sources, operating boundary, proof claim

[SOURCE] Public pin `7bae139e15a710fc57c1136afbb8a795c8b267cc`; all 15 source blobs listed in INPUT_BINDINGS.json were rehashed by build.py. The operative source is `compiler/m2/editions/E3/EDITION.md` (E3-a/b/c/d/e, lines 9–15,19–55,59–75,77 onwards), explicitly **PROPOSED**. E3 has add, truncated subtraction, natural compare, ordinary calls, literals and locals, let, tuple, get, length, case and (a3b only) analysis and first-match. Its document explicitly excludes divmod and gives no mul row. The descriptor digest named at E3-a is not a supplied byte input. Thus the form below fits the listed candidate grammar and costs; actual descriptor binding and a successful admission are separate premises, not results. PROGRAM-INPUT.md lines 14–53 supplies the restricted input grammar, scoped binders, pool and tree rules; E3-a gives the edition-specific overrides. The detailed source arithmetic pages ADD/SUB/COMPARE and structural pages CASE/ANALYSIS/MATCH/CALL/LET/TUPLE/GET corroborate the applicable rows. Future MUL/DIVMOD are explicitly proposed rows, not current E3.

[INFERENCE — elementary Pratt criterion] For integer n>2 put m=n−1. A certificate supplies a natural a with 1<a<n, an ordered list of prime children q_i with repetitions, product q_i=m, a^m≡1 mod n and a^(m/q_i)≠1 mod n for each child. Each q_i is itself recursively certified, with 2 the sole base. Claim: such a certificate implies n is prime, regardless of how the witness was found.

Proof. Induct on the finite certificate tree. Base 2 is prime. In the step all children are prime by induction. The first congruence makes a a unit (a^(m−1) is an inverse). Let d be the least positive exponent sending a to 1 modulo n; it exists since m does. Euclidean division of m by d shows d divides m: otherwise the smaller positive remainder also sends a to 1. If d<m then m/d>1 has a prime divisor q; unique prime factorization of m puts q among the supplied q_i. Now d divides m/q, contradicting its checked negative congruence. Hence d=m. The m powers with exponents 0..m−1 are distinct unit residues: equality at two exponents would imply a positive smaller exponent sends a to 1. There are only n−1 nonzero residues, so all are units. A composite n has a nonzero proper divisor with no inverse modulo n. Contradiction. This proves soundness, no unproved group-primality assumption in the checker. Conversely for prime n the multiplicative group modulo n is cyclic; any generator and a full recursively certified factorization gives such a witness. Existence uses that classical theorem, not an algorithm for discovering witnesses. No uniqueness of witness or polynomial-time certificate generation is claimed.

[INFERENCE — statement boundary] A rejected certificate means the offered proof failed; it is not proof of compositeness. A missing binding, pre-entry refusal, budget stop or incomplete/outside host run is UNKNOWN for the mathematical proposition. Only a successful true result on a fully admitted proof licenses primality. See OUTCOME.md, 'Rules', and E3-e: a stop or incomplete report is not a returned result.

## 2. The finite proof object and obligations

[PROPOSED] Register declared choices pratt/2 and factors/2, with the following exact value representation (the suffix is the alternative index):

```
base = pratt.0(empty)                        // number 2, no other base
node = pratt.1((n,a,factorList))
nil  = factors.0(empty)
cons = factors.1((childCertificate,tailList))
```

Use each sorted prime factor once per multiplicity; the list is nondecreasing by its child's claimed prime number, rather than a set. This is a canonical structural encoding of the **ordered proof tree**, not a unique proof for a prime. Distinct legal witnesses and distinct ordered child proofs with equal q may give distinct trees. No alternate empty payload, variable tuple arity or alternate list tag is accepted. Catalogue sharing may intern structurally equal children but each occurrence is checked and contributes separately to the factor product. Pool label spelling is not mathematical identity. No binary digit or exponent is accessed through an assumed builtin. Invalid document syntax, duplicate catalogue content, dangling references, descriptor mismatch and cycles belong to the reader/admission, not a proof truth value.

[PROPOSED] Functions and returns are fixed in PROGRAM-E3.json and generated by build.py. `cert` returns the proved natural n, with sentinel zero meaning invalid. `main(c)` computes whether cert(c)>1 and returns the truth case. `node` demands exactly three fields, natural p and a, p>2, 1<a<p, then the Fermat congruence; it calls `scan(fs,p,a,m,k=m,lo=2)`. In scan at an empty list the exact empty case is required and k=1; a nonempty case calls scanNode, whose payload must be a tuple of exactly two fields. It first independently proves the child (q=cert(child)), requires q≥lo≥2 and q<p, then computes k/q and requires zero remainder and quotient k1>0. It separately computes m/q and requires zero remainder, the negative power test, and recursively scans the tail with k1 and lo=q. Because the residual product invariant is m=k*product(previous q_i), the last k=1 proves precisely the full factorization, including multiplicities. No forged small factor, extra factor, missing repeated factor, order substitution or nested false proof can pass. A case or natural of the wrong tuple kind makes length return none; equality to the expected arity then fails. A nonnatural n or a makes the self-compare yield none (not equal) and is rejected. Tags with wrong payload fail the corresponding complete head. All four ruled functions end in an all-variable catchall, so unmatched rule selection does not serve as a proof result.

[SOURCE] E3-b rows compare.wrong-kind, length.wrong-kind, get.*, match.heads; MATCH.md Patterns requires a zero-child constructor head to have the empty tuple payload and tests full constructor identity. E3-a requires tree shape and valid declarations. Each fresh local read is a paid position; a let is structural. E3-c verifies an injective assignment of call positions to earlier paid event witnesses and B14 screens live primitive/get/length operands for direct analysis after peeling lets.

## 3. Two complete graph forms and arithmetic correctness

[PROPOSED] The ordinary form uses ordinary calls and the builtins listed in E3 only (13 definitions, 631 sites). The other graph, PROGRAM-FUTURE-NOT-E3.json (13 definitions, 497 sites), is the *same proof checker* with the two arithmetic helpers replaced by proposed mul/divmod. It is NOT a valid present E3 input and must not be offered under a3b-pair. No native ABI is assumed. Its primitive form uses positive divisor only; the helper zero branch is kept as a defined total programmer convention. A later descriptor admitting those operations would need independently reviewed rows, construction/size passes and observer records. Small excerpt of the common arithmetic:

```
divN(n,d):
  if d=0 or n<d then (0,n)
  else (q,r)=divN(n,d+d)
       if r<d then (q+q,r) else (q+q+1,r-d)
mulN(a,b):
  if b=0 then 0
  else (q,r)=divN(b,2); t=mulN(a,q)
       if r=0 then t+t else t+t+a
remN(x,p): second field of divN(x,p)
powN(a,e,p):                      // p>2, 1<a<p, e≥0
  if e=0 then 1
  else (q,r)=divN(e,2)
       h=powN(a,q,p)
       s=remN(mulN(h,h),p)
       if r=0 then s else remN(mulN(s,a),p)
```

[INFERENCE] Division for d>0 terminates as the doubled d eventually exceeds fixed n. Induct backward: n=2dq+r, 0≤r<2d. If r<d use 2q, r, otherwise use 2q+1, r−d, which is natural and less than d. Output obeys n=dq'+r', 0≤r'<d; it is unique. The d=0 branch is never used during proven certificate arithmetic and is not an assertion of division's mathematical meaning at zero. Multiplication terminates because floor(b/2)<b for positive b. By induction t=aq and a b=2 t+a r, r∈{0,1}. The power recurrence terminates for the same exponent descent. Assume h≡a^q and 0≤h<p. Then s≡a^(2q), and the odd case multiplies by a; reduction gives a canonical residue. Base 1 is already below p. All subtraction arguments are ordered so truncation does not affect intended arithmetic. All division arguments in the power and proof scan are natural and divisors positive. Every graph branch thus either rejects the precise failed proof obligation, or returns a value with the intended arithmetic/proof meaning. Certificate traversal descends finite acyclic value structure, including the tail list and each child, regardless of arithmetic truth; on mathematical execution with grants sufficient it terminates. The arithmetic and traversal proof is independent of the small panel. Resource and host stops can occur earlier.

[PROPOSED] build.py unfolds these definitions into resolved sites. Every call argument and every primitive/get/length operand is wrapped in a fresh let with a separately paid local read, including duplicate values. No primitive operand reaches analysis directly after peeling lets. Every literal, local and written site has one path; rules have distinct binders per rule; complete truth-choice analysis arms and final catchalls are explicit. graph model scopecheck tests all sites, binder visibility, arity, distinct position references and final catchalls. This addresses structural conditions but not the full E3 pre-entry runtime checks. Structural interpretation follows E3-b/c and PROGRAM-INPUT; CALL and ANALYSIS's paid argument rules explain why simply reusing equal references would not suffice. A refusal, compressed trace or storage failure must not be promoted to true.

## 4. Complete tiny candidate offered start

[PROPOSED] START-3.json specifies program, pool, declarations, context, complete admission map, offer, finite W/C grant and selection. The proof is pratt.1((3,2,cons(base,nil))). m=2, quotient after dividing by 2 is1; power checks 2² mod3=1, 2¹ mod3=2. Child base gives2. The truth result is truth.1(empty). It includes a3b-pair, export b, no external interruption, serial root; raw K0/H0 labels are exactly context labels, **not** an independently authenticated descriptor. The sole unary entry is main. Candidate grant W=5819, C=345 equals the desk price; modeled path has 2,139 paid events, 259 activations, depth 11. Entry selection [main,entry,1] has selected debit [1,0], immediate available [5818,345]; final modeled pair [0,0]. Ordinary semantic answer is true; I do not claim serialized projection bytes. The ordinary projection omits the linked sample. Under W=0 the entry WorkCheck would refuse with no debit, not return false, conditional on admitted start.

[SOURCE] E3-b entry and work-check row; E3-e linked projection; programme-input restricted strings/mode and scope. B14 tests the graph's form rather than an observed actual choice. START-3 uses compact UTF-8 LF with no mode fields, scopes all sites and has one pool label per distinct value. It is a fully specified **candidate** start, not an authenticated admitted purchase. The actual E3 descriptor named by the page, associated S3/B14 reference dependencies, private record/account and independent admission proof were not supplied; no E3 binaries or old-mode evaluator were invoked to fill this gap.

## 5. Price, including construction; symbolic bound

[SOURCE] E3-b lines 19–47: for two natural operand widths x,y, m=max(x,y), t=bits(2(x+y+2)), the billed work and construction are:

| Event | Work | Construction |
|---|---:|---:|
| Entry, literal, local, ordinary call | 1 | 0 |
| Add | x+y+3(m+1)+4t | bits(sum) |
| Sub | x+y+x+4t+2(m+1) | bits(truncated difference) |
| Compare | x+y+4+4t+2m if widths equal, else x+y+4+4t | 2 |
| Wrong-kind arithmetic | h(left)+h(right)+1 | 0 |
| Tuple with j fields | sum h(field)+j+1 | j+1 |
| In-range get | 2+bits(index) | 0 |
| Out-of-range/wrong-kind get | h(tuple)+h(index)+1 | 0 |
| Length tuple | 1+bits(j) | bits(j) |
| Wrong-kind length | h(subject)+1 | 0 |
| Let, analysis, pattern selection | structural | structural |

Here bits(0)=1 and h(natural)=bits, h(tuple/case)=1. E3 arithmetic work funding before sizing, special construction deficits, failed transactions, and exact ordered evidence are NOT modeled by simply summing successful commits. Actual prefix verification is needed for cut evidence.

[SOURCE, PROPOSED FUTURE] MUL.md uses R=x+y, price W=x+y+R+8t+2(xy+R) and C=bits(product). DIVMOD.md for positive divisor: K=max(1,x−y+1), L'=min(x,y), R=3+K+L', T=y+1+8t, schedule=8x(y+1)+2R for x≥y; for x<y T=8t, schedule=2R; W=x+y+R+T+schedule, C=3+bits(quotient)+bits(remainder). These are future rows and do not buy an actual E3 execution.

[INFERENCE] An explicit conservative upper bound for **valid supplied prime proofs** follows. Let b=bits(root prime), L=2b+2, t=bits(4L+4). Every helper arithmetic intermediate has width ≤L: a residue is <p, products <p², division doubles a divisor at most once beyond n, and all other accumulators fit those bounds. At each certificate depth the sum of log₂ of child primes is at most the sum of log₂ parents (the factors multiply to p−1<p); every prime≥2, so ≤b nodes per depth. A nonbase p>3 is odd and each q≤(p−1)/2; p=3→2 is the last exception. There are at most b+1 levels, hence N=b(b+1) bounds both nodes and edges (separately). The total number of power checks is at most 2N. This counts repeated subtrees as separate occurrences; memorized values do not lower the Loom bill.

Let E_f be the sum of the maximum applicable work for **all written sites** of f, plus each eq/lt subcall's respective site sum including isEq/isLt (all arms, intentionally overcounting). Use upper row prices add 5L+3+4t, sub 5L+2+4t, compare 4L+4+4t, tuple 2L+3, get/length L+3; entry/read/call=1, structural=0. In the later form add conservative rows mul 8L+8t+2L², divmod 6L+13+8t+8L(L+1), by K+L'=x+1. Counts are extracted from the actual graph. Define

- D=(2b+3)E_divN for ordinary form, or E_divN for future.
- M=(b+1)(E_mulN+D) for ordinary, or E_mulN for future.
- Rm=E_remN+D.
- P=(b+1)(E_powN+D+2M+2Rm).
- B(b)=1+E_main+N(E_cert+E_node+E_scan+P + E_scan+E_scanNode+2D+P).

Each activation visits each written site's tree at most once. The D multiplier bounds successive doubled divisors; div helpers have at most one self-call. Each multiplication/power has one halving recursion and the power per level uses at most one exponent division, two products and two reductions. The first structural parent term accounts for node validation and terminal nil scan, the second for each factor obligation (child cert accounted as its own node), two divisions and one negative congruence. Thus the upper bound covers all work in a successful mathematical proof. Every paid row has W≥C, including the future rows with result allowance ≥ actual logical construction. Consequently total construction is also ≤B(b), an intentionally loose independent bound. These are conditional accounting guarantees, not physical memory or wall-clock estimates. The ordinary proof-check work bound grows polynomially with bit width but is very conservative, and not a statement about cost of finding the factorization or certificate.

price_bound.py and PRICE.txt evaluate the formula (no larger proof runs):
| Form | Bound b=11 | Bound b=12 | Last width within 10⁹ work by this bound | Bound at next width |
|---|---:|---:|---:|---:|
| E3 ordinary | 3,219,361,740 | 5,077,412,180 | 8 (634,354,752) | 1,147,122,398 |
| Future primitive | 61,593,324 | 91,043,156 | 20 (963,485,680) | 1,212,402,342 |

This only says when the **bound** suffices. It does not say that the next width costs that much, nor that all certificates outside the restricted valid proof tree satisfy it. In fact the observed 12-bit valid educational sample costs much less. Both the total work and total construction grants must independently fund the events. No practical guarantee is made for arbitrarily large or cryptographic inputs; neither panel nor symbolic bounds qualify a live resource policy.

## 6. Frozen school-scale comparison

[RUN] FREEZE.md and PRE-RUN.sha256 bind the panel description, graphs and model.py before execution. The independent trial-division oracle enumerated 303 primes 2–1999, then the twenty next primes (2003 through 2141, list in RESULTS.json), 30 ordinary composite examples below 3000 (including Carmichael 561,1105,1729,2465,2821), and 14 small malformed proof values. Trial division and small ordinary integer modular powers construct candidate certificates separately from the graph checks; composite claims give complete certified factors of n−1 and a base passing the Fermat check where possible, not all just trivial wrong bases. Malformed classes include noncertificate, wrong payload shape/kind, too-small/outside a, too-small p, missing/extra/unsorted factors, malformed list tags or nodes, and invalid nested proof. Exact structural and mathematical case outcomes are recorded in RUNS-001..004.json in frozen order.

| Cohort | Cases | E3 correct | Later form correct | Max E3 W | Max future W |
|---|---:|---:|---:|---:|---:|
| prime below 2000 | 303 | 303 | 303 | 1,793,310 | 253,186 |
| next twenty primes | 20 | 20 | 20 | 2,090,882 | 278,677 |
| composites | 30 | 30 | 30 | 1,354,753 | 213,077 |
| malformed proofs | 14 | 14 | 14 | 18,123 | 7,151 |

Total 734 desk runs; E3 267,516,182 W / 19,314,694 C, future 46,468,596 W / 1,383,708 C. Combined 68,221,412 modeled paid events, below frozen 120m cap. Max construction in E3 is 157,165 (2113); future 7,102 (2039). Max abstract activation depth 54/53 (1439), under limit. Total work ratio 5.76, not speedup. The largest observed work in either arm remains well below 10⁹. No timing conclusion, no installed runtime measurement, and no large workloads. Sample:

| n | Result | E3 W/C | Later W/C |
|---|---|---:|---:|
|2|true|39/2|39/2|
|3|true|5819/345|2763/135|
|5|true|14160/855|5705/273|
|97|true|275240/18425|57336/2002|
|1999|true|1205192/89271|199590/5520|
|2141|true|1075683/78141|191528/5459|
|561|false|200769/14416|34106/939|
|2821|false|1354753/100056|213077/5926|

The entries paired above are proof validations against the chosen proof, not intrinsic primality decision costs. Graph model uses memoized value-and-cost summaries of function invocations; every occurrence still adds its complete logical bill (same content never suppresses payment). No event stream, identity/ticket or independent decoder replay. Actual counters/required storage and fuel/host refusal handling therefore remain open. [CROSS-CHECK] Parent independently compared all 367 frozen classes against both accepted flags and trial division for the prime/composite cases, checking completeness of the 2..1999 prime list: all agreed (323 accept, 44 reject). This is a separate result check, not independent proof admission or qualified reviewer.

## 7. Python comparison and recommendation

An ordinary Python teaching example can state the same criterion directly with exact natural integer comparisons, multiplication, // and %, modular exponentiation `pow(a,e,p)`, tuple/list destructuring and recursive checking. Each operation uses arbitrary precision integers, with explicit shape and int tests (bool should not count as int). Python's modular pow provides the mathematical arithmetic but its internal native steps and allocations are not the same logical events as Loom. Even an equivalent elementary Python checker does not provide Loom's paid occurrence identities, independent work/construction balances, actual argument origins, reference-visible stops, or linked observations. Counting Python function calls or wall time and calling them Loom work is invalid. Python additionally needs explicit limits and exception handling if its answer will be treated as three-valued proof evidence. 

Conversely Loom pays local/literal reads, ordinary calls, tuples and arithmetic as separate logical events, and requires a complete source/descriptor/admission relationship; a resource cut is a first-class separate outcome. E3's available operations are enough to *express the proof checker* without multiplication or divided integers as primitives. The two hand-defined arithmetic helpers dominate the observed price; future proposed mul/divmod sharply reduce logical work on the same proofs. Neither version discovers missing certificates; neither promises that verifying cryptographic prime sizes is practical. The natural next small acceptance case is START-3, bound to the actual reviewed descriptor and complete admission/record machinery, independently replayed for both observers including the first refusal on each axis. Then a false but well-formed proof and a malformed pre-entry input separate proof rejection, resource-stop and document refusal. The future primitive variant should wait for actual row qualification. 


## 8. Reproduce and interpret

See HANDOFF.md and COMMANDS.md. Run all desk evidence one at a time under the standing 1GiB cap from a fresh scratch containing the 15 exact bound public source blobs. RUNS-INDEX.json gives exact original stream hash and ordered row chunks, which concatenate by JSON-array elements to reproduce the byte-identical minified array plus LF. No repository writes, native build, installed evaluator, cryptographic optimization, or large tests were performed here. No external literature search was needed for the elementary proof; this is not a novelty assertion.
