# INFERENCE — correspondence between the readable program and frozen tree

The exact generator's definitions are main, degrees, validate_rows, validate_row, adjoin, clique, equal, less, is_equal and is_less. The independent desk audit counted 378 uniquely connected sites. E3 admission, positive arity, scope and the B14 screen are separate from ordinary result semantics.

## Total natural tests within admitted inputs

The rule definitions is_equal and is_less each have one constructor head on a resolved order tag with an empty payload, followed by a variable head that returns zero. Thus Compare on naturals yields the correct Boolean; a wrong-kind Compare yielding option.0(empty) matches only the fallback. The program's if expression analyses Compare of this Boolean against 1. The condition is a natural 0 or 1, so the outside-choice route never supplies an ambiguous result here.

Length of a non-tuple yields none, and its equality test is zero. The top check requires length 17. Each degrees call checks its current row's length 17 before evaluating the unrolled Add tree on all 17 Gets. A nonnatural operand in that sum produces none, and subsequent Adds retain the wrong-kind result until equality to 8 gives zero. The degrees recurrence starts i=0 and increments to 17 only after each row passes. If all pass, the table has correct shape and every row sum is the natural 8.

validate_rows starts i=0, increments once per fully validated row, and stops only after all 17. validate_row starts j=0. Each Get accesses a valid position; it must compare less than 2, and for naturals this is exactly membership in {0,1}. If i=j it checks equality to 0. Otherwise it requires equality to the transposed position, including its type. It increments j only after all tests succeed. Thus normal success of this recurrence proves the table's full representation predicate. The explicit checks remain even when the degree screen makes some bad inputs fail earlier.

On an admitted value, an ordinary 0 therefore means the table fails a necessary witness condition or contains a monochromatic four. Malformed document bytes and admission failures are a different pre-entry or tool outcome, not 0.

The degree condition is necessary by the independent upper-bound lemma R(3,4)≤9 proved in TEXT.md. At any vertex of a 17-point graph without a monochromatic four, neither colour may have nine neighbours. The two nonnegative counts sum to 16, so both equal eight. This proof does not assume the very lower bound being checked.

## Search invariant

clique(g,c,k,u,v,w,t) has selected an increasing prefix of length k (0≤k≤3). Its represented vertices are the first k of u,v,w. The others are not semantically relevant and are never examined by adjoin before their positions become relevant. Every selected pair has colour c; t exceeds the selected vertices and is the next candidate. For k=0 the prefix is empty.

- At t=17 there is no eligible candidate left; return 0.
- adjoin at k=0 accepts without any edge check. At k≥1 it requires colour c from u to t; at k≥2 it additionally requires v to t; at k=3 it also requires w to t. Thus it is true exactly when all necessary new edges have colour c.
- If eligible at k=3, four vertices have been found, return 1.
- Otherwise an eligible candidate starts a recursive child with k+1 and t+1, preserving old prefix and appending t in the right position. If this child returns 1 the search returns 1.
- If ineligible or child's return is 0, recur on the same prefix and candidate t+1.

Each recursive call strictly advances t. Hence the finite tree terminates. Induction backwards on 17−t proves it returns 1 exactly when some increasing four-vertex extension of the fixed prefix exists. This establishes both coverage and absence of false leaf acceptance. The program has separate searches for c=0 and c=1; it returns 1 only when both return 0 after table validation. It may return 0 earlier on a validly detected failure; an allowance or physical stop is not a Boolean.

## Why controls are meaningful and what they do not test

Changing any one natural bit to a different natural changes exactly one row sum by a nonzero amount (unbounded exact arithmetic). Replacing it by a nonnatural makes the Add tree wrong-kind. Thus the degree test rejects all single-cell differences in a good baseline whenever the altered value is admitted. We sampled both the opposite bit and the natural 2 at each position; this is not an enumeration of all natural values.

A symmetric recolouring of one pair changes each of its endpoints' row sums by ±1. A planted monochromatic four-set differs from the mixed Paley quartet on at least one edge, and all changes for a fixed colour have the same direction. Thus the degree screen necessarily rejects every such plant. These control families test table/input handling and the necessary screen, not independent execution of all clique leaves.

The three degree-preserving two-switch examples have every degree still eight yet contain at least one monochromatic four. One example has only a blue, one only a red, and one has both colours of monochromatic fours. They all pass the early screen and execute the search. The positive relabelling also passes despite not equal to the supplied original matrix. These distinguish the intended checker from a screen-only checker or a literal pattern comparison. The direct combinatorial oracle independently enumerates every four-set of each well-formed table, without the degree shortcut. The paper model interprets the exact tree, not a separate mathematical checker substituted for the program.
