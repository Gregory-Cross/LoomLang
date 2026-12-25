# The exact new statement

**SOURCE/ACTUAL KERNEL E3.** LoomE3.Pell683.all_pell_e3_683
in AcceptedE3683.lean, for every natural d and hypothesis
hn : ∀ s : Nat, s*s ≠ d, proves there exist naturals s,x,y,
a list rs of triples of naturals, and an E3 price pair p such that:

1. s² < d < (s+1)²;
2. checkedRows d s (Pell.start s) rs;
3. rs.length < 2*d;
4. x>0, y>0, x²=d y²+1, and each positive Y with
   X²=d Y²+1 satisfies y≤Y and x≤X;
5. Returns Shelf10.shelf (Shelf10.inputV d s x y rs)
   ShelfPell.least p;
6. there exists o such that Runs Shelf10.shelf none
   (Shelf10.inputV d s x y rs) p o and o.result=.returned
   ShelfPell.least.

InputV is the actual graph's tuple (d,x,y,0,s,period), not
a generic Pell algorithm. The value least is pell.0(⟨⟩).
Returns additionally says every sufficient pair (componentwise
no less than p) yields the ordinary result; the final conjunct
exhibits the exact p as an allowance and a no-cut run. The
theorem establishes no numerical uniform bound on work or
construction independent of the evidence, no fixed finite
host runtime, and no admission/loader/native implementation
refinement. The finite row count is an exact mathematical
evidence bound, not logical cost.

**INFERENCE.** Code matching the period exists, not merely an
unrelated x,y: rowsFrom683 computes each transition from
index 1 through first positive index L where z=1, and the
existing checkedRows predicate is proved on that exact list.
The prior acceptedSmallest and checkedAnswerSmallest prove
leastness. No assumption of a pre-existing period, number
theory existence axiom, real numbers, or correctness of a
guessed certificate remains.

**SOURCE/ACTUAL KERNEL E4 DRAFT.** LoomE4.Pell683.all_pell_e4_683
in AcceptedE4683.lean proves the analogous universally quantified
statement with precisely the same first four mathematical conditions,
and conditions 5–6 using E4 Returns and Runs, ShelfPell.program,
ShelfPell.inputV, ShelfPell.yes and an E4 price pair. It uses the
actual acceptance theorem from the independently rebuilt bound
E4 draft source closure. The complete kernel audit passes with
only the standard three axioms. This is a distinct exact source
graph, not the currently committed E3 example graph, nor an
installed E4 shelf integration.
