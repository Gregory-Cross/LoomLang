# Program 24: sufficient logical allowance

**INFERENCE.** For the exact y-1/y-2 linear-inequalities graph, these allowances
suffice for the ordinary, no-cut evaluation of any admitted, typed tuple
described below. Positive or negative evidence can use the same bound.
This is a paper proof on the source control flow and the Edition 4 prices.
The companion Lean file checks arithmetic fragments, not the full E4
`Returns` theorem or the correctness of a native executable.

## Domain and widths

**SOURCE.** Use the graph in `examples/24-linear-inequalities/program.json`
added by `y-2-inequalities.patch`, matched by the `Program.lean` proof source
in `y-1-proof-24.patch`. The launcher normalizes rational inputs by positive
denominator clearing, turns ≥/> rows around, and adjusts signed evidence.
The graph then takes `(n,A,R,evidence)`: natural unknown count, tuple of
rows of signed naturals, tuple of relation tags, and one of:

- solution: a point numerator tuple and natural denominator;
- no solution: a signed multiplier tuple;
- optimum: signed objective coefficients and value, natural scale, signed
  multipliers, point numerators and a natural denominator.

The exact case ordinals and references are those of the graph. No source
adaptation, host admission work, output size, or physical execution time is
charged by the formula. The unknown and row counts are not inferred from
the value of a coefficient. The well-typed proof includes arity disagreements
in rows, directions, point, goal or multipliers that the source rejects
before use. It does not claim arbitrary malformed raw heap values or an
admission/wire error is an ordinary truthful result. Positive denominator
and correctly interpreted scale matter to the mathematical claim; a
typed zero denominator is safely rejected by `point`.

**INFERENCE.** Let (m=|A|). Write `bits(0)=1` and `bits(z)=1+floor(log2 z)`
otherwise. Let (bge1) bound the bit width of every *adapted* magnitude
in the rows, the point (including its denominator), the multipliers, the
objective including its target, and its scale. Let (a) be the largest
tuple arity actually offered, including wrong-shaped tuples, and

```text
J = max(m,n)+1
H = max(3,bits(a), 2*b+bits(J))
p = bits(4*H+4).
```

Counting pre-LCM fractions without charging their adapted widths is not
this bound. One row can contain many different denominators, and a single
numeric field of incorrect evidence may be very wide.

## Proof of control and width limits

The width pass `wide` compares each row length to (n+1), starting from
(m); it decrements once per accepted row. It and `holds` execute at most
(m+1) bodies each. `holds` starts at most (m) `row` calls, one per row
checked. The optimum arm additionally checks the offered goal as one row.
It verifies its coefficient width in positions (tuple arity (n+1)) first.
`point` first checks the point's arity (n), then its denominator
strictly positive. Its only helper is `holds`.

A `row` first calls `minus` to multiply the right-side magnitude by the
denominator. It then calls `along` to descend the (n) coefficients,
one product and one accumulation per step, and ends by invoking `fits`
once. There are at most (n+1) `along` bodies, with the stop body returning
a pair. The two accumulators separately tally nonnegative magnitudes;
signs decide which receives each product. Thus after (j) steps each
accumulator sums at most (j+1) terms, each strictly below (2^{2b}).
The same calculation holds for the optimum's objective equality check.

`refutes` calls `signs` once with (m), adding only qualifying strict
multipliers to an initial 1 or refusing a sign; there are at most (m+1)
bodies. On an eligible outcome, it computes the right-side column of
the row combination and dispatches to `cancel` only when the comparison
permits it. `cancel` visits at most (n) coefficient columns and one
terminal body. Each reached column (right side or coefficient) uses one
`start` and at most (m+1) `down` bodies. The initializer is either
the pair `(0,0)` or one product from `minus` on goal magnitude and
scale. Each nonterminal `down` body multiplies an original row magnitude
by its original multiplier and adds to one accumulator. The same
(j+1) term induction now holds with (jle m). No accumulator is a
multiplication operand. The strict-row count is at most
(1+m(2^b-1)<(m+1)2^{2b}).

The total in either accumulator is strictly below
(J 2^{2b}<2^{2b+\mathrm{bits}(J)}), so its width is at most (H).
Loop indices, row and goal arities, and all arithmetic results outside
accumulators are bounded by (H) too: index differences do not grow, the
only width-in-positions arithmetic is (n+1), the strict/vote flags are
small, and lengths are bounded by (a). Every reached multiplication
uses operands of width at most (b). Reversing a sign or invalidating
one of the checks cannot add a visit or increase these limits; the proof
does not require that the evidence is true.

## Formula and event table

Write (R_0=m,0,m+1) and (D=0,n+1,n+1) for the three modes solution,
no solution, optimum. In the table `I=1` for optimum and 0 otherwise.
`point` and `holds` are used in the first and third modes.
`refutes` and `signs` are used in the second and third.

| Body | Number at most |
|---|---:|
| main | 1 |
| wide | (m+1) |
| point | 1 if used, else 0 |
| holds | (m+1) if used, else 0 |
| row, fits | (R_0) each |
| minus | (R_0+ID) |
| along | (R_0(n+1)) |
| refutes | 1 if used, else 0 |
| signs | (m+1) if used, else 0 |
| cancel, start | (D) each |
| down | (D(m+1)) |

