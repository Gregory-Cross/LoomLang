# Six open decisions, competing answers and minimal witnesses
SOURCE: peer REPORT §5 and extra/NOTES §0412(4), extra/0412.diff (proposal only). 0412 DEFINITION proposed I and U, selected row header Commit name, wrong-kind structural none, carry follows body; exact sites/producer/marker/syntax remained ambiguous. Bound E3-b,c,d,e,h governs inherited paid read, names and refusals; DESIGN §16.6 proposes wrong-kind for-none and §15.13 live limits later. None of peer choices is owner adoption. All examples below include unary entry and literal/local read 1/0 unless explicitly loop-only. Costs W/C are total *successful* debit unless stated; refusal/stop retains earlier paid prefix. Normalized trace names omit d/activation abbreviation; production representation still requires schema qualification.

## Q1 — which site did I reach? (OWNER 3)
Smallest natural I row with a turn: entry x=1; for i<x do i yield row. Event sequence and requests: entry1/0, x local1/0, header1/1, turn(0)2/1, i local1/0, append2/1; return [0], total8/3. At grant8/3 with a commit marker on append, it consumes all and returns host-stop, not a row. For zero row I has one synthetic event, U has two (count.read and reserve).

| Answer | Exact observable distinction | Cost/price and future |
|---|---|---|
| A LEAN separate synthetic role per written occurrence | header visit1, turn1, append1; selecting loop#turn, visit1 sees request2/1 and balance3/1 after prior 3/1 + paid turn; loop#append visit1 sees2/1 and final0/0 | same 8/3, one counter per priced role, bounded evidence, optimizer must preserve roles and visits |
| B shared visit on written loop site | header visit1, turn2, append3; marker(loop,2) sees turn | same 8/3 but U inserts count.read/reserve and shifts numbering, exact records differ |
| C alternative role key with (activation,iteration,parent-instance) | header key (a,loop-instance,header); turn/append key (a,instance,0,role); repeated loop across activations can repeat iteration0 but distinguish instance; no visit ordinal | same debit, richer structured identities, requires new marker grammar/composition; aligns transformation by iteration role, but changes existing E3 visit abstraction |
| D refuse synthetic selection | location of marker at loop forbidden before entry (exit2); otherwise same 8/3 and prior ordinary markers | simplest bound until schema qualified; cannot inspect paid loop events via linked-exact, inadequate as permanent contract |

Best objection to A: three counter streams plus structural visit mean more private state and hidden counters, special scope for synthetic roles. B's one ordinal is cheaper; C's richer event locators may be better for optimization correspondence. Why lean A: no mixed ordinal for fundamentally different paid rows, can re-use E3 per-site visit rule, no accidental dependence on U vs I insertion. Do not claim compatible record transformation if old contract observes visit.

## Q2 — which earlier payment obtained a forwarded answer? (OWNER 4)
Smallest wrong-kind case with seed: entry offered empty tuple x, count local x, seed literal7, row body i. Paid entry1, count local2, seed read3, returns bare none at 3/0. Count producer2 and seed producer3 differ. In a caller f(loop), this choice determines which paid event stands behind argument 1 (call quote1/0 if reached; total4/0 before f body).
Second controls: last with count0 seed7 returns seed producer3 at 3/0. Empty unseeded row has header producer3 and total3/1. Positive singleton row as Q1 forwards append producer6 at 8/3. A child structural none retains the origin chain.

