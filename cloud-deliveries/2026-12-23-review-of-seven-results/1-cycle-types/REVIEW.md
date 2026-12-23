# 0329: every partition of n is a cycle type with inversions = major index

**Verdict: PASS WITH NITS.** The Lean theorem is proved and says what it should. No fault in the proof, the definitions or the build. The nits are about wording and size (below). None needs a change before use.

## Is it right?

Yes. INFERENCE, each point checked by me:
- **Statement.** `Target` (Construct.lean:99) covers every n > 0 and every list of positive parts with sum n, in any order, repeats allowed. It names the permutation by a program (`witness`), so it is stronger than "there is one". `List.Perm` compares with multiplicity.
- **Definitions.** For a permutation list the defaults (`getD 0`, a search that finds nothing) are never reached; the proof by hand is in EXPECTED.md. The first part of `Target` ensures that the list is a permutation. The premise is not empty: [n] satisfies it.
- **Same meaning, proved in Lean.** `Own.lean` restates the theorem from scratch: a permutation is a function on {1..n}; inv counts pairs i<j; maj is a sum over descents; "cycle type" says that, for each m > 0, exactly m·(number of parts m) places lie on a cycle of length m. The proof there uses 0329. It includes n = 0. `inv_eq` and `maj_eq` hold for every list, not only for permutations.
- **Proof.** Lean's kernel (the small part that checks each proof step) accepts all of it, with only Lean's three usual axioms: propext, Classical.choice, Quot.sound.

## Can we use it, and for what?

Yes: as the settled proof of the theorem, and `witness` as a program that gives such a permutation for any partition without a search. Of use elsewhere: `interval_equal` (inv = maj for every word whose prefixes are intervals) and `orbit_count_law` (in any permutation, m·(number of m-cycles) places have first return m).

It is the short proof of the previous review in other clothes. Both give the same permutation, for all n; see HOW-THE-PROOF-GOES.md.

## Nits: what to correct, nothing first

1. REPORT.md:28 and LEMMA-STATUS.md count 155 modules as the proof. `FullProof` needs 148. Orbit, OrbitConj, OrderDefs, OrderArithmetic, OrderZero, PointClass and ActualPointClass (140 lines) are built but not used, and neither page says so.
2. `Target` leaves out n = 0 (Construct.lean:100). True there too, and one line; `Own.lean` has it. REPORT.md:7 says "positive integer n" honestly.
3. The literature line rests on 0324 (Thibon 2001, Theorem 1.1 and Corollary 1.2). I didn't open the paper, nor did the previous review. The proof doesn't use it.

No patch: no delivered sentence is false.

## What I did

| check | result | planted fault seen |
|---|---|---|
| Build of all sources in an empty folder with my script, Lean 4.19.0, three at a time (`build.py`) | 155 of 155, 18 s, one harmless warning (unused variable) | see `faults.out` |
| Faults in a copy: changed key sign; maj counted from 1; one wrong bit; a false lemma | each stops the build | 4 of 4 |
| `sorry` planted: beside the proof, and in `orbit_count_law` | the first as a warning at its module and in `Audit.lean`, the second in the axioms of the final theorem | yes |
| Text search for sorry, axiom, native_decide, unsafe, partial, extern, implemented_by, macro, syntax, notation, instance, attribute, set_option and more | only in comments; one `deriving Repr, BEq, DecidableEq` for the points; no compiled files delivered | – |
| `Audit.lean`: walk through all constants | FullProof: 148 modules, 529 theorems with Lean's automatic ones, 0 axioms, 0 opaque; nothing defined outside the namespaces Construct and SignedOrder; my own axiom walk finds the same three | planted axiom listed |
| Second pass of every module through the kernel, one by one | 156 of 156 accepted (the 155 and `Own.lean`) | a false theorem stored unchecked: `#print axioms` sees nothing, the second pass refuses it |
| Definitions against ordinary ones, all 5,914 permutations of n ≤ 7 (`defs.py`) | 0 differ | 5 faults, seen on 154 to 5,913 |
| Lean's own values, 874 permutations of n ≤ 6 (`eval_check.py`) | all agree | yes |
| `witness` by Lean, all 508 partitions of n = 0..14 | all right, equal to my transcription | changed key sign: 166 wrong |
| All 512 orderings of the parts, n ≤ 9 | all right; the word doesn't depend on the order | – |
| Same word as in the short proof, 272 partitions of n ≤ 12 | 272 equal | inverse word instead: 223 differ |

The compiled code that Lean stores beside each definition (276 entries marked unsafe) is not part of any proof; the kernel doesn't let a theorem use it.

REPORT.md, sentence by sentence: 155 modules and 223 theorems, true, and all source hashes match PROOF-MODULES.tsv. 507 partitions and the counts by n, true. [2,3] gives [4,3,2,5,1], cycles (1 4 5) and (2 3), both numbers 7, true. 486 cases with two blocks and 21 with one, true. The hash of the witness table, true. Five failed attempts, and 11 + 43 + 101 modules, agree with the logs. "No … used as a premise": true. "Ordering of repeated parts is immaterial": true. All 280 files listed in OUTPUT_BINDINGS.json have the hash given there.

## NOT RUN

- The author's scripts (`replay_all.sh`, `test_witness.py`, `check_signed_order.py`), and the author's limits of 1 GiB and 5 s.
- The separate program lean4checker: not in the toolchain. `Audit.lean` uses the same replay function of Lean's library instead.
- The 196 input hashes: their two commits are not in this clone.
- One fault announced in EXPECTED.md (parts of size 1 dropped).
- A checker of Lean proofs not written by Lean's authors.

Run: `build.py LEAN SRC ORDER WORK`, then `Own.lean` and `Audit.lean` with LEAN_PATH set to WORK/olean, `defs.py`, `eval_check.py`, `faults.sh`, `count.py`.