For one body, count reached paid sites, with a vector in the order
`read, call, get, len, tuple, case, add, sub, compare, mul`.
A local or literal is one read. A paid operation contributes its unit
vector and adds its reached operands in order. A call contributes one
call and all its argument sites, not the callee body. Let adds initializer
and continuation. Pattern analysis adds the subject and the coefficientwise
maximum of possible continuations (zero for structural none). Specialize
`main.s39` by evidence kind and `start.s0` by the goal option; the latter
is `some` only in optimum mode. No other specialization needed.
Wanting fewer visits cannot force a different or larger numeric quote
than what these maxima already permit.

| Body or mode | read | call | get | len | tuple | case | add | sub | compare | mul |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| main, solution | 29 | 2 | 6 | 4 | 0 | 0 | 1 | 0 | 3 | 0 |
| main, no solution | 28 | 2 | 4 | 4 | 0 | 0 | 1 | 0 | 3 | 0 |
| main, optimum | 56 | 4 | 10 | 6 | 1 | 1 | 3 | 0 | 5 | 0 |
| start, no goal | 3 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| start, goal | 6 | 1 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| wide | 10 | 1 | 1 | 1 | 0 | 0 | 0 | 1 | 2 | 0 |
| point | 10 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 2 | 0 |
| holds | 17 | 2 | 2 | 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| row | 15 | 3 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fits | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| minus | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| along | 15 | 1 | 2 | 0 | 1 | 0 | 1 | 1 | 1 | 1 |
| refutes | 27 | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| signs | 14 | 1 | 2 | 0 | 0 | 0 | 1 | 1 | 1 | 0 |
| cancel | 23 | 3 | 4 | 0 | 0 | 0 | 0 | 1 | 2 | 0 |
| down | 17 | 1 | 3 | 0 | 1 | 0 | 1 | 1 | 1 | 1 |

The script `measure24.py --vectors` extracts this table anew from
the graph; `refutes` shows why independent component maxima are
conservative (the biggest path count for a coordinate need not be on the
biggest path for another). Let (V) be the sum of these vectors times
the body caps, with one extra W-only read for top entry. Define one pair
(Q_j) per event class:

| Event | W cap | C cap |
|---|---:|---:|
| read, call, top entry | 1 | 0 |
| get | (H+2) | 0 |
| len | (H+1) | (H) |
| tuple | (2H+3) | 3 |
| case | 3 | 2 |
| add | (5H+4p+3) | (H) |
| sub | (5H+4p+2) | (H) |
| compare | (4H+4p+4) | 2 |
| mul | (b^2+10b+8\mathrm{bits}(4b+4)) | (2b) |

The sufficient pair is (sum_j V_j Q_j), componentwise, not a minimum.

**SOURCE / INFERENCE.** Edition 4 keeps the E3-b prices for all the
non-multiplication events. All source tuple formations have two positions,
so `tuple.form` is bounded by (2H+3)/3; the only written `case.form`
wraps such a tuple, whose (h) is 1. The comparison bound uses the
same-width row's extra (2\max). Length and get use the actual position
or the length width. For a natural product of operand widths (u,v),
E4-b has (R=u+v,T=R+8\,\mathrm{bits}(2(u+v+2))) and
(gamma=uv+2R). Adding (u+v+R+T+gamma) gives
(uv+5(u+v)+8\,\mathrm{bits}(2(u+v+2))), monotone in each operand width.
The size pass of add puts the actual formed digits, not its wider
workspace reserve, in construction; the induction already bounds these
digits by (H). The exact construction of sub is bounded by that of
its left operand. Cost proof: apply the per-event cap at every visited
site, sum using the body and event bounds, then grant this whole
pair. At each reached event the residual allowance covers that event
since earlier committed prices plus this price are bounded by the
whole sum, including the successful work and construction check for a
sized event. This argument assumes ordinary, no-external-interruption
semantics and does not rule out host capacity, export, or record failures.

## Calculation by hand: cheapest food

**SOURCE.** Bound y-2 input 1 has six rows and three unknowns. After the
adapter, the point is ([0,100,125]/21), the negated integers for
`smallest` are ([-630,-840,-231,-5375]) with goal scale (88), and
the transformed multipliers are ([207,0,59,2215,0,0]). The first,
third, and fourth normalized rows are
([-250,-340,-64,-2000]), ([-25,-60,-120,-1000]),
and ([-1,0,0,0]).

**INFERENCE.** The weighted sum is
([-55440,-73920,-20328,-473000]=88[-630,-840,-231,-5375]).
At the point the kcal and calcium left sides are exactly (2000)
and (1000); the protein inequality holds since after scaling its
positive left side is (29250/21 > 600). All point coordinates
are nonnegative. The negated objective numerator is
(-84000-28875=-112875=-5375·21). Hence the offered optimum is attained
and cannot improve, so `system.2`. The greatest magnitude is (5375);
(b=13,J=7,H=29,p=7). The mode-2 event vector is
((1570,130,252,14,68,1,66,81,109,67)) with top entry included.
Its exact dot product with the cap rows is **79,255 work and 6,835
construction**. This is a sufficient grant; 18,185 work and 1,412
construction is the source's reported paid pair, also matched by the
price model in this delivery.

## Page sentence

**PROPOSED.** “For the typed ordinary checker, a sufficient grant is the
sum of the Edition 4 prices bounded per operation, over at most the row
and column passes listed here; use the sizes *after* clearing denominators.
It is a guarantee for the logical meter, not a minimum or a machine time
limit.”
