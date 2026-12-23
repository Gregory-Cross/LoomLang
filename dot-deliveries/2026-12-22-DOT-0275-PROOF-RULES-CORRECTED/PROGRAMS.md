# Two new total-correctness proofs
**PROPOSED.** List of naturals represented by a fresh declared choice list/2: nil=list.0(ε), cons(h,t)=list.1(tuple(h,t)); finite proper rooted inputs. This differs from 0265's immutable tuple representation: cons permits arbitrary result length using fixed written tuple arities. N=option.0(ε); N and nil below are admitted pooled literals, each read pays. All occurrences freshly resolved, branch binders distinct; each top plain unary, positive calls, exhaustive branches. No direct or let-peeled analysis as live primitive operand. Paper resolved notation, actual M2 offer/admission not asserted.

## Maximum (option result)
    main(xs) = case xs of list
      .0(z) => N
      .1(p) => mx(get(p,1),get(p,0))
    mx(xs,b) = case xs of list
      .0(z) => option.1(b)
      .1(p) =>
        let x=get(p,0);
        let t=get(p,1);
        case compare(x,b) of order
          .2(z) => mx(t,x)
          else => mx(t,b)

R0/R2/R10 evaluate the admitted subject once; empty chooses R1 N. Nonempty R13 gets tail and head, R4 invokes mx with fresh separate get payments. Invariant: b maximum of nonempty consumed prefix, xs remaining suffix, all naturals. R10 cons binds actual payload; R13 obtains h then tail via in-range gets, R3 fixes resolved binders. R9 compares h,b; R10 greater chooses h iff h>b, else b. R2 reads distinct two positions, R4 pays call and preserves invariant; measure length(xs) drops by one, R15 whole-result self call. Nil returns option.1(b) by R2/R6, hence postcondition. Origin injectivity from distinct actual get/local commitments per activation, not distinct contents. No structural result used as call argument, no unmatched under proper input. Induction R14/15 proves total return under A1–A6.

Exact pairs:
- Empty main (3,0): entry, subject read, pooled N read.
- Nonempty main before mx (13,0): entry1+subject1+two gets5 each (two child reads+row3)+call1.
- mx nil (β(b)+4,2): subject read, b read, case form (β(b)+2,2).
- mx cons(h,t): (16,0)+H(h,b)+mx(t,max(h,b)), counts subject1, gets10, compare reads2, next arg reads2, call1. H includes order formation.
- n≥1, b₀=x₀, b_i=max(x_i,b_{i−1}), q=(13,0)+Σ_{i=1}^{n−1}[(16,0)+H(x_i,b_{i−1})]+(β(b_{n−1})+4,2).
For B=max(1,max β(x_i)), U=5B+4β(4B+4)+4 bounds H.work since widths≤B and p≤β(4B+4). Sufficient pair (17+B+(n−1)(16+U),2n). Empty exact above. Bounds are mathematical, not hidden runtime steps.

## Reversal
    main(xs) = rev(xs,nil)
    rev(xs,acc) = case xs of list
      .0(z) => acc
      .1(p) =>
        let h=get(p,0);
        let t=get(p,1);
        rev(t,list.1(tuple(h,acc)))

Invariant original sequence X=P·xs, acc=reverse(P), both proper cons lists. Entry literal nil and xs read supply distinct prior payments to R4. For cons R2/R10 obtain actual payload; R13 gets h then t and R3 binds; R4 arguments t then constructor. R5 after two local reads privately stages tuple(h,acc), commits; R6 stages list tag and slot then Commit. Next acc=reverse(P·[h]), remaining suffix t, invariant. Actual t read and constructor commits supply distinct unused position producers; R4 pays call, R15 whole-result self jump only after complete args staged. M=length(xs) drops; nil R2 returns acc=reverse(X). No unmatched/wrong-kind/structural origin ambiguity. R14 proves conditional TC. 

Exact pair: wrapper (4,0) = entry, xs, literal nil, call; nil (2,0) = subject, acc read; each cons (22+β(h),5) = subject1+gets10+t read1+h read1+acc read1+tuple(β(h)+4,3)+tag(3,2)+call1. Sum (6+Σ(22+β(x_i)),5n), sufficient (6+n(22+B),5n), B as above, default1 empty. Immutable acc contribution one, no implied physical copying claim.

**INFERENCE checks.** PROGRAM-SAMPLES.json covers zero, empty, repeated max, wide naturals and reversal. check.py independently sums event tapes and closed/branch recurrence, built-in Python max and slicing check mathematical answers. Two alphabets, each 364 lists of lengths 0–5, 728 lists, 1,456 modeled runs. Conditional induction covers all finite proper inputs; physical and descriptor admission not proved. Exact minimal pair for each finite no-interruption logical trajectory follows from funding lemma; no actual evaluator or proof kernel run.
