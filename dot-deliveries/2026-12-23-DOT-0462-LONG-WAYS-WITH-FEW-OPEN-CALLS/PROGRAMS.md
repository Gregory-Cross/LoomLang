# Resolved candidates and proof (SOURCE / PROPOSED / INFERENCE)

SOURCE: 0435 checker.py Program.primes: the original power performs a call before its square, so is not in last place. Its prime_loop and gcd already recurse in last place; changing them just to make new text would alter the paid trace for no stack gain. Prime checks and their order are kept exactly (see 0435 PROGRAMS.md): q>1, k>0, n=kq+1, n<q², 1<a<n, pow(a,n-1,n)=1, gcd(pow(a,k,n)-1,n)=1. The certificate starts q=2, visits every row in order, and finally requires q=target. Factorization retains its product and both certificate tests, with the second certificate attempted only after the first succeeds. The calls from prime_loop to prime_step, prime_step to powmod/gcd, and powmod to pow_loop remain genuine frame-opening calls; only own-definition self tail calls reuse their compiled frame.

PROPOSED: readable old power, five source/pseudocode lines, not actual Loom textual grammar:
```
powmod(a,e,n):
  if e=0 return 1
  z = powmod(a,e >> 1,n)
  r = (z*z) mod n
  return if e&1=0 then r else (r*a) mod n
```
PROPOSED: new power, seven readable lines; division remainder obtained from divmod's second field:
```
powmod(a,e,n): return pow_loop(a,e,n,1)
pow_loop(a,e,n,b):
  if e=0 return b
  r = if e&1=0 then b else (b*a) mod n
  q = e >> 1
  if q=0 return r
  return pow_loop((a*a) mod n,q,n,r)
```
PROPOSED: certificate traversal remains four readable lines:
```
prime_loop(rows,i,q,target):
  if i=length(rows) return (q=target)
  r=rows[i]
  if prime_step(q,r) return prime_loop(rows,i+1,r.n,target) else return 0
```
The final call of prime_loop is its own; gcd exactly the same original Euclidean self call. All arithmetic happens before self-tail invocation. The factor entry retains two calls to prime_loop as conditions, so requires bounded new frames per pass, not a frame per exponent bit or certificate row.

INFERENCE: assume n>1, nonnegative natural a,e, b=1 at entry, and funded execution. Let a0,e0 be original operands. Loop invariant b*a^e congruent to a0^e0 (mod n); if e=2q+rbit, replace b with b*a^rbit modulo n and a with a² modulo n, exponent with q. This preserves the invariant and q<e for e>0. At q=0, e=1, the selected r is reduced; e=0 at first entry returns 1, already canonical n>1. Termination is by e descending; therefore the answer is exactly the canonical power residue. Old power by induction reproduces the same canonical residue (base 1; squaring then possible multiplication reconstructs exponent). In the prime program every power operand n follows successful guards q>1,k>0,n=kq+1, hence n>=3; a is a checked natural with 1<a<n. Both exponents n-1,k positive. Every row test is unchanged and both loop and certificate target check therefore accept exactly the same supplied natural certificates. This is not equality of paid records (site, debit, formation IDs can differ); equivalence above assumes sufficient resources and establishes only mathematical result. At low grants new and old may refuse in different places; no assertion of exact metered interchangeability. Ill-shaped inputs and other profiles are not covered by the proof.

SOURCE: 0458's prior non-tail power failure was controlled stack guard while the evaluator returned1 on prime50; native exit 0 was insufficient. SOURCE: compiler/m2/machine/arms.py tail_calls (function around line 258) follows result carriers; compiler/m2/machine/calls.py storage (around line 828) explicitly keeps only self tail calls in-frame. compiler/m2/runtime/a1_runtime.c event_step, a1_tail: non-tail CALL at A1_DEPTH 64 tests stack guard. Bound 64 applies to compiler frame levels, not all host memory or to arbitrary abstract semantics.

## Structural tree count, explicit work

PROPOSED: leaf is (0,(),()), fork is (1,left,right), well-shaped finite tree. Original:
```
walk(t):
  if t.tag=0 return 1
  return walk(t.left) + walk(t.right)
entrypoint(x): return walk(x)
```
Replacement:
```
walk(w,v):
  if length(w)=0 return v
  t = w[0]; z = w[1]
  if t.tag=0 return walk(z,v+1)
  return walk((t.left,(t.right,z)),v)
entrypoint(x): return walk((x,()),0)
```
w is either () or pair (current, pending); each fork creates two ordinary pair values and both children are visited. Invariant v + sum of leaf counts of trees in w equals original leaf count; each leaf removes one task and adds one, each fork replaces one task by its two children without changing sum. Remaining total node count strictly decreases by 1 per step, so a finite tree terminates. Same result as structural sum by induction. Record cost changes: new tuple formations, reads/length, accumulator additions; see actual price table. O(height) pending node references for depth-first left-to-right traversal in an ordinary tree; this is not an O(1) memory algorithm even though its self-call has fixed frame depth. For a one-pass descent using only child pointers, after descending a left branch and retaining no right-root pointer, the original right subtree is no longer available; such a continuation must be retained somewhere, recomputed by rescanning from a retained root, or encoded in a different representation. We do not claim an impossibility theorem against all algorithms (threaded trees, parent links, rescans, arithmetic encoding are counter-options). The finite task list could be made a separate algorithmic cost dimension, rather than falsely claiming tail calls erase all open work.

For a full binary tree with L leaves (L−1 forks), the replacement explicitly forms one initial pending pair and two new pending pairs at every fork, i.e. 2L−1 pair formations and logical construction at least 3(2L−1) cells for those pair forms alone under the bound tuple row; the old direct walk does not form those pending pairs. The empty sentinel construction and other events add costs. If h is input tree height, at most h+1 pending tasks are represented at the logical DFS frontier (including current task). This does not bound transient owners of old lists, shared-value storage, administrative memory, or reference runtime activations. In the generated balanced controls, identical subtrees may share stored nodes through pool interning; the count is over unfolded occurrence positions, not unique pool identities.

For the mathematical acceptance claim itself (SOURCE: 0435 PROGRAMS.md; INFERENCE independent restatement), induction on certificate rows begins with prime q=2. Fix a prime divisor p of a passing n. Fermat-test equality gives a^(kq)=1 mod p, hence a a unit mod p. The gcd test excludes a^k=1 mod p. The multiplicative order thus divides kq but not k, so, since q is prime, q divides that order (even if q itself divides k), which in turn divides p−1. Consequently p≥q+1>sqrt(n), since n<q². A composite n has a prime divisor at most sqrt(n), contradiction. Every passing row is prime; the terminal q=target check ties the proof to the supplied target, rather than accepting a substituted claim. An invalid or resource-stopped certificate does not establish composite. This argument is ordinary mathematics; the card's new executable evidence does not itself provide a mechanically checked universal theorem.
