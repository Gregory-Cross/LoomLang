# The theorems, for a mathematician who doesn't know Lean

Words. A *program* is a finite list of definitions, one of which is the entry. An *allowance* is a pair of naturals, (work, construction). A *run* starts from a program, an input value and an allowance and goes on in steps; a step is either free or an *event*, and an event has a *price*, again a pair. The *price of a run* is the sum of the prices of its events. A run is *finished* when it returned a value or failed at a call that no rule matches. It is *refused* when it reached an event that its allowance did not cover. A *schedule* may tell the host to interrupt one visit of one place; the four main theorems hold for every schedule. Pairs are compared componentwise.

Every statement below is proved for all programs of the definitions in `LoomE3`, admitted or not, unless it says otherwise. "Checked" means that Lean 4.33.0 accepted the proof, which rests on no more than Lean's own three axioms (equivalent statements are equal, quotients behave as they should, the axiom of choice).

## The four theorems

**1. A run has exactly one result** (`run_exactly_one`, `LoomE3/Total.lean`). For every program, schedule, input and allowance there is one and only one outcome in which the run ends. Uniqueness is clear, since each state determines the next. Existence says that no run goes on for ever: every event costs at least one unit of work, and between two events there are only finitely many free steps, because each of them makes a certain size smaller.

**2. The price does not depend on the allowance** (`price_independent`, `LoomE3/Allowance.lean`). If a program finishes on an input with one allowance and also with another, then both runs have the same result, the same events in the same order, and so the same price. This makes it possible to speak of *the* price of a program on an input.

**3. A larger allowance** (`larger_allowance`, `LoomE3/Allowance.lean`; `refused_agrees`, `LoomE3/Refused.lean`). If a run finished, then a run with an allowance at least as large in both kinds has the same result and the same events. If a run was refused, the larger run passes through the very state in which the refusal happened, with only the balances larger. There it comes to the same event at the same visit, and it pays it, or is refused at the same place too, or is interrupted there by the schedule. If it pays, the work is the one that the refusal had recorded, and the construction lies within the bounds that the refusal had recorded.

**4. When a run finishes** (`finishes_iff_covers`, `finishes_iff`, `LoomE3/Allowance.lean`). Let p be the price of a program on an input. Then the run with allowance k finishes if and only if k is at least p in work and at least p in construction. Neither kind can stand in for the other, and nothing beyond the price is needed on the way. If a program has no price on an input, no allowance lets it finish.

## Companions of these

**The account** (`account`). At the end of every run, allowance = sum of the prices paid + balance left, in each kind. A refused event is not among the paid ones.

**Records of two runs** (`events_grow`, `events_comparable`, `refused_below_price`). For any two allowances, comparable or not, the list of events of one run begins with the list of the other. A refused run has never paid more than the price, and its allowance is below the price in at least one kind.

**The bounds in a refusal are true and sharp** (`add_range`, `sub_range`, `addLo_attained`, `addHi_attained`, `subLo_attained`, `subHi_attained`, `LoomE3/Width.lean`). When an addition or a subtraction is refused for work, the edition reports an interval for the width of the result, read off the widths of the two operands. The true width always lies in this interval. For any two operand widths both ends of the interval occur, so no smaller interval would be right.

**An admitted program always has a next step** (`admitted_never_malformed`, `LoomE3/Admission.lean`). `admitted` is a finite check on the text of a program: binders in scope, calls with the right number of arguments, cases of declared choices, analyses that cover their choice. If a program passes it and the input is made of the program's choices, then its run returns, fails, is refused or is interrupted. It never comes to a state for which the pages have no rule.

## Rules for proving what a program computes

`LoomE3/Rules.lean` defines the statement "in environment η the expression e returns v at the exact price p". It is defined by runs: with p beside any balances, in any context and after any past, the run goes from e to v and uses up exactly p. Each rule is a theorem about this statement, so its proof is its soundness.

| Form | Rule | What it says |
|---|---|---|
| local, literal | `computes_loc`, `computes_lit` | A read returns the bound or written value at price (1,0). |
| let | `computes_let` | If a returns v at price p, and b returns w at price q with v bound, the let returns w at price p + q. |
| children | `obtains_nil`, `obtains_cons` | A list of children is obtained from left to right and the prices add. |
| tuple, case | `computes_tup`, `computes_cas` | The children's price and the price of the formation. |
| add, sub, compare | `computes_add`, `computes_sub`, `computes_compare`; `computes_prim` for operands of any kind | The two operands' prices and the row's price. On a wrong kind the value is none. |
| length, get | `computes_len`, `computes_get`, `computes_get_inside`, `computes_get_outside` | The same for the two operations on tuples. |
| case analysis | `computes_caseOf`, `computes_caseOf_outside` | The subject's price and that of the selected branch or else. Outside the choice: none, at the subject's price. |
| call | `computes_call`, `computes_call_ruled` | Arguments, one unit of work, then the body, or the body of the first rule that matches. |
| failure | `fails_call`, `fails_let_left`, `fails_let_right`, `fails_subject`, `fails_branch`, `fails_child`, `fails_body`, `fails_body_ruled` | A call that no rule matches fails after it is paid, and a failure passes outward unchanged and free of charge. |
| whole program | `program_returns`, `program_fails` | From the entry's body to the run: the price is the body's and (1,0) for the entry, and every allowance that covers it gives this result. |

## Three programs

**The sum** (`Sum.correct`, `LoomE3/Programs/Sum.lean`). On every natural n the recursive program returns 0 + 1 + … + n, which is n(n+1)/2 (`two_sumTo`). Its exact price is given by a recursive formula in n. Every allowance that covers this price gives the sum, and by theorem 4 no other lets the run finish.

**The greatest common divisor** (`Gcd.correct`, `LoomE3/Programs/Gcd.lean`). On every pair (a,b) of naturals, zero included, repeated subtraction of the smaller from the larger returns gcd(a,b), at an exact price again given by a recursive formula. The proof is by induction on a + b and uses gcd(a, b − a) = gcd(a,b).

**Search** (`Search.correct`, `Search.fails_on_a_number`, `LoomE3/Programs/Search.lean`). The program is written with rules, one for the empty list and one for the others. On ⟨x, l⟩ it returns the first position of x in the list l of naturals, counted from zero, or none if x does not occur, at an exact price. If the second field is a number instead of a list, no rule matches, and the run fails with the three arguments of the call as its report.

## What the theorems do not say

They speak of the model in `LoomE3`. That the model says what the pages say is not a theorem: it rests on the quotations beside the definitions, on CHOICES.md, and on the comparison with the reference evaluator. The rules are proved sound; that they suffice for every finished run is not proved.
