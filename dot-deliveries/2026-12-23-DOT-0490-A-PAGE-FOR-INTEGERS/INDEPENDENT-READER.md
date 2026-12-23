# Independent page-only reader — 0490

SOURCE: `delivery/PAGE.md` only. I computed the rows by hand from its proposed future descriptor; no example implementation, output or result file was read. These are conditional predictions, not evidence of E4 execution or an accepted tariff.

Notation: input `P(a)` and `N(a)` use canonical payload bit width `max(1,bitlength(a))`; each integer source read adds one row-marker cell. `I` counts those source cells, `L` is the row's slot bound, `A` the algorithm charge, and `E` emission reservation. `W=1+I+A+E`. Each result construction is fresh. The names column gives the ordered formation roles (the page supplies roles/order but no actual name-allocation identifier function).

| Row | Canonical inputs (payload widths) | I | L | A | E | W | Result | C | Ordered fresh names / values |
|---|---|---:|---:|---:|---:|---:|---|---:|---|
| A | Natural 0 (1) | 1 | 3 | 6 | 7 | 15 | P(0)=0 | 2 | integer P(0) |
| B | N(0) (1) | 2 | 3 | 6 | 7 | 16 | Undefined | 1 | case Undefined |
| C | N(0) (1) | 2 | 3 | 6 | 7 | 16 | P(1)=1 | 2 | integer P(1) |
| D | N(7), P(7) (3,3) | 8 | 5 | 10 | 9 | 28 | N(0)=-1 | 2 | integer N(0) |
| E | N(1), N(2) (1,2) | 5 | 4 | 8 | 8 | 22 | P(1)=1 | 2 | integer P(1) |
| F | N(2), N(4) (2,3) | 7 | 9 | 117 | 13 | 138 | P(15)=15 | 5 | integer P(15) |
| G | N(6), P(3) (3,2) | 7 | 9 | 315 | 26 | 349 | Defined(-3,2) | 10 | q=N(2); r=Natural 2; pair(q,r); case Defined(pair) |
| H | P(7), N(2) (3,2) | 7 | 9 | 315 | 26 | 349 | Defined(-2,1) | 8 | q=N(1); r=Natural 1; pair(q,r); case Defined(pair) |
| I | N(6), N(2) (3,2) | 7 | 9 | 315 | 26 | 349 | Defined(3,2) | 10 | q=P(3); r=Natural 2; pair(q,r); case Defined(pair) |
| J | N(1), P(0) (1,1) | 4 | 6 | 156 | 20 | 181 | Undefined | 1 | case Undefined |

Checks: G: -7=3*(-3)+2, H: 7=(-3)*(-2)+1, I: -7=(-3)*3+2. All nonzero divisors give remainder less than 3. Division construction for G/I is 3+2+3+2=10; H is 2+1+3+2=8. J's zero divisor does not waive the fixed work charge. B does not construct a Natural. F's multiply pass charge is 9*9+4*9=117; each G–I division algorithm charge is 3*9*9+8*9=315; J is 3*6*6+8*6=156. A assumes the page's unary L=payload width+2 applies to Natural inbound, following the conversion pricing paragraph; its first wording refers to an operand without explicitly carving out Natural.

## What a page-only reader cannot determine

- Concrete fresh structural name identities (occurrence/visit and activation coordinates, initial name supply, name derivation) are not defined. The table predicts ordered *roles and associated constructed values*, not exact wire identity.
- The page's definition of `S` is the width of an integer. Its symbolic C-deficit example calls `S(result)`, including rows returning cases/pairs; it needs an explicit definition of total construction size for compound results if it is meant to govern those rows before the size pass. No affected arithmetic prediction here, because all grants are ample.
- A work reservation occurs before a size pass; the page calls the total pair exact after the size pass but not a complete event-level debit/hold trace. The field inventory is explicitly not a canonical wire or E4 record.
- The tariffs count abstract slots with bounded state updates. The page does not independently establish that an actual algorithm meets those counts or memory bounds, and the examples alone do not prove it.
