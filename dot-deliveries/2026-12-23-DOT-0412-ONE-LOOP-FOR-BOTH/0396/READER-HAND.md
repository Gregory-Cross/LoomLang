# Independent paper reader: Euclid under three loop designs

SOURCE: card and exact bound E3 EDITION.md (SHA
877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564)
and DESIGN.md (464b38713e8134cc74c1c2bd33a35a5aaafee798a9c3d58dd2e95e394026e072)
read after checking manifest hashes. No author implementation, policies or
predictions consulted; this is an independent paper exercise, not a human
review. No execution or comparative measurements (NOT RUN).

SOURCE DESIGN §15.4: "e_1, then e_2, run once before the loop" (notation
rendered as plain text); its bound is a natural n, each turn pays
c_turn(i) before its body, returns the final accumulator. The paired fee
has positive work (schedule open) and includes logical digits of index i
born for the body. A zero bound has no turns or index formation.
§15.5 gives the syntactic certificate: at most one for in a definition;
calls only earlier total definitions; self-calls may finish on a particular
input but are not syntactically total. §15.6 says the turn's fee is left
to evaluator specification. Its suggested scalar 1 is not a current
paired E3 numerical row. §10.5 self-tail call stack promise is for
qualifying calls and is not a heap or termination bound. E3-a excludes
loop and divmod. Its prices for sub, compare, ordinary call, local/literal,
get and tuple formation apply; not a built-in gcd, division or modulo.

## Common program and proof

Use the subtractive form of Euclid, equivalent in gcd but potentially
exponentially more turns in input bit width than the remainder form.
An input is an obtained pair (a,b) of natural values; define gcd(0,0)=0
for this demo (explicit convention, not a claim about every mathematical
definition). Test compare(x,y) first; on equal return x. For x>y test
compare(y,0); if equal return x, else subtract y from x. For x<y symmetrically
test x against 0, return y if zero, else subtract x from y. Inspect one
selected case branch only. No number is divided or reduced by a host gcd.

The set of common positive divisors is unchanged by (x,y)→(x−y,y)
when x>y>0, since d|x,y iff d|x−y,y; similarly for swapped order.
At equality or one zero, the returned max is the gcd. The active-step
measure x+y strictly decreases by at least one; never grows, remains
natural. Put N=a+b, K=#active substitutions ≤N (actually ≤N−1 if N>0),
maximum natural operand width B=max(bits(a),bits(b)) ≥1. Terminal test
adds one final observation. For a=6,b=4 the active states are (6,4)→(2,4)
→(2,2); answer 2. For a=b=0, answer 0 without an active step; a=0,b=9,
answer 9 with no active step. The remainder algorithm could be expressed
by a nested subtractive remainder routine with a checked positive
divisor; not a one-step E3 primitive, so none of my prices pretend that
x mod y has a built-in tariff.

## A · self tail call (existing E3 form, pseudocode uses compare cases)
```text
g(x,y) = case compare(x,y):
  equal: x
  greater: case compare(y,0): equal→x | greater→g(sub(x,y),y)
  less: case compare(x,0): equal→y | greater→g(x,sub(y,x))
main(p) = let x=get(p,0); let y=get(p,1); g(x,y)
```
Impossible negative branches can be covered by returning an explicitly
designated error for an ill-sorted input, never reached for the admitted
natural domain; no special equality or subtraction operator tariff.
A new paid call after obtaining ordered distinct supplying argument
commits starts the next activation. Live old pair of arguments and all
new arguments until transfer; qualifying tail call can replace activation
without growing stack. Logical identity of call, activations and visits
retained; no tuple formation for the two arguments. Any unpaid read,
compare, sub or call can stop; propagate actual prefix unchanged, and
do not charge another call on return. Commit can be interrupted
under E3's stated marker rules. No result until terminal.

Define P=bits(4B+4), M=4B+4+4P and S=5B+2+4P. E3 compare
≤M work/2 construction, subtract ≤S work/B construction. Exact
variable/literal reads cost (1,0), get at 0 or 1 costs (3,0).
main entry+2 gets (2 read operations each)+2 local arguments+call=14
work/0 construction and 10 committed events. Each active body has
two comparisons with two reads each, a subtract with two reads, one
other local read and one ordinary call:
`W_step≤2M+S+8; C_step≤B+4; E_step=11`.
Terminal body ≤ two comparisons, four reads and one return-local:
`W_final≤2M+5; C_final≤4; E_final≤7`.
Total sufficient pair `(14+K*(2M+S+8)+2M+5, K*(B+4)+4)`, or
replace K by N for a prior bound. These prices refer to this precise
expansion, not any compiler or expression sugar that pays different rows.

