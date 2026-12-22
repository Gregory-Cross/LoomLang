# A finite verification of a quadratic nonresidue modulo 127

**Author note (proposed computational format).** This is an elementary known theorem, not a novelty claim. The mathematical argument and an independently computed finite table below establish it. The accompanying Loom start has been checked by an independent arithmetic calculation and evaluated in a desk model of the proposed E3 rules. It has **not** yet been executed by Loom's accepted evaluator: the computational proof citation remains conditional on that later check.

## Page 1 — statement and reduction

**Theorem.** For every integer x, 127 does not divide x²+1.

**Proof reduction.** By Euclidean division, there is exactly one r in {0,...,126} congruent to x modulo 127. Replacing r by 127−r does not change the congruence class of its square. Thus some i in {0,...,63} satisfies i² ≡ x² (mod 127). Write rem(y) for the unique least nonnegative residue of y modulo 127. Since 127 divides x²+1 if and only if rem(x²)=126, it remains exactly to check the sentence

> P: For every integer i with 0 ≤ i ≤ 63, rem(i²) < 126.

Conversely, if P is false, its counterexample is itself an integer violating the theorem. This is an equivalence, not a statistical sample.

The finite check does not need multiplication or division. If s=rem(i²) and d=2i+1, then (i+1)²=i²+d. For i<63, d≤125, hence 0≤s+d≤251<254. The new residue is therefore t=s+d when t<127, and t−127 otherwise. Each reachable s is in [0,126].

**Checker.** Here is a readable mathematical rendering of all the definitions in the attached [START.json](START.json). The notation "if" means an E3 Compare followed by case analysis of its admitted order choice; it is not a separate proposed form.

~~~
main(z): check(z,z,1)                       # offered z = 0
check(i,s,d):
    if s < 126:
        if i < 63:
            let t = s + d
            if t < 127:
                check(i+1,t,d+2)
            else:
                check(i+1,t-127,d+2)
        else:
            1
    else:
        0
~~~

Assume a normal returned result, not a stop, and choose the paid finite start with initial z=0. All local and literal reads yield their indicated values. Induct on 63−i: at each invocation of check, its state satisfies s=rem(i²), d=2i+1. It returns zero immediately exactly if the current inequality fails. If i=63 and that inequality holds it returns one. Otherwise the continuation has correct state for the next integer by the recurrence just proved; its remaining number of checks decreases by one. The call forwards its answer unchanged. Thus main(0) returns **one if and only if P**, and zero if and only if an index fails it, whenever the check returns. This is why the program answers that finite sentence rather than just a correlated numerical test.

<div style="break-after: page; page-break-after: always;"></div>

## Page 2 — evidence and conclusion

**Computational record (author desk evidence).** Exact start bytes: 2,099, SHA-256 c5b57cbf0a2568a5d61a0dbf72be3882cd4c566546d8423f122e9989a014ff9d; one offered natural zero, one unary entry, serial root, no interruption, proposed a3b-pair profile. The grant is (50000,10000). The site-by-site justification of the encoding is in [REPORT.md](REPORT.md), including its distinct argument witnesses.

Fresh ordinary and linked-exact *desk-model* runs each return the natural 1. Each has 1,334 paid events; total debit (20622,1710); final availability (29378,8290). Entry is the selected event in the linked observation, with debit (1,0) and immediate availability (49999,10000), not the terminal availability. The logical run reaches 64 checker activations with i=0,...,63. The recurrence wraps by subtracting 127 on 31 of its 63 advances. The initial grant covers the independent total and all of its nonnegative prefixes, so the modeled run needs no fuel cut.

An independent calculation uses direct squaring instead of recurrence: compute k² mod 127 for every 0≤k≤126, test equality to 126 and count the distinct residues. It yields zero occurrences of 126 and 64 distinct residues. The entire table is in [INDEPENDENT.json](INDEPENDENT.json). It independently computes all eight paid-row counts and debits for the checker path, without evaluating the start graph; each equals the desk trace. There is a simple nonvacuity control: in a fresh variant replace the threshold 126 by 4; the checker returns 0 at i=2, s=4. A zero-work control returns a work stop, not a negative mathematical answer.

**Conclusion.** The direct finite calculation verifies P, and the reduction proves the stated theorem. The proposed Loom proof citation deliberately awaits review of the same start bytes, the actual descriptor and the completed actual evaluator run; a reader must not treat the author model as that run. On successful independent replay, the same induction lets the returned one carry the finite case check instead of trusting a separately printed table.

**What remains trusted.** The reader checks the hand reduction, the actual start-to-notation correspondence, the exact arithmetic and proposed transition rules; trusts or checks the independent evaluator, its pinned descriptor and build, input bindings and integrity of the complete run evidence; verifies that the run returned and was not refused, incomplete or stopped; and checks the correspondence from its correctly observed natural one to P. This note assumes nothing about elapsed time, physical memory, compiler agreement or general termination of recursive Loom definitions. The ordinary output must not be interpreted as a proof of a broader theorem or a checked manifest. The syntactic totality certificate proposed on the supplied CERTIFICATE page does not cover this decreasing self-call. Its termination proof here is mathematics on the specified bounded state.
