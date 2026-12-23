# Loom 0419 — independent hand reader

Status: manual bounded check; **no code executed**. Sources inspected: frozen `q0419/delivery/e3.py` (pattern generation and lower_graph, including only supporting definitions needed to read the emitted graph) and `q0419/delivery/model.py`. No author report or test output consulted.

## Schur witness, 2 colours on 1..4

Use lower_graph('schur',4,2,3) with no representative map (rep=None). Input is a tuple of four admitted natural values in index order, (0,1,1,0), and grant covers the modelled charges. Source positions are 1-based; get uses a 0-based index. The entry checks length equal to 4, then each value strictly less than 2, then each generated pattern. Naturals 0 and 1 satisfy the colour domain, so the range and length checks pass.

The generator's b starts at a and ends at n-a inclusive, so it includes a=b. Commutativity of addition covers the reverse ordered pairs, with no omitted unordered pairs. Exhaustive rows:

| a,b,c | colours | comparisons reached in notmono | answer |
|---|---|---|---|
| 1,1,2 | 0,0,1 | 0=0, 0<1 | yes |
| 1,2,3 | 0,1,1 | 0<1, short-circuit | yes |
| 1,3,4 | 0,1,0 | 0<1, short-circuit | yes |
| 2,2,4 | 1,1,0 | 1=1, 1>0 | yes |

For a=3 or 4 the inner interval is empty. The emitted cmp totalizes the valid natural compare result to ord4; unequal branches return yes, while equal continues to the next position or returns no. Balanced all_of preserves order and only proceeds through a right branch after truth=yes. All rows return yes; model output should therefore be ('case','color_result',0,()) (res0).

## Model price, hand calculation

This describes only model.py, not any independent validation of the compiler's tariff. For naturals, width(0)=width(1)=1; width(2)=width(3)=2; width(4)=3. For get, work is 2+width(index), C=0, besides its operand evaluations. The compare formula in model.py gives:

- compare(4,4): W=3+3+3+4*5+1+2*3=36; C=2.
- compare(colour,2): W=1+2+3+4*4+1=23; C=2.
- compare(colour,colour): W=1+1+3+4*4+1+2=24; C=2.

Local, literal and call each add one work, no construction. A valid length value 4 charges (4,3). case_of chooses its branch without a separate charged row in this model; totalizer's selected result is one literal charge after its call.

The length gate (including entry, length operand, length, length target literal, compare, totalizer call and ord literal) costs (W,C,E)=(45,5,7).
Ranges' outer local/call costs (2,0,2). Each range check visits get tuple/index, get, bound literal, compare, totalizer call, ord literal and truth literal: 32 work for indices 0,1 and 33 work for indices 2,3. Thus ranges totals (132,8,34) including its outer call.
Patterns outer local/call costs (2,0,2). Each row has five events for its call (one local, three index literals, and call charge). One notmono compare path costs 30 plus the two get charges; equal skips its own terminal truth literal if another comparison remains. The four rows respectively require:
- (1,1,2): 5+36+36+1=78 work, 4 construction, 24 events;
- (1,2,3): 5+36+1=42 work, 2 construction, 15 events;
- (1,3,4): 5+37+1=43 work, 2 construction, 15 events;
- (2,2,4): 5+36+37+1=79 work, 4 construction, 24 events.
The final result is one literal. Therefore the expected model sum is W=45+132+2+78+42+43+79+1=422, C=5+8+12=25, E=7+34+2+24+15+15+24+1=122.

Equivalent hand row tally: entry 1; literal 41; local 35; length 1; get.in 16; compare 11; call 17. The total 122 events has work respectively 1+41+35+4+52+272+17=422. Three cells for length and eleven comparisons each costing two cells yield C=25. These charges assume no earlier grant failure.

## Independent near miss

Input (0,0,1,0) has the correct length and range, but pattern 1,1,2 is monochrome (0,0,0). It compares 0=0 twice, then returns no. Short-circuit rejects without later pattern calls; check yields ('case','color_result',3,()). Same length and range path costs (177,13,41). Pattern outer call plus its first row cost 2+78, and the final res3 literal costs 1: expected (W,C,E)=(258,17,68). Same exact compare price follows from equal natural widths even when values change.

## Additional van der Waerden hand witness

For lower_graph('vdw',8,2,3) without rep, tuple (0,0,1,1,0,0,1,1) has length 8 and all entries less than 2. All nonconstant length-three arithmetic progressions are enumerated by positive differences d=1,2,3, a=1..8-2d. Colour strings:

- d=1: 001,011,110,100,001,011.
- d=2: 010,010,101,101.
- d=3: 011,001.

All 12 generated strings have both colours, so res0 is expected. Reverse progressions add no new monochromatic condition. No price calculated for this additional witness.

## Scope and caveats

The check establishes that these particular finite input tuples meet their respective combinatorial conditions, and derives the graph/model outcomes and Schur model charge by inspection. The model's width definitions, compare formula, charged-event rules, case and ordinary-call semantics are assumptions here, not an independently checked normative tariff or actual compiler evidence. No execution, admission verification, canonical wire or native result comparison, implementation review beyond these paths, historical replay, upper bound, minimum/maximum, universality, or novelty follows. In particular, existence of these witnesses implies only the corresponding lower bounds on lengths admitting such colourings, not maximality. Representative reductions, malformed-value cases, insufficient grants and any general family of starts are outside this check.