Manual exact trace for (6,4): first comparison 36/2, min vs0 24/2,
sub 37/2; active W=36+24+37+8=105. Second comparison 25/2, min vs0
23/2, sub 32/2; active W=88. Equal terminal compare 28/2 plus three
reads: W=31. Entry/argument staging 14; predicted total 238W,14C,
36 events. Generous bound with K=2 gives 325W,18C. This is frozen hand
prediction, no actual graph or executable comparison. With e.g. grant
W=14,C sufficient, entry and call can commit but first comparison's
very first read lacks work; no terminal gcd is returned. Positive work
bounds committed events, not successful completion.

## B · finite counted fold (PROPOSED paired fee, not available in E3)
```text
let x=get(p,0); let y=get(p,1)
let n=add(x,y)
let state=for i<n from s=p do
   let x=get(s,0); let y=get(s,1); if terminal then s else (new_x,new_y)
return max(get(state,0),get(state,1))
```
Uses the same comparison tree and subtraction as A. "terminal" selects
same pair unchanged; no early break in strict DESIGN P-For. Both sides
preserved after terminal. The last expression has its own explicit
let-bound gets and compare (not duplicate gets). N counts *all* turns,
including terminal stutters after gcd reached. If N=0, return max of
initial pair; no turns executed. For (6,4), N=10; exactly two changes,
eight unchanged terminal turns. For (0,9), nine terminal turns, not
zero, unlike A. Each step's accumulator is an actual existing or
newly formed 2-tuple; active form pays `sum(h)+3,3` even intern-hit;
terminal body just reads old state. Index logical natural must be
constructed and paid each turn; state old pair live until successful
replacement, get slots/operands retained as necessary. Record index,
prior and next accumulator (or origin), turn Commit, and normal body
events; preserve paid index and already charged body prefix if cut.
No partial accumulator publication on failed body, no refund for lost
new allocations. Loop header binds body index/accumulator, but no
call stack activation growth or new procedure call per turn.

Illustrative tariff (PROPOSED, not DESIGN decision): c_turn(i)=
(1+bits(i),bits(i)) with correct pre-body accounting. Let T=max(1,bits(N))
≤B+1; U=5B+3+4P bounds add(x,y). Setup entry, gets, add operands and
seed read costs ≤U+14 work, B+1 construction. Each active turn after
turn charge: 2 gets (10W); up to 2 comparisons with 4 reads; sub with
2 reads; 1 other local read; tuple form ≤2B+3 W,3 C.
Upper `2M+S+2B+20+1+T` W per turn, `B+7+T` C.
Terminal stutter is cheaper but bounded by same pair. Final 2 gets,
compare with two reads, return-local costs ≤M+13 W,2 C.
Total sufficient pair:
`W≤U+14 + N*(2M+S+2B+21+T) + M+13`
`C≤B+3 + N*(B+7+T)`.
Each active/stutter turn may cut before Quote/Commit or anywhere body
charges insufficient; n is finite but total completion additionally needs
bodies terminate and sufficient grant/physical resources. For this exact
program arithmetic body is total on the given domain. P-For only shows
termination from finite n and proven terminating body; not physical
guarantee. General known-count fold cannot express unbounded search
without a proved sufficient finite n or returned no-result-at-cap;
cannot silently return partial gcd merely because cap exhausted.

## C · rank-decreasing loop with early done (PROPOSED)
```text
repeat rank(x,y)=add(x,y) with (x,y) from input:
  if terminal: done(max(x,y))
  else: next(new_x,new_y) only if new_rank < prior_rank
on nondecrease: reject rank; on insufficient grant: original cut
on done: return completion value
```
This is a design alternative, not hidden recursion or ordinary
counted for. Multiple carry slots transfer references atomically without
constructing a public tuple or case; these internal next/done markers
are control states. If exposed as Loom values, normal formation prices
would have to be added. State initialized by two gets. Rank is an
obtained natural with requested add tariff; compute next rank using
the obtained prospective arguments, compare rank strict less before
transfer. Retain old and new bindings until check completes; unsafe
rank refusal has its own explicitly proposed classification (not a
semantic gcd, not a construction refusal), exact old rank, attempted
new rank, and prior paid prefix. Event records turn identity, quote
and Commit, eventual next/done/rank-refused; a paid turn can be followed
by unpaid body stop, never claim a new state unless published. Choose
an opt-in positive work turn charge (1,0) before every body, including
terminal test; no supplied index, no index construction. Do not charge
a second call at transfer. If user requests index, separate rule owed.
Old state not dead until next state committed. Equality or zero allows
done immediately, unlike B. K successful next transitions ≤N by
rank proof, one terminal turn, no infinite free-control cycle.

