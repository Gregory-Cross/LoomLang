# Pure arithmetic proof of packed prime count

**SOURCE (Lean 4.34.0 core kernel, run on Linux by Dot):**
Sieve604.packed_answer_correct (n : Nat) :
  Fold604.fold (sourceSieve n) 1 n = primeCount n
compiled with only propext, Classical.choice, Quot.sound. No
sorry in the five final source modules. No unproved mask,
fold, width or prime-arithmetic premise remains in this pure
theorem. The pure arithmetic proof does not itself establish
a particular Loom program's source/value correspondence, paid
allowances, interruption behavior, or native implementation.

PrimeNat is definitionally the predicate written in the bound
three-proofs-read clean/04-prime.patch, arithmetic section:
2<=n and every natural divisor is 1 or n. Not a theorem that
different prime notions agree; it is the same definition.
primeCount sums that predicate over exactly k=0,...,n-1.

## Proof structure and exact definitions

* Sieve604.lean: if k>=2 is not prime, a nontrivial divisor
  gives k=a*b, a,b>=2. Take min(a,b), a proper divisor d with
  d*d<=k. Alive n p k says k<n, k>=2 and no proper divisor of
  k in [2,p). Strike (bitwise AND with ALL XOR mask) advances
  p, provided mask selects exactly proper multiples of p
  inside n. At p*p>=n, every composite k<n with k>=2 would
  have such a divisor d<p; thus survivors iff prime below n.
  Initial low n ones XOR3 for n>=2, zero for n<2. Finite
  loop has fuel n, enough because p increases. Count of bits
  equals the number satisfying the predicate.
* SieveJoin604.lean: initial n=ALL-3 follows from bitwise
  extensionality for n>=2. The actual Periodic604.strike
  (repeatMask 1 p n shifted by2p, then AND ALL) has precisely
  the needed proper-multiple bit predicate: p|k and k>p
  iff p|k and k>=2p, for p>0. Recursion with square guard and
  no explicit fuel equals the finite loop; sourceSieve_prime_bits
  is unconditional. sourceAnswer_correct counts surviving
  bits as primes.
* Swar604.lean: pack width h lanes by little endian
  a+2^h*pack h tail; each lane <2^h. Prove exact bitwise
  split of a high word and low portion via testBit equality.
  Periodic mask selects even-indexed lanes, and after right
  shift h selects odd-indexed lanes. Arithmetic sum equals
  pack width2h of adjacent lane sums, with implicit zero
  partner when the last lane is single. pair_stage is the
  exact bitwise-to-arithmetic step for any prefix-correct mask;
  no probabilistic or finite-census claim.
* SwarJoin604.lean: exact lane count criterion n<=h*l and
  h*i<n for every i<l. Pairing preserves it under h doubling.
  The repeatMask of h low ones with spacing2h spans a
  multiple of2h at least n, therefore covers all occupied
  h-width lanes (including padded end). Each lane <=h, hence
  <2^h; pair sum <=2h remains <2^(2h). This gives no carries.
  Initial 1-bit lanes reconstruct z for z<2^n and their sum
  equals bitCount n z. When h>=n no more than one lane exists;
  its value is exactly the invariant total. All-width actual
  Fold604.fold z 1 n = bitCount n z, under only z<2^n.
* SieveFold604.lean: every set bit of sourceSieve n lies below n,
  so its value is <2^n (core high-bit characterization). Thus
  the actual SWAR theorem applies, and packed_answer_correct
  is the unconditional result, all natural n including0,1,2.

These are exact arithmetic definitions matching the frozen
sieve/periodic/packed-fold schema, not claims of evaluator execution.
A separate source bridge must bind the actual written source to
these recurrences; its premises/status are distinct.

## Reproduction

Use bound Periodic604.lean and FoldSpec604.lean (other author on
this same card). Compile five final modules in order:
Sieve604, SieveJoin604, Swar604, SwarJoin604, SieveFold604.
Lean 4.34.0 official core, -j1 -s65536, 8 GiB virtual-address
cap (4 GiB gave thread-creation failure before elaboration),
150s maximum each through shared slot. All final invocation
logs report exit0; final-join.log explicitly lists only allowed
axioms. Earlier failed elaboration/control logs retained locally
as provenance; their sorryAx diagnostics are failed runs, not
admitted proofs or delivered source.
