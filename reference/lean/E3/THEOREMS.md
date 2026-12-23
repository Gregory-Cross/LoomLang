# The theorems in words

Words. A *program* is a finite list of definitions, one of which is the entry. An *allowance* is a pair of naturals, (work, construction). A *run* starts from a program, an input value and an allowance and goes on in steps; a step is either free or an *event*, and an event has a *price*, again a pair. The *price of a run* is the sum of the prices of its events. A run is *finished* when it returned a value or failed at a call that no rule matches. It is *refused* when it reached an event that its allowance did not cover. A *schedule* may tell the host to interrupt one visit of one place; every theorem below holds for every schedule unless it says otherwise. Pairs are compared componentwise.

Every statement below is proved for all programs of the definitions in `LoomE3`, admitted or not, unless it says otherwise. Each proof rests on no more than Lean's own three axioms (equivalent statements are equal, quotients behave as they should, the axiom of choice); `checks/build.py` looks at every theorem.

## The four theorems

**1. A run has exactly one result** (`run_exactly_one`, `LoomE3/Total.lean`). For every program, schedule, input and allowance there is one and only one outcome in which the run ends. Uniqueness is clear, since each state determines the next. Existence says that no run goes on for ever: every event costs at least one unit of work, and between two events there are only finitely many free steps, because each of them makes a certain size smaller. This is no promise about the program: its allowance is finite, and a program that calls itself for ever is refused with every allowance, unless the host interrupts it before.

**2. The price does not depend on the allowance** (`price_independent`, `LoomE3/Allowance.lean`). If a program finishes on an input with one allowance and also with another, then both runs have the same result, the same events in the same order, and so the same price. This makes it possible to speak of *the* price of a program on an input.

**3. A larger allowance** (`larger_allowance`, `LoomE3/Allowance.lean`; `refused_agrees`, `LoomE3/Refused.lean`). If a run finished, then a run with an allowance at least as large in both kinds has the same result and the same events. If a run was refused, the larger run passes through the very state in which the refusal happened, with only the balances larger. There it comes to the same event at the same visit, and it pays it, with one of the rows that the refusal left possible, or is refused at the same place too, or is interrupted there by the schedule. If it pays, the work is the one that the refusal had recorded, and the construction lies within the bounds that the refusal had recorded.

**4. When a run finishes** (`finishes_iff_covers`, `finishes_iff`, `LoomE3/Allowance.lean`). Let p be the price of a program on an input. Then the run with allowance k finishes if and only if k is at least p in work and at least p in construction. Neither kind can stand in for the other, and nothing beyond the price is needed on the way. If a program has no price on an input, no allowance lets it finish.

## Companions of these

**The account** (`account`). At the end of every run, allowance = sum of the prices paid + balance left, in each kind. A refused event is not among the paid ones.

**Records of two runs** (`events_grow`, `events_comparable`, `refused_below_price`). For any two allowances, comparable or not, the list of events of one run begins with the list of the other. A refused run has never paid more than the price, and its allowance is below the price in at least one kind.

**The whole behaviour in one statement** (`Behaves`, `behaves_of_price`, `behaves_of_finished`, `LoomE3/Refused.lean`). Say that a program *behaves* on an input with the end e and the price p if for every allowance k there is exactly one outcome, namely: if k covers p, the end is e, p was paid and k − p is left; if not, the run is refused and names a kind in which k lies below p. One finished run, with whatever allowance, shows that the program behaves so, with the end and the price of that run. The parts: with a price at hand a run is refused exactly if its allowance doesn't cover it (`cut_iff_short`), and the kind named is one that is short (`cut_axis`); which one if both are short isn't said. With one unit of work less than the price a run is refused for work (`Behaves.one_work_less`; every price has a unit of work, `price_work_pos`), and with one unit of construction less, if the price has one, for construction (`Behaves.one_construction_less`). Where there is a price, the schedule stops no run. `behaves_iff` says the same of the computed outcome.
Not every run can be described so. The definition also allows ends that are neither a return nor a failure: a program that isn't admitted can behave with the end `malformed`, and one that is interrupted before a quote with that interruption; such an end has no price. With an interruption under the hold no end and no p fit, since the hold needs more than the run pays (`Checks.lean` has an example of each of the three). And `Behaves` doesn't say that the edition lets the program and the input in; `Solves` below does.

**The bounds in a refusal are true and sharp** (`add_range`, `sub_range`, `addLo_attained`, `addHi_attained`, `subLo_attained`, `subHi_attained`, `LoomE3/Width.lean`). When an addition or a subtraction is refused for work, the edition reports an interval for the width of the result, read off the widths of the two operands. The true width always lies in this interval. For any two operand widths both ends of the interval occur, so no smaller interval would be right.

**The request of a refused `get` doesn't tell its route** (`get_route_hidden`, `LoomE3/Refused.lean`). On a tuple and a natural the request, its bounds and the rows left possible are the same for tuples of any length, so whether the position is inside or not. A refusal here also records the operands themselves, and from their contents one can of course work the route out.