Let B'=B+1, P'=bits(4B'+4), M'=4B'+4+4P' for rank comparison.
Initial rank with add and two reads: ≤U+13 W (entry1+10 gets+2 reads),
B+1 C. Each active body test ≤2M+4 W,4 C; subtract 2 reads+S/B,
other carry local 1. New rank add from two retained next-value reads
cost U+2 W,B+1 C; compare new/old ranks M'+2 W,2 C; turn fee 1 W.
Hence `W_step≤2M+S+U+M'+12`, `C_step≤2B+7`.
Terminal after test and return local plus turn is ≤2M+6 W,4 C.
Total sufficient:
`W≤U+13+K*(2M+S+U+M'+12)+2M+6`,
`C≤B+5+K*(2B+7)`.
Bound assumes direct administrative next slots with no physical Loom
constructor, no extra event fee beyond turn/charged checks; any future
rule pricing those differently changes the proof. If rank certificate
is static and trusted by checker, the runtime checks may be removable
only under a checked license and with exact record equivalence
specified; cannot silently omit paid comparison events.

The rank discipline can express termination using a data measure that
decreases despite not knowing its eventual number of steps. A checked
rank for each continued state is sufficient mathematical evidence of
termination (assuming each body and rank validator terminate). Broader
self calls have neither syntactic finiteness nor this validity check.
Unrestricted recurrence still expresses computations where no chosen
rank is available or long-lived interactions; C intentionally refuses
or cannot certify them. For a body with effects or unknown subcalls,
the rank alone cannot prove that each reached body completes.

## Recommendation for comparison

A is fully described by existing E3 charges and has no loop-specific
record overhead. B adds a transparent induction over a fixed count but
costs stutter, index and explicit tuple formation in this example.
C captures input-dependent termination and early done at the expense
of a new rank contract, extra paid rank arithmetic and observable
refusal/transition rules. It does not inherit E3 exact agreement by
analogy. Distinct control constructs need not imply a physical stack
difference; the decisive question is which reference records and
checkable bounds are desired, not making an already stack-bounded
self call look faster on unstated prices. All paper bounds are
conditional and no host-resource claim. Early termination vs bound
exhaustion must remain distinguishable.

## Supplement after author policy freeze (no author programs or predictions read)

I read ONLY the frozen CANDIDATES.md, PRICE-CRIB.md and READER.md from
delivery after freezing the independent design above. Exact B tariff
coincides with mine. The author's C is a conditional carry with **no rank
check**, so the earlier alternative C is NOT its price. READER requests
ordinary Euclid's remainder using explicit subtraction; the following
uses the exact A/B/C policy and is a distinct hand derivation. No result
file consulted. Policy assumes conditional tests use explicit state,
helper calls charged normally, and B's no-op after done stays paid.

Give the helper (admitted positive divisor) as actual reference skeleton:
```text
rem(u,v) = case compare(u,v):
  less: u
  equal: rem(sub(u,v),v)
  greater: rem(sub(u,v),v)
```
No built-in divide. The guard v>0 belongs at the outer algorithm before
any helper call, so no division-by-zero loop. All repeated local reads
are separate priced nodes. Because u drops by positive v each time,
remainder equals original u minus a nonnegative integer multiple of v
and is in [0,v). The usual identity gcd(x,y)=gcd(y,rem(x,y)) follows by
common-divisors equivalence. Let X=max(a,b), B=max(bits(a),bits(b)),
P=bits(4B+4), M=4B+4+4P, S=5B+2+4P. Each inner continuation costs
≤M+S+6 W and ≤B+2 C (one compare with its reads, one sub with its reads,
one other retained operand read, one self call). Final compare plus
return-local ≤M+3 W,2 C. Any invocation subtracts t≤X times.
Outer b decreases strictly on each actual change; at most b
changes. If b initially zero, gcd=a and no rem call. Set L=M+S+6.

A (current self call):
```text
g(u,v)=case compare(v,0): equal→u; greater→g(v,rem(u,v))
main(p)=let u=get(p,0); let v=get(p,1); g(u,v)
```
For naturals the less case is impossible, and may hold a stopped error
instead of a valid gcd. Each active outer body: positive test M+2,
first argument local1, rem argument reads and entry call3, inner
tL, final M+3, outer self call1. Active upper W=2M+10+tL; C=4+t(B+2).
Terminal upper W=M+3,C=2. Setup as above 14 work, zero construction.
Sufficient grant
  W≤14+b*(2M+10+X*L)+M+3
  C≤2+b*(4+X*(B+2)).
For (6,4): g(6,4)→g(4,2)→g(2,0) gives 2; inner t=1 then 2.
Exact hand prediction for this expansion:
- first outer positive compare(4,0)=24 W then its 2 reads; rem one
  active inner (compare 36 + sub 37 + 6) and final compare(2,4)=25
  plus 3; rem entry3, first outer arg read1 and selfcall1.
  Outer work 138, construction 8.
- second outer positive compare(2,0)=23 plus 2 reads; rem active
  (compare25 + sub32 +6) then (compare28 + sub28 +6),
  final compare(0,2)=23 plus3; rem entry3, first outer arg read1,
  selfcall1. Outer work 181, construction 11.
- terminal compare(0,0)=24 plus3 reads, construction2.
- with entry/arg setup14, exact W=360, C=21, E=62 under this exact
  skeleton. These are hand predictions, not measurements and not a
  claim that the author's expression expansion is identical.

B (strict counted fold):
```text
let state=for i<get(p,1) from s=p do
 let u=get(s,0); let v=get(s,1)
 case compare(v,0): equal→s; greater→(v,rem(u,v))
return get(state,0)
```
Fixed n=b, known before turns. For (6,4) exactly four turns: two actual
changes (v=4→2→0), two paid stutters. For b=0 no turn (initial pair
forwarded, final get still charged). Let T=max(1,bits(b)) ≤B. Initial
entry1 + bound get5 + seed local1 =7 W. Every turn first pays
(1+bits(i),bits(i)), then two gets10, comparison ≤M+2, positive path
local v1, rem initial3, inner tL, final M+3, tuple ≤2B+3 W,3 C.
Terminal path simply local s; it is no more expensive than that bound.
Final get costs5. Sufficient:
  W≤12+b*(2M+2B+23+T+X*L)
  C≤b*(7+T+X*(B+2)).
These include explicit carry tuple formation only on actual changes,
not stutters, and explicit index construction every turn. A body
stop after paid index is not completion even if an earlier state
already represents gcd; a late stutter can run out of fuel.

C (author conditional carry, no exposed index):
```text
let state=while s=p test compare(get(s,1),0) matches order.2 do
 let u=get(s,0); let v=get(s,1)
 (v,rem(u,v))
return get(state,0)
```
order.2 = greater (E3). No rank price, because no rank contract in this
candidate. Predicate sees current state, get5+literal1+compare≤M:
test work≤M+6,C2. True consumes an additional (1,0) then body gets
10, local v1, rem call3, inner tL, final M+3, tuple≤2B+3.
Active bound W≤2M+2B+27+tL, C≤7+t(B+2). False predicate still
pays; no turn on false, state returned structurally. Seed entry
and local seed read2, terminal test M+6, output get5:
  W≤13+M+b*(2M+2B+27+X*L)
  C≤2+b*(7+X*(B+2)).
For (6,4) two committed turns, three predicate evaluations.
For b=0 a paid false predicate, zero turns, then final get;
a=b=0 returns 0 by the chosen convention. A finite initial work
grant bounds committed true turns because each is positive, but
only the algorithm-specific decreasing second argument proves
unfuelled termination of this C body; general conditional loop
may run indefinitely on unchanged state. If the predicate or body
is stopped, paid prefix retained and no proposed state publication
on failed body. The actual author policy cannot claim rank-checked
termination; the independent C alternative above would be a
different, stronger language choice.

Every bound is a sufficient grant in the stated paper price model, not
timing, memory, licensing or an executed agreement result. Upper
bounds use b and X, thus not bit-polynomial complexity guarantees.