| Answer | Write and cost |
|---|---|
| A LEAN retain causal witness | wrong-kind Q-ForNone origin count producer2, last0 producer3, row0 producer3, row1 producer6. No new paid event; costs above. |
| B last paid event in the expression prefix | wrong count producer3 (seed not related to none's cause); other three examples same. Costs unchanged but misleading source of result, and optimizer may change a noncausal relation by moving seed work. |
| C paid forwarding event with new role | after operands/loop final, extra forward row (1,0) proposal, fresh *event* but same value identity; wrong count4/0, last0 4/0, empty row4/1, row1 9/3. All point to new event and explicitly include underlying source chain. This gives a uniform origin with bounded charged bookkeeping and clean composition but introduces paid work and refuses when grant only covers old total. |
| D refuse unsupported provenance | if shape cannot establish E3 distinct paid producers, refuse the enclosing call admission (no paid lines for pre-entry rejection). If wrong-kind dynamic counts categorically excluded, use explicit paid-prefix terminal refusal after obtaining both operands, 3/0, no returned none; not a pre-entry judgement based on runtime value. Rejecting all loops as call arguments avoids an invented origin but loses composition. |

Best objection A: builder must retain provenance of count/seed/body through continuation and cleanup; a row header provides incomplete row but final append causally publishes only complete row at structural end. Paid forwarding C isolates these distinctions and potentially makes composition/control proof simpler. A best preserves no extra fee and actual causal witness. Names of value and producers must not be conflated, e.g. a local read of a formed value gets new producer but old ref.

## Q3 — which schedule is language semantics? (OWNER 1)
Smallest empty row with x=0 as count: entry and count local 2/0. I header1/1 then final, total3/1; U count.read2/0 (bits0=1), reserve1/1, total5/1. Grant(3,1) under I returns empty row, under U refuses count.read at 2/0 with request2/0 and work deficit1. At n2, I13/5 U16/5; both under grant8/4 debit8/3 but I filled slot1 next turn i1 while U no slot, next turn i0 (0412 STOPS).
| Answer | Write and cost |
|---|---|
| A LEAN I only | row.header (1,1), turn (1+b(i),b(i)), append (1+h(v),1), no reserve. Empty/full costs3/1 and13/5. |
| B U only | count.read (bits(n)+1,0), row.reserve(n+1,n+1), turn as I, fill(h(v),0); empty5/1, n2 16/5. Refuse insufficient full row storage earlier, but exact paid record differs; public prefix bookkeeping more costly. |
| C delayed/chunk header, different legal profile | first returned body pays combined header+first append (2+h(v),2); zero row still pays1/1 at final; later append standard. Singleton total8/3 but first turn can pay before header, at grant4/1 turn in delayed already paid yet I header paid and refuses turn. New first-append row, body can fail before any row debit. This opens a builder strategy for unknown length, not price-equivalent licence. |
| D refuse row now | last-only permitted, row syntax rejected pre-entry and zero debit, even n0, postpone proof/storage. |

Best objection A: may waste body work before finding total construction unaffordable; U can give predictable early capacity refusal and backing. I does not know future C but avoids paid whole-count scan for a dependent quote and matches natural streaming construction. I is the single schedule, not a per-run optimizer choice. C rejected as new boundary semantics, not because total cost differs.

## Q4 — last without seed? (OWNER 5)
Smallest x=0: for i<x do i yield last (seed absent). This is syntax difference even if never reaches body. Next case x=1, returns 0 if unseeded nonempty permitted, no carry binder.
| Answer | Write and cost |
|---|---|
| A LEAN document error | invalid mode/seed shape exit2/no lines, no grants or debits. location resolved loop node. Same on x1 and dead definition if shape invalid. |
| B semantic pre-entry refusal | exactly one pre-entry record identifying invalid loop l, no paid result/event, 0/0. Needs new reason/locus and comparator; would treat syntax issue as admitted semantic screen. |
| C allow unseeded last | no carry binder; x0 returns bare none with count producer2 at2/0; x1 returns index i after turn2/1 and local1/0 at5/1. Distinguish empty no-result from returned seed; can allow optional result instead of overloaded none (then explicit case formation charged). |
| D refuse all last | any last, seeded or not, rejected before entry, 0/0; closes a design problem by removing the useful fold. |

Best objection A: valid nonempty loop whose body needs no seed is expressible but arbitrarily rejected; C useful for last index or scan. A matches one body/carry semantics and totality without implicit value, supports row for unseeded case. B would need new table of semantic grounds; don't reuse a made-up E3 code.

## Q5 — when does row acquire its number? (OWNER 2)
Singleton row Q1: I header paid before first index; header F1, turn index F2, append references F2 into F1; final F1 with [0], debit8/3. Marker header/commit retains F1 and debit3/1 total; no tuple returned. Alternative delayed numbering changes names even when all mathematical contents match.
| Answer | Write and cost |
|---|---|
| A LEAN fresh at header Commit | F1 private row, F2 index, no final number. Paid stop retains consumed F1 and no publication.8/3. |
| B at final publication | header retains unnamed private object; index F1; final row F2, no charged final event. At header commit-stop next formation still1.8/3 funded but extra structural naming exception to k-th paid formation; evidence of abandoned constructed header needs separate ticket. |
| C reserve role block name distinct from formation names | header commits private ticket row:l@visit, final publishes semantic fresh F2 or fixed alias of ticket as role identity; index F1, row role name need not consume k until final. Cost8/3 if logical ticket bookkeeping uncharged; must change identity schema, references and proof of no false alias. Attractive for optimized backing, but names now two classes. |
| D refuse row feature | no private row to name, exit2/no debit for row; last ordinary naming unchanged, loses row program. |

Best objection A: names used for private partial construction, so the visible ordinal sequence can have names never returned; prevents an optimizer freely delaying allocation, though abstract names can be materialized without physical backing transition if refinement proves it. A honors fresh paid logical formation and avoids a non-paying publication formation. Can still optimize physical representation under a proved map. B/C are not free optimizations under exact observable names.

## Q6 — what syntax and scopes? (OWNER 6)
Smallest nested distinguishing identity: outer row x=1, inner row count literal1, body reads outer index rather than inner. Both values happen to be 0, but index refs distinct; if outer count2 then result [[0],[1]] vs [[0],[0]] even though each inner iteration index0. Exact model confirms named source, price, and marker across nested loops (CONTROLS uses outer count2 and inner count equal to outer index, outer read gives [[],[1]] at20/9; inner read instead gives [[],[0]], same width-one inner read and append tariffs). Bound E3 resolves local binder identity, not display text.

| Answer | Write and cost |
|---|---|
| A LEAN compact resolved node with generated binders d.l.x/d.l.y | explicit references distinguish both index identities without extra paid events. If unseeded, .y not declared. Alpha-renaming surface alias same resolved program; admission verifies scope. |
| B general binder vector (for,[index,carry?],count,seed,body,mode) | explicit unique binder identities, same run when resolved; extra syntax/admission evidence, aliases can be meaningful front-end choice. Good for destructuring later. |
| C lexical-depth/address representation | bind index slot0 and carry slot1 if present, references by lexical depth and slot, inner read [1,0] vs [0,0]; no new payment. Must preserve correspondence to resolved E3 names in records, otherwise output membership and scope changes. Useful for structural equality/reader simplification but exact names become another adaptation theorem. |
| D refuse nested or seeded cases | reject loops whose body contains another for or whose mode needs carry, 0/0 for whole malformed document; simple scope check but loses composing loop programs. |

Best objection A: artificial field-derived names may complicate reader, collide with user IDs unless structured role names distinctly resolved (definition does so). B better general surface syntax and future pattern binders. Lean compact A for resolved edition, surface translation may later support B without modifying paid semantics if exact reference mapping checked. A is not a promise that old fixed "i" model could resolve outer references.

## Compatibility and common principle
Proposed law: each visibly paid transition has one resolved role and actual predecessor witness; logical name allocation/document admission precedes any representation shortcut; zero-cost structure forwards an already obtained value without fabricating an event or formation. This favors I, causal producer, header fresh name, explicit role visits/scope, malformed last/no seed.
- Q3 B U requires Q1 synthetic roles count.read/reserve/fill instead of header/append, and Q5 allocation at reserve Commit; Q2 row-zero producer reserve, positive fill. A choices cannot simply be reused unchanged; must name distinct profile.
- Q3 C delayed first append conflicts with Q5 A header-at-start (header joint first append or zero-final); Q1 site list changes (new combined role) and Q2 empty row producer still actual header.
- Q2 B can coexist syntactically but conflicts with intended causal witness/argument origin. Q2 C adds a role and tariff; Q1 must include forward marker location; Q3 total price comparison changes.
- Q4 C unseeded last implies Q6 explicit absent carry and new zero case result; Q2 zero witness no seed, so count branch selected instead. Q4 A and C mutually exclusive admission.
- Q5 B and C conflict with fresh name at each committed formation unless header redefined as nonformation or role ticket is scoped exception. C requires reference-to-record bridge; cannot assert exact old record equivalence.
- Q6 B or C can be equivalent to A on source expressions only if resolver proves same identity and lexical occurrence mapping before executing. A last mode absent seed remains malformed irrespective of surface.
- Refusal alternatives are safe narrower scopes but must be recorded as exclusions, not proof that other semantics are wrong.
- Q1 A, Q2 A, Q3 A, Q4 A, Q5 A, Q6 A coherent. Host timing, real C1 and live bound, full wire members and qualified compilation remain separate. OWNER.md orders these by significance, not table number.