**An admitted program never gets stuck** (`admitted_never_malformed`, `LoomE3/Admission.lean`). `admitted` is a finite check on the text of a program: binders in scope, calls with the right number of arguments, cases of declared choices, analyses that cover their choice. If a program passes it and the input is made of the program's choices, then its run returns, fails, is refused or is interrupted. It never comes to a state for which the pages have no rule. The check assumes that sites are distinct and doesn't look; the theorem holds without that. `admitted` is less than what the edition asks before entry: `Program.enters` adds the input, the screen of the operands and the schedule.

## Names, and what a value costs

Words. A *node* is a natural, a tuple or a case. A *name* is what a record writes for a node: a name of the document, or `["formed",k]`. A *formation* is a committed event of one of the seven rows that make a node: `add.natural`, `sub.natural`, the two `compare` rows on naturals, `length.tuple`, `tuple.form`, `case.form`. The *rule for names* keeps a counter, first 1; a formation gives its value the counter as number and moves it by one. A value is *held* if a binding, an obtained operand, an argument on its way into a body, or the value being handed on reaches it. A *moment* of a run is the state after some number of steps, or the end, where the returned value or the arguments of a failure are held. At an end by refusal or interruption nothing counts as held; so a value formed by the very event after whose commit the run is stopped is in the record, but the theorems on held values don't speak of it.

**Names don't steer a run** (`run_erase`, `Names/Run.lean`; `any_two_rules`, `Names/Compare.lean`). Take any rule for giving names. Drop all names from its run, and the run without names remains, step for step. So everything above holds for the run with names.

**The k-th value formed is value k** (`kth_forming_event`, `Names/Paid.lean`; `counter_counts`, `Names/Count.lean`). List the committed events of the seven forming rows in order. The k-th one makes the value `["formed",k]`, and pays exactly the cost of its node. At the end the counter is 1 plus their number.

**One name, one value** (`one_name_one_value`, `Names/Faithful.lean`). Take two moments of one run, and two places at any depth inside the values held then. If the same name stands at both, the same value stands at both. Hypothesis: the document's own names are in order (`Good`), that is, one name for one content, and everything that the program writes is installed. The page demands this of a document, `Catalogue.good` checks it, and `good_sound` proves the check right.

**Numbers are paid for** (`made_number_paid`, `Names/Paid.lean`). At every moment: a natural that the run made, at whatever depth it stands in a held value, has at most as many binary digits as construction was paid so far, so at most as many as the allowance. One event paid exactly its digits. No hypothesis on the document.

**What is held was paid for** (`held_cost_paid`, `Names/Paid.lean`). The *cost* of a node is the construction that the table asks for it: its digits for a natural, 1 plus the number of fields for a tuple, 2 for a case. At every moment: take formed values from anywhere inside the held ones, each name at most once. Their costs together are at most the construction paid so far. Values of the document are not counted, and nothing is said about bytes. The proof: different names were given by different events, and each event paid the cost of its node.

**What a run must remember** (`core_decides`, `dead_stays_dead`, `dead_at_end`, `Names/Memory.lean`). The rest of a run depends only on the control, the waiting frames, the balances, the counter, and for each site its number of visits. Two states that agree in these go on alike, with the same names, however different their pasts were. Once a formed value isn't held, no later state holds it, no later event names it, and the end doesn't either. So the rest of the run doesn't need it. What was written or sampled before is another matter: the sample of linked-exact may belong to an event of the past, and the core doesn't have it. The whole record can also still show the number of such a value (CHOICES.md, 16). The model has no store and no act of release; the theorem says that a value may be given back then, not that a compiled run does so.

**The earlier rule for names** (`two_ways_one_run`, `translation_gives_old_record`, `Names/Compare.lean`). It kept a table of all contents ever named and gave an equal content its old name again. For every document and allowance its run has the same events, prices, balances after each event, and end; one map of names, which leaves the document's names alone, takes one end to the other. The map can be computed from the record alone, and the whole earlier record with it. The earlier rule needed the dead: `Example.old_name_returns` and `Example.old_needs_the_dead` in `Names/Old.lean` show it on a program of three lines.

## Rules for proving what a program computes

`LoomE3/Rules.lean` defines the statement "in environment η the expression e returns v at the exact price p". It is defined by runs: with p beside any balances, in any context and after any past, the run goes from e to v and uses up exactly p. These rules, and the theorems on the five programs below, are for runs without a scheduled interruption; what a schedule changes is said at `Solves`. Each rule is a theorem about this statement, so its proof is its soundness.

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
| whole program, every allowance | `program_returns_whole`, `program_fails_whole` | The same with what happens below the price. `Returns P x v p` is `Behaves` with the value v as end and no interruption. |

