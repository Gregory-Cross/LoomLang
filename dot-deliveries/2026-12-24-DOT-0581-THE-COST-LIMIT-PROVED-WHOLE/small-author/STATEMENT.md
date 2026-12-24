# Frozen small-program E4 price targets

SOURCE: 0577 bound EXACT-06-07.md; exact resolved 06 program in bound prime-proof package/02-double.patch (all occurrence names and expression structure, no historical raw JSON identity claimed); 07 reconstructed resolved JSON in 0577 measurement/P07-reconstructed.json (constructor semantics, not historical raw document identity). E4 model source in exact 0572 stage and bound patch series. Logic Runs does not itself assert text admission or physical host resource availability.

PROPOSED: for every LoomE4.Value x, define a=(getEvent x (.nat 0)).2, b=(getEvent x (.nat 1)).2, G_i = quote price of get x i, and Cmp/A/S as precise primitive-event quote prices. 06 answer and price:
- y=(primEvent .add b b).2, z=(primEvent .compare y a).2.
- For a,b both naturals, returned truth.1 if a=b+b, truth.0 otherwise. In all other cases return Value.none (structural outside-choice).
- cost P06 = (8,0)+G_0+G_1+A(b,b)+Cmp(y,a) + (1,0) iff a,b both natural.
- Returns exact constructor program x answer P06. This is an all-grants no-interruption theorem: sufficient grants both axes give ordinary result and exact paid pair; insufficient gives actual cut on a deficient axis. No input shape premise. For first two natural fields n,q (arbitrary tail), P06.W=15+A_W(q,q)+Cmp_W(2q,n); P06.C=bits(2q)+2. Nonvacuity examples [6,3] and [6,2], both paid80/5.

07 price P07=(10,0)+G_0+G_1+Cmp(a,b)+Tail(a,b). Tail=(1,0) if both naturals equal, (2,0)+S(a,b) if both naturals a>b; else zero. Both naturals and a≥b give returned .nat(a-b). All others, including malformed, end .failed actual minus definition index with exact ordered arguments [z,a,b], z compare result. Behaves under schedule none for every Value x, exact price P07. No hidden adequate-grant premise in Behaves; below price actual cut. Natural fields m,n (arbitrary tail) base W=16+Cmp_W(m,n), C=2 before tail. Source graph argument and failure match exact reconstructed JSON; no historical raw-byte claim.

Price functions give precise coordinates by existing E4 old operation quotes and fixed finite control-path costs. Prove equivalences to published arithmetic formulas, not a price upper bound. Any inability to close malformed cases or failure composition must be named. Three controls 06 [6,3], [6,2], malformed nat input; 07 equal, greater, less and malformed; sufficient exact grant/one-unit-short logical Behaves relation separate from actual model execution. No native/physical/record qualification.
