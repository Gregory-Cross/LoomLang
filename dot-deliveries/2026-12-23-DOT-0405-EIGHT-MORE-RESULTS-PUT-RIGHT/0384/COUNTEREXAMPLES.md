# Ten tempting but invalid changes (INFERENCE, minimal separating expressions, not proved global syntactic minimum)
 
Each example is a body of unary main with extra fixed literals pooled where required; all values natural unless named otherwise. The left and right are complete expressions or explicitly state refusal/grant. SOURCE tariff/choice/admission rules E3-b/c/d. These are paper cases, not claimed native tests.
 
1. Erase unused initializer without totality: let x=loop(p) in 0, loop(z)=loop(z). With finite W, loop eventually refuses work; changed literal0 returns at W2,C0 (entry/read). Never silently conclude divergence gives irrelevant value. This removes a paid positive-work prefix. 
2. add(x,0)→x without natural condition: x=empty tuple. add returns admitted none (wrong-kind), changed returns empty tuple; both finite, distinct result. x read1, literal0 read1, wrong-kind quote3, entry1 =>W6,C0 vs W2,C0.
3. sub(x,x)→0 without natural: same empty tuple input, wrong-kind none vs natural0, value distinction.
4. add(sub(x,y),y)→x without inequality: x=0,y=1 yields1 vs0. Truncated subtraction lost information. 
5. compare(x,x)→equal order for compound: x=empty tuple, wrong-kind none not order.1. 
6. get(tuple(a,b),1)→a from one-based indexing: a=0,b=1 returns1 vs0; minimal two distinct fields to expose index convention. If index0 removed from get, selecting first is correct only when in range. 
7. Lift compare out of conditional to save twice: branch body only one compare reached; e.g. choose C.tag(empty) branches both compare(0,0). Hoisting produces identical tag, adds a paid read1; computation isn't duplicated dynamically. If original grant exactly old W, new refuses (case/choice structural details don't erase extra read).
8. Replace a tuple with a single selected argument without totality: get(tuple(loop(p),1),1)→1. Same finite-fuel failure distinction as1; field zero is evaluated first, cannot discard before checking totality.
9. Inline an analysis into add operand: plain helper choose input C.0(payload)→0, C.1(payload)→1, called in add(helper(p),0). Inlining helper's case_of directly as add operand produces B14 pre-entry refusal, not equivalent answer. Even when p known tag, need separate valid written body or proved literal replacement.
10. Carry a loop invariant that isn't invariant: countdown loop(n) with value e=n+1 computed each iteration; at n=2, then n=1, then n=0; final e changes 3→2→1. Carry initial3 without recompute returns3 vs1. If removing read from branch that controls termination, even iteration count may differ. 