**From the run back to the body** (`runs_iff_body`, `finished_enters_body`, `LoomE3/Rules.lean`). Here too no interruption is scheduled. Let the entry have a body without rules, as every admitted entry does. With at least one unit of work the run of the program is the run of that body, with the input bound, nothing waiting, one unit of work paid and the entry's event written; and a run that finished has had this unit. This is the converse of the last step of `program_returns` and no more: that each finished run of a body can be put together from the rules isn't proved.

**Single runs** (`returns_of_computed`, `not_returns_of_cut`, `LoomE3/Rules.lean`; `runFor`, `LoomE3/Total.lean`). One run that Lean computes shows the value and the price on that input, so it refutes a statement that claims others (`Returns.unique`). One computed run that is refused with an allowance of p or more shows that p is not the price.

**All inputs at once** (`Solves`, `LoomE3/Rules.lean`). `Solves P enc f p` says: there is an input, and for each member a of a given set the edition lets P in with the input `enc a` (`Program.enters`, all checks before entry of `Admission.lean`), and P returns `f a` at the price `p a` in the sense of `Returns`. It says nothing about inputs that are not of the form `enc a`. The definition can't see whether f and p are described independently of the program, nor whether `enc` already carries the answer; that is to be looked at in each use.
Two theorems say it in other words. With any allowance and under any schedule the run on `enc a` returns `f a` at the price `p a`, or is refused since the allowance doesn't cover `p a`, or is interrupted by the host; so no other value ever comes out (`Solves.any_run`). And a price p with `Solves P enc f p` exists if and only if there is an input, each is let in, and on each some allowance makes P return `f a` (`exists_solves_iff`); so "solves" by itself says nothing about how dear the program is.

## Five programs

Each has a theorem `solves` of the form above.

**The remainder by two** (`Parity.solves`, `LoomE3/Programs/Parity.lean`). On every natural n the program that takes away 2 until less than 2 is left returns n mod 2. With m = ⌊n/2⌋ its work is 28 plus the sum over j = 1, …, m of 5a + 14 + 4(bits(2a+6) + bits(2a+8)), where a = bits(j) + 1 (`fullPrice_sum`), and its construction is m·bits(m) + 3m + 3 − 2^bits(m) for n ≥ 2 and 2 for n < 2 (`construction_closed`). On any other value the run returns none at the price (6,0) (`not_a_number`).

**The sum of a tuple** (`TupleSum.solves`, `LoomE3/Programs/TupleSum.lean`). On every tuple of naturals, of any length, the program returns the sum of the fields, at an exact price given by a recursion along the tuple; `price_bound` bounds it by a formula in the length and the digits of the sum. If a field is no natural the run returns none (`not_all_numbers`), and also if the input is no tuple (`not_a_tuple`).

`not_a_number`, `not_all_numbers` and `not_a_tuple` speak of the runs defined here for every value. The edition refuses some of these inputs before entry, those with a case that the program doesn't declare, and then there is no such run.

**Wrong versions** (`LoomE3/Programs/ParityWrong.lean`, `TupleSumWrong.lean`). Four of the first program and three of the second, all admitted, are proved not to satisfy the statement: wrong values, a right value at a wrong price, and one that on ⟨7⟩ is still running when the claimed price, and more, is spent. That this one never comes to an end isn't proved.

**The sum** (`Sum.correct`, `LoomE3/Programs/Sum.lean`). On every natural n the recursive program returns 0 + 1 + … + n, which is n(n+1)/2 (`two_sumTo`). Its exact price is given by a recursive formula in n that follows the calls; no closed form and no bound is proved. Every allowance that covers this price gives the sum, and every other is refused (`Sum.solves`).

**The greatest common divisor** (`Gcd.correct`, `LoomE3/Programs/Gcd.lean`). On every pair (a,b) of naturals, zero included, repeated subtraction of the smaller from the larger returns gcd(a,b), at an exact price again given by a recursive formula that follows the subtractions, without a bound. The proof is by induction on a + b and uses gcd(a, b − a) = gcd(a,b).

**Search** (`Search.correct`, `Search.fails_on_a_number`, `LoomE3/Programs/Search.lean`). The program is written with rules, one for the empty list and one for the others. The list is not a tuple but a value of a choice `list` that the program declares: `list.0(⟨⟩)` is empty, `list.1(⟨n,l⟩)` puts n before l. On ⟨x, l⟩ it returns `option.1(i)`, with i the first position of x in the list l of naturals, counted from zero, or none if x does not occur, at an exact price, given by a recursive formula. If the second field is a number instead of a list, no rule matches, and the entry's body fails with the three arguments of the call as its report, at an exact price; `Search.fails_whole` says so of the run, with the entry's (1,0) and for every allowance.

## What the theorems do not say

They speak of the definitions in `LoomE3`. That these say what the pages say is not a theorem: it rests on the quotations beside the definitions, on CHOICES.md, and on the comparison with the reference evaluator. The rules are proved sound; that they suffice for every finished run is not proved.
