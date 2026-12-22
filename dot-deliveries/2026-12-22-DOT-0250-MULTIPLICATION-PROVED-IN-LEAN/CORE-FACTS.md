# Lean core facts, proof strategy, and uncertainty ledger

**PROPOSED / NOT RUN.** The file imports only Lean from the Lean 4 distribution, not Mathlib, Std, or a project library. No version is installed/queried for execution under this card; the independent reviewer owns actual Lean compilation. In particular, a successful Python computation is not a proof-elaboration result. The proof text has no proof admitted on trust.

## Named expected core facts

These are the precise statements used (aliases/signatures need verification by the independent Lean reviewer). The surrounding scripts are explicit eliminations of inductive hypotheses or closed arithmetic equalities.

| Expected core name | Mathematical use |
|---|---|
| Nat.mod_add_div v B | v % B + B * (v / B) = v |
| Nat.mod_lt v hB | v % B < B for hB : 0 < B |
| Nat.div_lt_iff_lt_mul hB | v / B < t iff v < t*B (here t=B and hB : 0 < B) |
| Nat.le_of_lt_succ | u < n+1 implies u ≤ n |
| Nat.mul_le_mul | a ≤ a' and b ≤ b' imply a*b ≤ a'*b' |
| Nat.add_le_add | combine two weak inequalities by addition |
| Nat.lt_of_le_of_lt | combine weak then strict inequality |
| Nat.succ.inj | successor equality yields equality of predecessors |
| Nat.succ_le_succ | monotonicity of successor |
| Nat.zero_le n, Nat.le_refl n | lower bound zero and reflexivity |
| Nat.mul_add, Nat.add_mul | distributivity on naturals |
| Nat.add_zero, Nat.add_comm, Nat.succ_add | right identity, commutativity, successor addition |
| List.nil_append, List.cons_append | recursive equations for list append |
| congrArg | equal arguments yield equal function values |
| list equality decision instances | ten finite examples are closed decidable equality |
| True.intro, And.intro, Or.inl, Or.inr, constructor elimination | ordinary inductive introduction/elimination |

The default simp calls in the trivial empty-list/zero cases rely on the generated recursion equations of this file plus standard core reduction facts for list length/append, successor nonzero, Nat.zero_add/Nat.add_zero, Nat.mul_zero/Nat.zero_mul, and the ordinary if-then-else equations. The nontrivial algebra deliberately uses simp only on one of Nat.mul_add or Nat.add_mul, then ac_rfl to permute explicitly displayed finite sums/products. No library tactic is asked to discover an invariant, make a search for a proof, or settle an unbounded arithmetic obligation. decide is confined to closed numeric inequalities and list computations.

## Specific uncertain places and alternative ways to elaborate

Every mathematical subgoal is accounted for in HUMAN-READING.md; these are syntax/elaboration uncertainties, not waived hypotheses.

1. **Lines 121, 152 (quotient/remainder facts).** The order of operands in the remembered core division/remainder names and explicit positive-divisor hypothesis needs checking. If Nat.mod_add_div is spelt/order differs, use Nat.div_add_mod and commutativity to orient the same Euclidean division law. For carry strictness, alternatively suppose B ≤ v/B. Multiply by B using monotonicity to obtain B² ≤ B*(v/B) ≤ v%B+B*(v/B)=v; contradict accumulator_lt. This proof needs no search or solver. It makes clear that the denominator is positive and the bound uses exact natural multiplication.
2. **Lines 132–167 (large numerals).** The change tactic asks definitional conversion of the numeral B and B² to successors of the predecessor literals; Lean kernel numeral reduction is expected to handle these. If a conversion is rejected, establish the corresponding *closed* numeral equations with decide, rewrite, then apply Nat.le_of_lt_succ. The same alternative applies to the 64-bit limit. Large literals are values, not array sizes in the proof or desk run.
3. **Aligned lengths (171, 204, 227, 257, 370, 390).** The scripts exploit definitional reduction of List.length (d::ds) to the successor of ds.length. If the core's definitional equations choose another orientation, explicitly rewrite List.length_cons (or core's corresponding generated equation), Nat.succ_eq_add_one if needed, then Nat.succ.inj. Impossible aligned empty/cons cases reduce to zero = successor, disposed by constructor disjointness or Nat.succ_ne_zero. No underflow or missing digit is an assumed proof case.
4. **Structural induction binders (all generalizing blocks).** Lean is expected to revert precisely the hypotheses depending on the generalized lists or carry. If its binder order differs from the displayed application, give the generalized motive explicitly: ∀ aligned z,c, row conclusion; ∀ aligned z, outer conclusion; and the corresponding words premises for range. The handwritten induction in HUMAN-READING.md gives the exact premise and argument for every recursive application. This is a notation/elaboration repair, not proof discovery.
5. **Closed algebra (191, 289–299, 349–359).** ac_rfl is expected from Lean's core tactic environment, with natural addition and multiplication associative/commutative. If the tactic's registration differs, use explicit rewrites with Nat.add_assoc, Nat.add_left_comm, Nat.add_comm, Nat.mul_assoc, Nat.mul_left_comm, Nat.mul_comm; all sides are the same expanded monomials (in row_algebra: l, B*h, B*a*y, B*z before substitution; a*b, d, c, B*a*y, B*z after substitution). The outer row uses low r, B*V(high r), B*V(as)*V(ys), then replace V(r) by a*V(ys)+V(zs). This fixes the exact rearrangement independently of tactic behavior.
6. **Equations of list recursions involving match (421, 453–620).** Some proof steps use simp only on the equation of a recursive function and a known match scrutinee; generated equation names may differ, and a tactic may finish an equation before a following rewrite. The alternative is one explicit calc applying each defining equation after cases, followed by constructor congruence. The zero-suffix argument is decided by the two actual cases of trimAux ds, then d=0 versus d≠0; no unsupported fact about list reverse or a library trim is used. The exact C prefix property is trim_suffix, under the nonempty input premise.
7. **Computations (examples).** decide is a closed elaboration in Lean on the ten small natural lists. If kernel limits or elaboration differ, split the proof into explicit evaluations of each step and append, retaining the exact expected lists; do not replace computations by an assumption or by an installed C result. The independently executed Python examples agree. The theorem text remains frozen so that the reviewer knows what was originally proposed.

No theorem about physical pointer validity, disjointness, signedness, byte representation, allocator, C-semantics correspondence or installed Loom runs follows from these proofs. No terms were filled with placeholders for unproved mathematics; the unexecuted status concerns proof elaboration, not a claim that these names were checked on a particular core distribution.
