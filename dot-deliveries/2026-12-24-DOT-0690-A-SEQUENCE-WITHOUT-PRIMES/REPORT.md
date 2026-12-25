# 0690 · A Fibonacci-style sequence without primes

**PARTIAL overall: PASS mathematics, typed E4 source theorem and exact wire graph; arbitrary Value-shape source proof not completed.** New explicit coprime starting pair, 25 prime divisors with residue classes covering all 720 index residues, fully kernel-checked finite certificate and general theorem. The E4 checker is specialized to this fixed covering table, but accepts arbitrary natural starting pairs whose inequalities and 25 row tests hold. The general table checker is Lean, not E4. No native evaluator run or measured finite grant.

## Statement, history and inputs

SOURCE: all 710 staged named/expanded inputs at the card's public pin matched byte length and SHA-256 before use; INPUT_BINDINGS names three shards. The nearest existing mathematical framework is reference/lean/E3-shelf/Shelf/Prime/Lucas.lean's PrimeNat predicate (at least 2; any divisor 1 or the number itself), together with the bound E4 shelf value/Returns bridge from the proofs-joined E4 first patch. Here the same prime predicate is written in core Lean without importing the prime certificate engine. The new claim is a covering argument on an infinite recurrence, not primality of one supplied integer.

MEMORY/UNVERIFIED: Ronald Graham is associated with an early construction of a coprime Fibonacci-style pair whose terms are all composite; there have been later smaller pairs. I remember the pair 1786772701928802632268715130455793 and 1059683225053915111058165141686995, but have not verified its historical attribution or the full covering certificate. My bounded attempts with that pair reached gcd1 but never a full cover of the chosen moduli; at 1,209,600 modulus the tested primes up to 1,000,000 covered 1,204,960 positions. This is not a counterexample to the remembered pair's property. No web or literature search made. I instead found and proved the following pair by an independent finite search; no claimed record or novelty over literature.

Start with index 0:
- a = 2807240916209230752435001593404885846406342607522448611849
- b = 2831964428971149661297894538336282237278444248121500742506
- t₀=a, t₁=b, tₙ₊₂=tₙ₊₁+tₙ.

The 25 rows are in TABLE.json and the 37-line PAGE.md, with columns prime divisor p, rest r, step s; last two JSON fields are optional modular second-coordinate witnesses at index r and r+s. Independent exact trial division establishes all listed p prime (largest 109441); they are distinct. Every residue i=0,...,719 has a row with i mod s=r. The CRT construction chooses (a,b) modulo each p so advancing r times gives (0,1); Chinese remaindering gives the displayed representatives modulo 9349256781070344458174519556426248709562652782165152806430. Both exceed every p, gcd(a,b)=1. No extra lift required.

PROPOSED/EXECUTED construction: scan primes ≤1,000,000 whose Fibonacci rank divides 720 using exact fast-doubling mod p; choose one residue per distinct prime via seeded coordinate descent (seed690; fixed 20,000-restart maximum, found complete cover at restart2). 25 rows, none removable singly. Search code and finite search logs included; no minimality claim. Trial division and independent modular recurrence verification in verify-table.py, TABLE-VERIFY.log. The search heuristics are not trusted by the theorem.

## Why the finite checks suffice

Let A_n(x,y) be the pair formed by n applications of (x,y)↦(y,x+y). This operation is linear over naturals, and A_(r+s)=A_s∘A_r. For a row (p,r,s), check p>1, both starts>p, 0<s, r<s, s|M, p divides first(A_r(a,b)), and p divides first(A_s(0,1)). If p divides x then linearity implies p divides first(A_s(x,y)): it is x·first(A_s(1,0))+y·first(A_s(0,1)). Induction gives p divides t_(r+ks) for every k. Because M>0 and every remainder mod M is covered, and each s divides M, every n falls into one of these classes. Both starts are strictly larger than every listed divisor and addition maintains that lower bound, so t_n cannot equal its divisor. No positive prime term can satisfy the proper-divisor witness. No need to assume the row modulus is prime for the general soundness theorem; the concrete moduli happen to be prime. Coprimality of starts is separate (not needed for a proper divisor proof).

KERNEL: CoverFib690.accepted_no_prime establishes precisely ∀ n, ¬PrimeNat(term a b n), from Accepted(a,b,M,rows). Concrete690.tableCheck_sound proves literal Bool finite table acceptance implies Accepted; check_no_prime joins them. Concrete690.concrete_checked, concrete_coprime and concrete_no_prime all passed, standard axioms only. The concrete check evaluates all 25 local obligations and all 720 remainders. No infinite enumeration.

## E4 source program

FibE4690 defines a one-definition E4 source graph specialized to the validated table. It reads the two natural starts, compares with 109441, then for each row computes the linear coefficient formula for t_r and its remainder modulo p using E4 mul/add/divmod/get, with a comparison to zero. The coefficients are computed naturals from advance 1 0 r and advance 0 1 r. Source result yes is truth.1, no is truth.0. The table's fixed step and coverage facts are proved once by Concrete690; the program doesn't recompute them. It doesn't test gcd for every alternate start (not needed for a no-primes claim); the constructed demonstration's gcd is independently kernel checked.

KERNEL R5: yes_typed_no_prime proves that on every natural-pair input, actual source program.value returning yes implies no term prime. Actual source row evaluation is proved by structural induction on the finite row list, and the natural bound guard is proved parametrically over row lists before specializing it. right_returns establishes an actual E4 Returns with yes at some price for the displayed pair; wrong_returns establishes an actual Returns with no at some price for (a+1,b). The latter is mathematically wrong evidence for this table: a was 0 mod7 at row r=0, a+1 is not. Not a claim the altered sequence ever contains a prime. No arbitrary mutation or runtime fault probe.

make-program.py emits the public E4 graph and two ordinary example starts, containing 394 distinct sites. Their large finite grants are a proposed replay budget, not a verified price claim; the source theorem supplies existence of a price, not a measurement. The native reference/compiler, physical timing and canonical record comparison are NOT RUN. No internal event streams generated. Final source/JSON identity and all-input soundness status reported at end.

## Lean alone versus E4 and visitor choice

The same concrete Lean claim needs only:

    example (n : Nat) : ¬CoverFib690.PrimeNat (CoverFib690.term CoverFib690.a CoverFib690.b n) :=
      CoverFib690.concrete_no_prime n

after importing Concrete690. Behind that line are the generic proper-divisor theorem and a checked finite table; this is the shortest honest universal display. I would show the visitor the table and the two-coordinate recurrence first, with the Lean single-line theorem as the formal anchor. E4 is interesting because an ordinary mathematical program can return yes on a new pair for these same rows and the proof connects that answer to the infinite property. It is not shorter than Lean for this fixed certificate and says nothing about efficiently finding a table or succeeding with arbitrary allowances.

Independent page-only reader: term10 is index9, 9 mod4=1, row p=3. Direct residues a≡1,b≡0 mod3; indices0..9: 1,0,1,1,2,0,2,2,1,0. Hence 3 divides term10 and the term is larger than both starts. Reader did not inspect search, model or proof. Exact separate verification gives term10 155238849825412934285263447764936198842000299194102446094033.

## Reproducibility

Linux Lean4.34.0 core only -j1 -s65536, VAS8GiB, 150s proof timeout, shared lock wait180s. Python heavy searches bounded 1GiB, 30/60/90/45s caps, exact arithmetic; no search cap reached. Failed proof attempts retained, including R2 bad_alloc at 8GiB and R3/R4 kernel deep recursion on concrete row-list specialization; not passes. R5 parametric guard proof independently compiles with only propext, Classical.choice, Quot.sound. E4-CACHE.json records specific bound source and object hashes for 12 reused exact-source E4 meaning/core dependencies, patch source extracted byte-identical. No unknown source fetched. COMMANDS.md describes commands.

### Final dispositions and actual scope

PASS wire graph binding: FibWire690.graph690_eq proves the independently reified finite program.json AST equals the actual FibE4690.program, by kernel reflexivity, audited propext only. This does not prove general decoder/admission correctness. Two starts are source-compatible mathematical examples; their grants were not run.

PARTIAL arbitrary-input E4 theorem: the separate FibAll690 module for every Value shape, including non-natural inputs, was interrupted by exit137 under the 8GiB bounded environment with no diagnostic output. The source proof draft remains unestablished as .lean.txt; typed natural-pair theorem and right/wrong Returns remain fully kernel checked. This is the precise unfulfilled part of the requested all-input E4 proof. No further retry or resource increase. The general Lean table theorem is fully established for every accepted table. Overall PARTIAL, with mathematics, typed E4 theorem and exact static graph binding PASS.
