# Edition 3, a reader's text

**SOURCE** · This is a reading of the proposed E3 edition, not adoption of it.
The edition page and its exact companion rule data take precedence over older trial pages within this edition.
Source locators refer to EDITION.md lines unless a different permitted file is named.
The edition says S3 R3 A01–05, B01–04 and B14 govern.
The descriptor contract keys identify SPEC-A3-R3.md line numbers, including its corresponding tables.
The supplied descriptor transcribes those governing clauses.
The edition names D695 PRICE.md and row-audit.json for the eighteen priced pairs, and S3 A09–12 for timing.
Those external source files are not separately supplied; the edition and descriptor supply the prices used here.
Every rule below describes the trial, not all of Loom.
Where a needed source function is absent, the text names it rather than inventing it.

## V. Values

**SOURCE** · A natural is a nonnegative integer.
Its width, written bits(n), is its number of binary digits, with bits(0)=1.
A tuple is a finite ordered list of values, including the empty tuple ⟨⟩.
A choice has a name and a nonnegative count of alternatives.
The alternatives are numbered from zero, strictly below that count.
A case consists of a resolved choice, an alternative and one payload value.
The payload can be ⟨⟩, even when the case has no further content.
Thus a case is written name.j(payload).
The built-in choices are option with count 2, order with count 3, and truth with count 2.
The value none means option.0(⟨⟩).
Values do not change.
These three kinds are disjoint.
A reference is a logical name of a value; identical content has a single logical identity.
A slot is one reference position in a value.
Different slots may refer to one value.
The header is size and kind information, including the tag for a case.
A tag names the resolved choice and alternative.
The contribution h(v) is bits(v) for a natural and 1 for every tuple or case.
This includes none and all other cases, regardless of their payloads.
This definition does not require examining digits, slots or tag identity.
Source: 13,19,27,44–49,59; descriptor contract A03,A06–10; CASE 75–88.

**INFERENCE · Example.** The contribution of 8 is 4.
The contribution of ⟨8,8⟩ or of truth.1(8) is 1.
The tuple has two slots, even though both refer to 8.

## P. Programs

**SOURCE** · A program is a finite collection of named definitions and a designated entry definition.
Every definition names an ordered list of parameters and a finite collection of written expressions.
A site identifies one written expression by a pair of names: definition and occurrence.
A definition has either one root expression or an ordered list of rules with body roots.
A parameter is a place for an input reference.
A binder is a place for a reference made available by a parameter, a let, an analysis arm or a rule variable.
Scope is the set of binders available at an expression.
A local refers to one binder in scope.
A literal refers to one stored value.
A call names a definition and the ordered expressions supplying its parameters.
A let has an initializer and a body.
The body's scope adds the binder named by that let.
A tuple expression supplies ordered field expressions; a case expression supplies a tag and one payload expression.
An analysis supplies a subject, choice, ordered numbered arms and an optional else.
A mapped arm introduces a binder for the held payload; the subject and else do not see it.
A primitive is a named basic operation, here addition, truncated subtraction, comparison, length or Get.
A rule has a head and a body.
Its head is a vector of patterns, one for each parameter.
A variable pattern accepts any value; a constructor pattern tests a case and optionally one pattern on its payload.
A ruled body sees its head's variables, not the parameters.
The entry is plain, with one parameter.
Calls have at least one argument and match the declared arity.
Source: 15; PROGRAM-INPUT.md 15–53; descriptor A01,A02,B01,B03.

A resolution identifies a referenced object uniquely, not merely by its display name.
For a parameter p of d the displayed binder is d.p.
For a let at occurrence l it is d.l.
At site d.s the first written arm binder is d.s.b0.
Variable x of rule zero of f is f.r0.x.
These display names do not uniquely identify binders in every context.
Resolution uses kind and parts, and a written ambiguous local is an error.
Sites form a tree or disjoint trees for rule bodies.
Only the two positions of one binary primitive may name the same child.
Each such position evaluates separately.
Disconnected sites and arbitrary sharing are forbidden.
Source: 15; PROGRAM-INPUT.md 15,53.

## S. A run and its state

**SOURCE** · A start specifies a program, stored values, input, balances and the conditions for observing or interrupting execution.
A run is an ordered sequence of states obtained from one start.
A record is a finite map of named evidence fields.
An operand is a value obtained from a child expression for use by its parent.
The reference is the mathematical execution rule, and the image is the executable that claims to implement it.
A host is the physical machine on which an image runs.
A probe is a diagnostic observation of its internal accesses.
A receipt binds exact source, start and observed bytes.
A phase is a named boundary in the operation of an event.
A returned value is forwarded to its continuation.
A cut ends the execution because an allowance is insufficient; a failure is a semantic non-return specified by the rules.
An interruption is an externally scheduled stop, distinct from either.
To propagate an ending is to forward that same ending to the enclosing operation.
A preflight checks all required permissions and resources before effect.
A generation distinguishes one current holder installation from a stale one.
An access reads a specified stored field.
A backing is the physical storage that implements a logical value.
The catalogue is the finite map of stored value labels to values.
An offered handle is the caller's name of its offered input.
The admission map connects the handle to a catalogue label.
A catalogue root is an input, any written literal, or a designated reserved starting label.
A grant supplies two nonnegative balances: work W and construction C.
Work charges logical execution; construction charges logical cells, not host allocation.
The balances belong to the one serial-root account.
A descriptor is the exact finite data of execution, admission and observation rules.
An edition is a set of starts equipped with those rules.
A purchase fixes a start and one observer, which is a rule for choosing visible fields.
The terminal observation is called a projection.
The state includes remaining balances, identities, live reference holders, activation frames and the ordered records so far.
An activation is one invocation, including replacement at a jump.
A frame holds an activation's references and continuation, the place to resume on return.
A visit counts reaches of a site across the run, beginning with one.
An owner or holder is a live use of a value.
A ticket distinguishes one live owner.
An event is a reached priced step at a given definition, occurrence, visit and activation.
Its Quote specifies the price.
A hold reserves credit privately.
It may reduce temporary availability but does not debit the committed account.
Stage prepares the proposed successor, still private.
Commit publishes payment, effect and mandatory record together.
The committed prefix is the ordered list of paid events; its pair sums their debits.
A structural step changes control or reference ownership without a separate priced event.
An origin describes how a reference was obtained.
A paid witness names a preceding Commit supporting that reference's use.
An interrupted or refused event need not have a Commit.
Source: 3,7,11,19,25,49,51,55,59,65,67–71,117; descriptor A08,B04,A12.

### S1. Stored identities and ownership

**SOURCE** · Seed all catalogue naturals and all compounds reachable from roots.
Reuse the rooted empty tuple and none first.
Install any missing empty tuple before none.
Their logical names are respectively ["builtin","empty-tuple"] and ["builtin","none"] when not already rooted.
Use original pool labels otherwise.
A catalogue zero instead has only the name ["canonical","natural-zero"], including in compound keys.
If no catalogue zero exists, a first computed zero uses the ordinary new-value rule.
Keep three separate durable key types: exact natural digits, ordered tuple child names, and resolved case tag with payload name.
On a committed content miss assign ["formed",k] using one counter starting at 1.
A committed miss advances the counter once, even across different operations.
On a content hit preserve the existing name and set interned true.
Formation still pays the entire quote and supplies live backing even on a hit.
Discarded preparation never advances the counter.
Keep coherent names, headers and digits through teardown.
Use full content equality, never pointer equality.
Each block's slots own their references; each live cell has a separate ticket.
Pool obligations remain separate from run obligations.
A case owns one slot even with empty payload.
Its destructor releases that one obligation, without moving the slot out.
Pool holders and ordinary run holders have separately counted obligations.
Release only existing owners, with checked counts and separate cleanup evidence.
Source: 59; descriptor A06–08.

**INFERENCE · Example.** Let catalogue zero be absent, and let no value 2 have been stored.
Forming zero then 2 creates formed 1 and formed 2.
Repeating either formation keeps its name and still pays.
With catalogue zero present, computing zero keeps canonical natural-zero and the next miss receives formed 1.

## R. The evaluation rules

**SOURCE** · Unless specified otherwise, each example begins with the rule's operands already obtained.
Prices and displayed payments exclude previous operand events.
A full program includes entry, every reached read and each reached paid form.
Bind the rule's evidence to the current event and actual ordered operands.
Use the funding rule F below for every priced step.

### R1. Entry, literal, local
Source: 39,40,46; LET, CALL.

**SOURCE** · Entry applies after admission, before the plain entry body.
It quotes (1,0); Commit binds the offered input to the entry parameter.
Record its binding, source and visit.
A literal quotes (1,0) and selects its pooled reference at Commit.
A local quotes (1,0) and selects the resolved binder's reference at Commit.
Each read has its own event and paid witness, even on repetition.
Verify that a local's source cell is full before Quote.
A failed funding check publishes neither a read nor a binding.

**INFERENCE · Example.** Entry with 4 and grant (2,0) leaves (1,0).
If the root reads its parameter, the read leaves (0,0) and the return is 4.
The two paid debits are (1,0) each.
With grant (1,0) the read stops for work; entry's payment stands.

### R2. Ordered operands
Source: 25,49,65; descriptor A09,B07.

**SOURCE** · Evaluate child positions in written order, once per reached position.
Concatenate paid prefixes and retain each obtained reference and actual origin.
If a child fails or stops, suppress later children and the enclosing Quote.
No separate charge or paid event belongs to ordering.
Record pending child positions, completed references and origins.
A tuple field or case payload reads its contribution once as its value arrives.
A stopped child provides no contribution.
Add, Sub and Compare instead read both amounts at Quote after both return and before-quote has passed.
The read order is left then right.
Close their child evaluation frame when both have returned.
A stop in operand two retains operand one's origin but not its amount.
Do not reconstruct a read that never occurred.

**INFERENCE · Example.** After entry, two occurrences of the same literal each cost (1,0).
If work permits only the first, the second cuts; addition makes no quote.
For two tuple fields the first paid read leaves its contribution in the pending record.
For a binary primitive in the same situation it leaves only its reference and origin.

### R3. Let
Source: 38,65,67; LET; descriptor B13.

**SOURCE** · Evaluate the initializer once.
If it returns, extend the same activation with its reference and execute the body.
No binding or forwarding charge applies.
Publish and deliver let-extension before moving the initializer into its binder.
Record the extension and inherited prefix.
Discharge the binder after securing the body's returned value.
The result's witness and origin follow the body, not the initializer.
If the initializer stops, do not extend or execute the body.
If the body stops, propagate its original end.

**INFERENCE · Example.** At (2,0), let y = literal 1; y costs two reads.
The initializer leaves (1,0); the body read leaves (0,0).
Its result is 1 and the designated witness is the second read.

### R4. Calls
Source: 26,43,65,69,71; CALL; descriptor B04,B09,B10.

**SOURCE** · After obtaining all arguments, use one call event at the written caller site.
Each position requires an independently written producer from its own argument's evaluation.
For reads, primitives and formations use their Commit.
For a returned nested call use that call's caller-site Commit, not a body event.
For a let follow its body recursively.
For an analysis use the selected body's supplier; an outside result keeps its subject's supplier and structural origin.
A later selected supplier replaces the position's earlier subject supplier.
An initializer, discarded binding or later self turn cannot overwrite an enclosing argument's producer.
At Quote inspect each actual position cell and its ticket.
Check full cell, index range, liveness, generation, holder cell, activation, block, unassigned mark and paid witness against the independent producer.
Check all positions then pairwise distinctness of tickets.
All assigned paid events must be distinct across positions and all reached calls, including a refused quote.
Mark assignments only after successful checks; preserve marks on moved tickets until retirement.
A before-quote interruption does not assign.
The price is (1,0), independent of positive arity.
Commit includes the new activation and staged ordered bindings.
Deliver the call before transferring the holders.
Execute the body without another entry event.
Return the obtained reference, retaining the body's actual origin and the creator call's witness.
Record the ready vector, assignments, bindings and paid event.
A child terminal suppresses Quote; an unaffordable call leaves the body unreached.
On a ruled WorkCheck refusal record selection unreached after the refusal.
A scheduled interruption at any call boundary gives no matcher line.

**INFERENCE · Example.** With grant (3,0) after entry, evaluate f(literal 1), where f(x)=x.
The literal, call and callee read each debit (1,0).
Return 1 at (0,0), with the caller's call as witness for the returned argument.
With only (1,0) after entry, the literal commits and assigns to the refused call.
The callee has not entered.

### R5. Self replacement
Source: 71; descriptor B09–12.

**SOURCE** · A self call is eligible only in whole-result position with nothing left in that activation to do.
Follow root, let body and selected continuations; an argument or constructor operand is not whole-result position.
The eligible self call must replace the activation instead of adding frame depth.
Other calls increase depth.
Top depth is 1.
Charge the same call event as R4.
Stage every argument in its own owner before releasing any old owner.
After payment and the interruption boundary, release nested binders inward first, reversing acquisition, then parameters in reverse.
Check all sources and destinations before the first move.
Move in position order, clear old cells and change ticket holder and activation.
Preserve the frame creator and return continuation; keep the latest incoming call for a possible failure.
Restart matching with head zero or the plain root without another entry debit.
Record both activation change and actual depth.
Run-wide visits do not reset.
Check ticket, frame, projection and helper bounds independently; no capacity claim follows from this rule.
The descriptor requires an unpriced analysis visit counter, initially zero, checked at each increment against 2^62−1.
Each earlier visit paid a subject event before returning again; entry precedes the first.
Thus analysis visit number cannot exceed the committed prefix at analysis entry.
The provisional image guard D=64 is separate from this argument.
It fires only at a funded ordinary call at depth D, after hold and any scheduled stop, before frame acquisition.
Under descriptor B11, bound frame cells at depth one by cells(f).
At depth i, add cells(f) to the largest depth i−1 bound over ordinary callees, with empty maximum zero.
Add nonframe and terminal cells to the entry bound, and bound ticket sets separately.

**INFERENCE · Example.** In a plain root f(x)=f(x), each replacement pays one local read and one call.
With (2,0) available after entry, one replacement succeeds and the next local cuts.
Depth stays 1; the second local visit is 2.
Replacing f by a call to a different definition would add depth.

### R6. Tuple formation
Source: 47,49,55,59,63–65; TUPLE; descriptor A09.

**SOURCE** · Evaluate all fields as in R2.
Let j be their number and s their summed contributions, with repetition.
Quote (s+j+1,j+1).
If funded, Stage a header and every slot, even on a content hit.
Commit the identity, retained slots, result holder, debit and record together.
Record ordered references, origins, contributions, header, slots and resulting identity.
An operand terminal suppresses this event.

**INFERENCE · Example.** The empty tuple costs (1,1).
For already obtained 1 and 1, j=2 and s=2, so the quote is (5,3).
For a grant (5,3) return ⟨1,1⟩ with (0,0) available.
A content hit still charges (5,3).

### R7. Case formation
Source: 27,49,55,59,63–65; CASE 75–88.

**SOURCE** · Evaluate the payload.
Quote (h(v)+2,2) for the resolved tag and obtained value v.
Stage one header and one slot under full funding, even for empty payload.
Commit the case, debit and record.
Record the resolved tag, payload reference, its origin and contribution.
A stopped payload prevents the quote.

**INFERENCE · Example.** With obtained 1 and grant (3,2), forming truth.1(1) returns it with (0,0).
Wrapping that case in option.1 costs another (3,2), not the original payload's width.
A zero-field alternative represented by an empty tuple still has one payload slot.

### R8. Addition and subtraction
Source: 23–24,44–45,49,53; ADD, SUB; descriptor A09,A10.

**SOURCE** · Obtain both operands as in R2.
If both are natural, write x,y for their values.
Let a=bits(x), b=bits(y), m=max(a,b), and p=bits(2(a+b+2)).
Addition returns x+y; subtraction returns max(x−y,0).
The addition work quote is a+b+3(m+1)+4p.
The subtraction work quote is a+b+a+4p+2(m+1).
In either row c is the width of its result.
Use the distinct work-first size rule F2.
Reserve result width m+1 for Add or a for Sub, and temporary allowance 4p within work.
These are logical work allowances, not construction charges.
No digit reads occur before work funding.
After WorkHold measure the size read-only, then form the result under full Hold.
For Add visit the m positions low to high, reading left before right when present.
Result width equals m plus the outgoing carry.
The second pass emits the result.
Sub measures from the ordered digits and emits the truncated difference.
Publish one natural and one debit.
Record both ordered references, widths, measured width if reached, phase accesses and resulting identity.
No second formation or extra event occurs.
If either operand is not natural, quote (h(x)+h(y)+1,0) instead.
Use headers alone, retain the admitted none and skip sizing and natural digits.
Record the wrong-kind route and actual operands, without builtin_none on case contribution headers.

**INFERENCE · Example.** For 0+0, a=b=m=1 and p=4.
The pair is (2+6+16,1)=(24,1).
For 0−0 the pair is (2+1+16+4,1)=(23,1).
With (24,1) available the addition returns 0, leaving (0,0).
With (23,0) it stops for work, reads no digit and has width candidates {1,2}.
For wrong-kind addition of ⟨⟩ and 0 the quote is (3,0) and the result is none.

### R9. Comparison
Source: 30–32,49,55; COMPARE; descriptor A11.

**SOURCE** · Obtain both operands; if either is not natural use the same wrong-kind rule as R8.
Otherwise use a,b,m,p as above.
The quote is (a+b+3+4p+1,2) for different widths.
For equal widths add 2m to work.
Check both allowances before holding.
With different widths decide by header, reading no digits.
With equal widths read paired digits from m−1 descending to the first difference or through zero.
Do not shortcut the specified trial access evidence.
Stage order.0(⟨⟩), order.1(⟨⟩), or order.2(⟨⟩) for less, equal or greater.
There is one Commit, not another case event.
Record both operand headers, relation witness, resolved tag and empty payload source.

**INFERENCE · Example.** For 0 and 0 the widths are equal, p=4.
The quote is (2+3+16+1+2,2)=(24,2).
Pay it and return order.1(⟨⟩), scanning bit zero.
For 0 and 2 use a=1,b=2,m=2,p=4.
Pay (3+3+16+1,2)=(23,2) and return order.0(⟨⟩) without a digit read.

### R10. Get
Source: 33–35,51,55; GET; descriptor selectors.

**SOURCE** · Obtain subject t and index i in order.
For an obtained tuple and natural index, quote (2+bits(i),0).
This formula covers both inside and outside positions.
Fund the common quote before deciding the position.
For tuple length j=0 or bits(i)>bits(j), skip index digits.
Otherwise read the index under hold.
Inside means i<j; select exactly that zero-based slot without reading its payload.
Outside returns none without reading any slot.
For a non-tuple subject or non-natural index in a tuple, quote (h(t)+h(i)+1,0).
The wrong-kind route selects none without a position test.
Commit the retained reference without construction.
Record kinds, widths, requested pair, reached position test, accessed slot and actual source where applicable.
A refusal has no position test or result source.
Box B2 explains the shared tariff.

**INFERENCE · Example.** Get(⟨7⟩,0) quotes (3,0), returns 7 and reads slot zero.
Get(⟨⟩,0) has the same price and returns none without reading index digits or a slot.
Get(⟨7⟩,2) quotes (4,0); the width shortcut decides outside, and no slot is read.

### R11. Length
Source: 36–37,55; LENGTH.

**SOURCE** · Obtain t.
For a tuple of j positions, count all positions including aliases.
Quote (1+bits(j),bits(j)) from its header.
After funding form the natural j, using the common natural identity table.
For any other kind quote (h(t)+1,0) and retain none.
Record the kind, applicable width or arity, quote and result source.
Never inspect a tuple field for length.
No size pass belongs to this event.
**INFERENCE · Example.** Length(⟨⟩) quotes (2,1) and returns 0.
Length(0) quotes (2,0) and returns none.

### R12. Analysis
Source: 29,65,67; ANALYSIS; descriptor B01,B02,B13.

**SOURCE** · Only a3b-pair licenses this structural form.
On each reach advance the checked run-wide site visit and publish analysis-enter.
Evaluate the single subject once.
If its choice matches and its ordinal is mapped, read one payload slot.
Acquire an independent owner and bind by written arm position, not by ordinal.
If its choice matches but no ordinal is mapped, run else without reading a slot.
For any other choice or non-case, acquire an independent owner of none, with a structural origin.
Do not run else on this outside path.
The outside result retains the subject's paid supplier.
A selected body instead replaces that supplier with its own.
Record analysis-select before effects and release the temporary subject after acquisition.
The selected body alone executes; a later binder read pays anew.
There is no separate event, construction, debit or activation.
Secure the body result before releasing any binder.
For a subject terminal there is no selection.
On a real cut close pending subjects from inside out; a committed failure gives no subject-cut.
Box B1 contrasts the older other-choice reading.

**INFERENCE · Example.** Declare option as usual and analyze literal order.1(⟨⟩) using option with else literal 8.
The subject read costs (1,0); outside returns none, not 8.
No slot or else read occurs.
If the subject is option.1(7), map ordinal 1 at written arm position zero to a read of its binder.
The subject and binder reads each cost (1,0); the result is 7.
If ordinal 1 is unmapped, only else executes.

### R13. First complete match
Source: 41,69; MATCH; descriptor B03,B05.

**SOURCE** · Only a3b-pair licenses ruled definitions.
After paid transfer, inspect complete heads from written position zero each activation.
Inspect parameters from one; payload depth begins at zero.
A variable accepts and tentatively binds the current reference.
The tentative references borrow from live parameters without new owners.
A constructor first tests kind and full resolved tag.
An empty subpattern list requires an empty tuple payload.
Otherwise descend into its single subpattern.
On the first mismatch discard all tentative bindings and try the next head.
On the first complete match preflight all destinations, live sources and aggregate increments.
Require distinct free tickets for the selected binders.
Record attempts, failing positions and depths, discarded substitutions, chosen bindings, origins and assigned witnesses.
Publish and deliver the selection before installing the independent binder owners.
Execute that body's expression only.
No second head may be tried because the selected body stops.
Matching and binding have no paid event.
On normal return release the binders in reverse after securing the result.

**INFERENCE · Example.** The ordered heads f(option.0()) ⇒ literal 2 and f(x) ⇒ x receive natural 1.
The first pattern fails by kind; the second binds x.
After paid caller argument and call, the body read costs (1,0) and returns 1.
With the argument 1 and no second head, R14 applies.

### R14. Unmatched and propagated outcomes
Source: 42–43,69,75; UNMATCHED; descriptor B06,B07.

**SOURCE** · After a paid ruled call whose last head fails, retain the nearest failing definition and all incoming ordered arguments.
The semantic held set is empty.
The physical owners of those arguments must remain live through projection.
Check the complete vector against the latest incoming call of this activation before moving any position.
Preflight every source and destination, ticket, assignment and witness.
Publish and deliver the unmatched line before transferring the full vector.
Preserve its order and duplicates.
Unwind only remaining live owners, inner frames first, then temporaries, binders and parameters, each group reversed.
Project the failure, then drop terminal cells from last to first.
No further semantic event, fragment, work or construction belongs to the failure or propagation.
Propagate original nearest failure or cut through every enclosing position, including primitive operands.
Retain prior payments, pending evidence and original end.
No later children, enclosing quotes or analyses are reached by propagation.
A failure never supplies a subject-cut line.

**INFERENCE · Example.** In f(option.0()) ⇒ literal 2, call with natural 1.
After entry the argument read and call each pay (1,0).
The failure has definition f, arguments [1], held=[].
With only enough work for the argument, the call refuses instead; selection is unreached.
No failure payload is projected.

## F. Prices and funding

### F1. Fixed or header-known request
Source: 19–47,51,55; TUPLE, CASE, COMPARE, GET, LENGTH, CALL.

**SOURCE** · The row determines its request (w,c) before affordability, except exact natural arithmetic size in F2.
For a known pair compute both nonnegative deficits max(0,w−W) and max(0,c−C).
If work is short, work is primary even when construction is short.
Otherwise a construction shortage is primary.
Check both before holding; for work-only requests check work alone.
On refusal there is no hold, debit, construction or result.
After successful checks, prepare the complete possible hold-stop line before full hold.
The descriptor binds this order for formation, Add, Sub, Compare, Get and length; the entry, reads and calls have their own record writer.
Keep that prepared line available for interruption.
Storage failure there sends no event, cancels any existing work hold once and takes cleanup.
With full hold, prepare Stage privately, including event record and selected sample if applicable.
Preflight all counts, destinations, tickets and record space before joint publication.
Uninterrupted Commit settles the pair to (W−w,C−c).
Drop operands in reverse only after retaining the result.
Discarded private backing has borrowed slots, not acquired obligations.
No normal postcommit Release fragment appears.

**INFERENCE · Example.** Tuple() at (0,0) requests (1,1), has deficits (1,1), and stops for work.
At (1,0) it stops for construction.
At (1,1) it commits and leaves (0,0).

### F2. Natural arithmetic work-first request
Source: 53,55; ADD 7–11; SUB 24–35.

**SOURCE** · Quote w from the widths.
For Add, the possible result widths S are {a+1} when a=b≥2, otherwise {m,m+1}.
For Sub, use the first applicable row:

| Condition | S |
|---|---|
| a<b | {1} |
| a=b | integers from 1 to max(1,a−1) |
| a=b+1 | integers from 1 to a |
| a≥b+2 | {a−1,a} |

If W<w, retain the work deficit and the image D={max(0,s−C): s in S}.
Record min D and sufficient when max D=0, short when min D>0, undetermined otherwise.
A singleton D certifies the exact deficit, not necessarily the exact width.
Keep the symbolic deficit max(0,bits(result)−C), bound to descriptor, row, event, ordered immutable operands and C.
No digit or sizing access occurs.
If W≥w, hold (w,0) and measure exact c read-only, even at C=0.
If C<c, release the work hold once and stop for construction with deficits (0,c−C).
Otherwise prepare the possible stop line with WorkHold still live.
Complete the full hold, Stage and Commit, with no extra debit for measurement.
The only construction paid is the exact width.
A failure before Commit preserves the earlier paid prefix.

**INFERENCE · Example.** With operands 2 and 2, a=b=2,m=2,p=4.
Add requests w=4+9+16=29, c=3.
At (28,1) work deficit is 1 and D={2}; sizing is unreached.
At (29,1) size is measured, construction deficit is 2, and the work hold releases.
At (29,3) the pair commits, giving 4 and leaving (0,0).

## E. Endings

**SOURCE** · A semantic end is return of an obtained value, first allowance cut, controlled interruption, or nearest committed unmatched failure.
No further semantic event occurs after a semantic end.
A pre-entry refusal is not a run's returned value.
Document errors and physical faults have their own classifications.
An incomplete run must not be classified as a return, even if some record bytes resemble one.

### E1. Interruption
Source: 120–124; descriptor A12,B08.

**SOURCE** · The schedule is either no-external-interruption or one target and one cause string.
The target consists of a priced site, positive visit and boundary.
It is independent of the observer's selection.
A legal but unreached target has no effect.
Use exactly before-quote, hold or commit for the boundary.
At before-quote there is no quote, designation, fragment, request, hold or debit for that event.
Keep the applicable pending stacks.
At hold, retain normal funded evidence up through full hold.
Use scheduled_stage after_full_hold, append HostStop and one Release with the full reservation.
There is no published Stage or Commit.
At commit use scheduled_stage after_commit and add the stop beside the unchanged paid terminal.
The debit, publication and selected sample survive; the outstanding reservation is zero.
The interruption precedes normal drops or transfer.
For a call at Commit, physical owners remain in the caller's old cells.
Unwind exactly the actual owners present; do not also run ordinary releases.
The supplied cause is preserved, not replaced by an allowance axis.

**INFERENCE · Example.** Entry with grant (1,0) can be targeted at any of its three boundaries.
Before-quote and hold have paid pair (0,0) and final (1,0).
Hold additionally records reservation (1,0) before release.
At commit the paid pair is (1,0) and availability (0,0).
All three healthy outputs project interruption with the supplied cause.

### E2. Output and internal faults
Source: 55,67,128; PROGRAM-INPUT.md 213–225; descriptor A09,B13,B06.

**SOURCE** · Delivery requires write and flush.
For structural output preflight the sources and prepare the complete line privately.
Complete publication precedes send; corresponding owner changes wait until successful delivery.
A failed store or send preserves the source owners until cleanup and suppresses further output.
A failed enter never starts its subject; failed select installs neither binder nor result.
A failed let-extension leaves its initializer in its temporary.
A failed matcher line leaves parameter owners intact.
Record actual stdout and stderr prefixes separately from completed publications.
A complete received line alone does not prove successful delivery.
Do not resend or offer a replacement projection.
After E3 identification a delivery failure exits 3, storage exhaustion exits 4 and an internal exception exits 5.
Retain the first status and independent cleanup facts.
Internal preflight failure sends no relevant line and goes directly to the named S1 and backstop checks, not ordinary unwinding.
Recovery retains the reached site, phase, prefix, reservation kind and suspended position before inspecting outstanding uses.
The reported failed preparation retains its reservation kind even after cancellation.
A probe observes but cannot change the account.
A closing probe failure does not duplicate an earlier projection.

**INFERENCE · Example.** Suppose a paid event with debit (1,0) publishes before delivery fails.
Even a full received record does not certify flush.
The paid prefix includes that event; the run is incomplete.
If record storage fails before full hold, no paid event is added.

## M. The records and their observers
Source: 116–128; PROGRAM-INPUT.md 213–225; descriptor projection,A12.

**SOURCE** · A fragment records a reached event step.
JSON is a standard text encoding of objects, arrays and scalar values.
Here objects are named-field maps, arrays are ordered lists, and scalars are naturals, strings or special literal tokens.
For each paid, refused or interrupted event keep definition, occurrence, visit, activation, ordered origins, balances and preceding prefix.
Keep latest debit, actual request or reached partial quote, limiting axis, deficits, phase accesses, hold, release, terminal and applicable sample.
Retain pending argument, primitive and formation frames from outer to inner within each stack.
Each formation frame records site, activation, event, current child position and all earlier references, origins and amounts actually read.
Preserve analysis-enter and select, pending subjects and matcher evidence separately.
A callee inherits pending contexts; its own argument evaluation frame is already closed.
No fictitious frame history is added for replacements.
For event_with_check records use FullHold without replaces instead of E2 Hold.
PairCheck includes construction_affordable even where work fails.
Omit builtin_none from case contribution headers.

For a normal return project result only; for a cut project stop with axis only.
For an interrupted run project stop with cause only.
For failure project failure with held=[] and payload of failing definition and all ordered argument values.
There is no result or failure on interruption, and no value traversal on a cut or interruption.
A natural result or natural failure argument is a JSON natural.
A tuple or case is expanded into full text along every slot path.
Preserve each repeated access, marking failure argument accesses with one-based failure_argument.
Include public_actions=[] and later_readable_state={}.
The outer public-projection envelope also has private_projection_accesses beside projection.
The exact envelope function is named REF 5275–79.
No reader line is bought.
Ordinary has no sample.
Linked-exact adds selected_debit and available once, using the selected event's Commit debit and availability immediately after that Commit.
If that event never commits, its debit is (0,0) and availability is the final settled pair.
These observers are separate fresh purchases.

In start_context copy the original context and offered, selection, choices, entry, grant and admitted_input once each.
The first two are arrays; choices maps names to counts including all built-ins.
Entry is the definition name, grant the object and admitted_input the translated logical name.
Echo schedule and omit reading.
Add canonical_zero only for catalogue-seeded zero.
Its value is ["canonical","natural-zero"].
Only a3b-pair adds meaning_manifest.
Its head_coverage maps ruled definitions to all-variable-head if any head has only variables, else coverage-unestablished.
possible_effects is ["unmatched-call"] if any coverage is unestablished, else [].
No guard members belong to this manifest.
Exact rendering and envelope functions named by REF 5221–46,5275–79 and manifest references are external obligations, not new guesses.

### M1. Private interruption fields
Source: 122–124.

**SOURCE** · terminal.stop identifies phase HostStop, the original cause, site, definition, occurrence, visit, committed_prefix, committed_pair and outstanding_at_stop.
Its after field preserves the scheduled boundary.
For before-quote omit scheduled_stage, use null requested and attempted_debit, false debit_attempted and empty request_prefix, fragments and hold lists.
The event_debit is zero, and no Commit appears.
For hold use the recorded reservation, append HostStop and Release once and report zero final outstanding.
For commit preserve exactly the ordinary paid fragments and commit object, adding only sibling terminal.stop.
No separate stop event occurs.
Use pairs as [work,construction].
The site joins definition and occurrence with a dot.
committed_prefix counts Commit events through the boundary; committed_pair sums their debits.
outstanding_at_stop is the reservation before release.
The exact layouts named REF 3655–3688,3812–3816,3838–3844 remain external functions.

### M2. Required suffix and comparison
Source: 116,128; descriptor B08.

**SOURCE** · Match each analysis-enter and select by verified site, visit and activation.
Open subjects are unmatched enters.
At interruption, exactly one subject-cut per open subject follows, innermost first, then one interrupted projection.
A reader line follows only on old purchases with reading, never E3.
The upper limit n+2 does not authorize any missing or extra line.
The external comparator functions CMP 262–284 and 321–333 need this check before A-3b.
Only evidenced output failure permits a strict prefix, which remains incomplete.
Check the next failing storage or transmission, actual bytes, complete publications and cleanup independently.
A failed send can leave partial next-line bytes and count a prior publication; failed storage publishes no such line.
Apply the rule even if the stop line itself matched.
Bind source, offer bytes, conversion, descriptor, required rows, program and map identities, image, build, variant, observer, schedule and expected bytes separately on both receipts.
Exact comparison requires complete canonical bytes, terminal LF and successful completion for that comparison.

**INFERENCE · Example.** Two entered analyses have no select when the inner subject stops.
The required suffix is inner cut, outer cut, interrupted projection.
One cut then projection is not a complete comparison.
If selected entry committed and the later read cuts, linked-exact still has entry's debit and its earlier availability.

### M3. Byte convention
Source: 9,110.
The byte case functions named BYTE-CASES.md and byte-cases.json are external to this input set.

**SOURCE** · The output is UTF-8, a byte representation of Unicode scalar values.
Sort object keys by their encoded bytes at every depth, keeping array order.
Use compact JSON without spaces outside strings or a leading byte-order mark.
End every record with LF, the newline byte.
Write naturals in decimal without leading zeroes.
Emit permitted scalar values literally; escape only double quote and backslash with preceding backslash.
Keep the supplied normalization.
Input object order still determines written positions.
The named REF 74 obj order is the corresponding external function.
Do not use output key sorting to reorder heads or declarations.

## A. Checks before a run starts

### A1. Edition and document
Source: 7,9,11,15; PROGRAM-INPUT.md 17–65,90,126–130; descriptor A01,A02.

**SOURCE** · An edition name binds its exact descriptor independently of the purchase key.
The descriptor itself uses UTF-8 JSON, sorted keys, no spaces outside strings, and exactly one final LF.
Use descriptor.json with the sealed SHA-256 e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e.
A changed, missing or extra row, prerequisite, condition, rule or digest invalidates binding, even with identical prices.
The required rule is case-contribution-one.
For each profile use exactly the union of prerequisites of its forms.
Both names admit entry, literal, local, let, call, tuple, case, add, sub, compare, length and get.
a3a-pair has 22 rows.
a3b-pair adds analysis and rule-selection, with choice.analysis, match.heads and match.unmatched, making 25 rows.
Validate the entire program before judging missing rows.
An installed descriptor disagreement invalidates replay.
Legacy names use their original transports, modes, profiles, diagnostics, records and captures.
Reusing a program here creates another purchase.
An E3 purchase never reinterprets an old stream.

Read one M2-offer-1 document per file, as the edition names mixed/MixA.json and MixB.json.
The image uses the E2 child framing function: nonempty UTF-8 JSON, LF, then EOF.
At most 8,000,000 bytes including LF are accepted.
A non-LF after 7,999,999 payload bytes is incomplete, status 3.
Empty, missing LF within bounds and trailing data are invalid, status 2.
Retain separate transport and storage faults.
This imposes no corresponding new reference bound.
Bind actual bytes in the receipt.
Use one offered handle, one plain unary entry, one admission map, export b and serial-root context.
Use bare batch/start as the purchase key.
K0 and H0 are labels.
The required grant object may contain W, C, both or neither, each present amount a natural.
Missing axes differ from zero.
Require the written selection triple of two strings and a natural for both observers.
Require builtin_pool, a possibly empty list of catalogue labels, all resolving.
It does not switch E3 onto B8's reader.

Use the following fixed document member sets, with E3's exclusions and requirements.

| Object | Members |
|---|---|
| start | batch, start, context, pool, admissions, offered, grant, declarations, program, selection, builtin_pool |
| context | admission, admission_map, build, descriptors, export, program, schedule, scope |
| descriptors | canonical, hash, profile |
| grant | W, C |
| program | entry, definitions |
| definition | parameters, sites, root OR rules |
| rule | patterns, body |
| schedule object | selection, after, cause |

Reject admission_mode, rule_mode, guard_mode, reading, fixture_key, statement and result_maps.
Reject guards, loops, divmod, nullary calls, answer adapters and extra members.
Input JSON has objects, arrays, strings without escapes, canonical decimal naturals and null, as PI permits.
Validate strict UTF-8 scalar values, preserve byte spelling and forbid control bytes below hexadecimal 20 inside strings.
Reject repeated object keys, preserving all member order.
Permit at most 64 open containers; the 65th opener is a reader error.
Use the image offer's separate framing and fields.
The transport function is distinct from reference semantics.

### A2. Catalogue, choices and written form
Source: 13,15,104–106; PROGRAM-INPUT.md 15–53; descriptor A03,A04,B01,B03.

**SOURCE** · Pool labels are unique.
Each entry is a numeral or one of the forms below.

| Form | Meaning |
|---|---|
| ["natural",w,s] | positive width w, exactly w binary digits s in low-bit-first order |
| ["tuple",[labels…]] | ordered slot references |
| ["case",name,count,j,label] | stored choice name and count, ordinal j and payload reference |

The last binary digit is one for widths above one, and zero has the single digit 0.
All references must resolve.
Check acyclicity and unique content throughout the catalogue, even off root.
Freeze the chosen spelling.
Walk input and literal paths, including unused definitions, and separately builtin_pool paths.
Check every reference path, including repeats.
There is a shared 100,000 visit limit for offered and literal roots.
Reserved roots allow 100,000 fresh labels and separately 100,000 grounds, counting multiplicity.
The first excess is a document error; sum the grounds exactly within bounds.
Unrooted entries do not raise independent choice grounds.
At a rooted case test the stored ordinal against stored count, independently of agreement with the program.
Still descend through children under erroneous cases.

Declarations are a name-to-count object or ordered pairs, the latter permitting repetition.
Resolve built-ins option, order and truth to indices 0,1,2, then unique declared names in unsigned UTF-8 byte order.
Keep inverse names for evidence and use resolved identity thereafter.
Check representation limits without allocating by largest ordinal.
Reserve empty and option.0(empty) as in S1.

Resolve the following written nodes with their exact argument shapes.

| Node | Meaning |
|---|---|
| ["local",binder] | resolved binding |
| ["literal",label] | catalogue reference |
| ["let",init,body] | initializer and body sites |
| ["call",definition,[args…]] | positive arity call |
| ["tuple",[fields…]] | tuple formation |
| ["case",name,j,payload] | case formation |
| ["case_of",subject,name,[[j,body]…],elseOrNull] | analysis |
| ["prim",op,[left,right]] | op is add, sub or compare |
| ["length",t] | length |
| ["get",t,i] | Get |
| ["var",x] | variable pattern |
| ["con",name,j,children] | zero or one subpattern |

Child occurrences are local to the definition.
Resolve every site, including unreachable syntax, all heads and all constructors.
Check unique scope, tree shape, valid references and matching arity before judging grounds.
Check a repeated primitive subtree in its written scope, count its written sites once, and evaluate both positions separately.
Do not prune disconnected sites.
Definition, site, parameter and pattern-variable names are nonempty and contain no dot.
No site or parameter uses the name entry.
Parameters must be distinct and cannot collide with site names, even if not read.
Other labels may be any PI-accepted string, including empty.
Declared choices additionally forbid dot, parentheses, comma and the two angle brackets ⟨ ⟩.
This avoids ambiguous printed values.
Check binder uniqueness by scope.
A repeated variable in one head denotes one binder; a uniquely resolved local reading it contributes no separate ground.
These repetitions remain head faults.

### A3. Independent grounds and priority
Source: 75–110; PROGRAM-INPUT.md 53–71; descriptor A05,B14.

**SOURCE** · First validate the document, including schedule, syntax, resolution, reference walks, shapes, arity and walk limits.
A malformed document has exit 2, no valid record prefix.
Then count all independent configuration, admission and profile grounds.
Several give the counted diagnostic with exit 2 and a void prefix.
Exactly one gives only its pre-entry report, exit 0, no debit, sample or projection.
Only zero proceeds to B14.
These checks belong to the image before entry, not compilation.
No formation prediction, G28 exception, recursion diagnostic or previous failure screen applies.

Count either missing grant axis or both missing axes as one ground.
Count missing offered mapping once; a dangling mapping is malformed.
Ordinary ignores selection faults after syntax.
Linked-exact counts visit zero and unknown definition or occurrence independently.
A known let, analysis and non-top entry are structural selections.
Only top entry is a priced entry.
A legal selected site need never execute.
Neither E3 profile has an unknown-profile ground.
Dispatch other names on their legacy routes, respecting their own diagnostics and document priority.

Count each built-in redeclaration and each name repeating an earlier declaration separately.
A name without unique resolution supplies no resolved-count or missing-name ground.
For each root path, missing declaration or mismatch with uniquely resolved count gives one descriptor ground.
Independently count each stored ordinal out of range, even under a faulty outer case.
Use path multiplicity, inclusive label path, root reference, faulty catalogue_reference and stored count.
For a literal, its site joins definition and occurrence by a dot.
For written tags use the uniquely resolved count.
Count each repeated branch after its first and each range breach independently.
If the choice resolves and else is absent, count incomplete coverage once when distinct valid ordinals do not cover the choice.
Count zero is legal and has vacuous coverage with no arms.
Every ordinal tested against a resolved count zero is out of range.
Count empty rules once per definition.
Count rule-head arity mismatch once per head, independent of pattern faults.
Count each repeated variable after its first in a head, traversing parameters in order and patterns outer to inner.
Restart counting each head.
Count pattern choice and range grounds at their written position.
Declaration, branch, rule and payload depth start at zero; parameter position starts at one.
a3a-pair counts each written analysis and each ruled definition once for its missing row, including unused definitions.

For one ground write exactly one line with batch, start, observer, kind=pre-entry and report.
Observer is ordinary or linked-exact.
The report contains category, cause, detail equal to cause, phase=pre-entry, subject={"kind":"program","program":P}, and locus.
P is context.program.
Each locus below names an object with kind and the displayed fields.
Use actual natural numbers, omit unavailable fields and add only the extras listed.

| Category | Cause | Locus | Extras |
|---|---|---|---|
| configuration | missing-required-grant | export(export) | none |
| configuration | visit-zero | selection(selection) | none |
| configuration | unknown-occurrence | selection(selection) | none |
| admission | structural-selection | selection(selection) | none |
| admission | unadmitted-handle | handle(admission_map,offered) | none |
| admission | built-in-choice-redeclared OR duplicate-choice-declaration | declaration(declaration_position) | choice |
| admission | choice-descriptor-outside-program OR root-case-number-out-of-range | input(handle,reference), literal(definition,occurrence,reference,site), or builtin(reference) | alternative,catalogue_reference,choice,count,path |
| admission | undeclared-choice | constructor(definition,occurrence) | choice,alternative |
| admission | case-number-out-of-range | constructor(definition,occurrence) | choice,alternative,count |
| admission | undeclared-analysis-choice | occurrence(definition,occurrence) | choice |
| admission | duplicate-branch-number OR branch-number-out-of-range | occurrence(definition,occurrence) | choice,position,alternative,count when resolved |
| admission | incomplete-case-coverage | occurrence(definition,occurrence) | none |
| admission | empty-rule-definition | definition(definition) | none |
| admission | rule-head-arity | rule-head(definition,rule) | expected,observed |
| admission | duplicate-pattern-variable | rule-head(definition,rule,parameter_position,payload_depth) | variable |
| admission | undeclared-pattern-choice | rule-head(definition,rule,parameter_position,payload_depth) | choice |
| admission | pattern-alternative-out-of-range | rule-head(definition,rule,parameter_position,payload_depth) | choice,alternative,count |
| profile | missing-operation-row | occurrence(definition,occurrence) for analysis OR definition(definition) for rules | operation,profile |

The operation strings for the last row are analysis and rule-selection.
OR separates distinct cause strings or loci, not a literal string in a report.
Use context.export and context.admission_map, the entire offered vector and exact selection triple.
Apply M3 record bytes.

**INFERENCE · Example.** Missing W and C with every other check valid gives one missing-required-grant report.
Both zero is present and entry cuts for work.
A linked-exact selection of an absent site with visit zero gives two grounds and exit 2.
Ordinary with that same selection does not count either.

### A4. Live primitive screen and schedule
Source: 112,120; descriptor B14.

**SOURCE** · Only with zero grounds apply the live primitive screen.
Start at entry; repeatedly follow calls at live sites to include their targets.
In reached plain definitions visit the whole tree.
In a reached ruled definition visit bodies up to and including the first all-variable head, or all bodies if none.
Visit all alternatives regardless of predicted outcomes.
Inspect both operands of live Add, Sub, Compare and Get, and the operand of Length.
Peel arbitrarily many let bodies.
If the resulting expression is analysis, give exit 2 with no records.
Do not look through a call for this test.
The grant does not alter the screen.
Call arguments, fields, payloads and subjects accept outside none.
Committed failure in primitive operands is allowed and propagated unchanged.

The schedule must name a known priced site, including actual top entry, and a positive natural visit.
Reject unknown sites, structural targets, zero visits, unsupported phases or unavailable hooks before entry.
Bind all three hooks for each priced event.
The schedule object has exactly selection, after and cause.

**INFERENCE · Example.** Addition with a direct analysis operand is excluded even with grant (0,0).
Wrapping the analysis in a let body still excludes it.
Wrapping it in a plain function called as operand passes this particular screen.
Other document and admission checks still apply.

## T. What follows mathematically

### T1. One ending
**INFERENCE** · Fix valid admitted syntax, deterministic producer and record functions, grants, and the actual external fault trace.
For the logical evaluator without physical faults, each expression has ordered premises and disjoint result branches.
First match chooses one head; analysis chooses one continuation or outside none.
Each child terminal prevents every later premise and propagates unchanged.
Thus at most one semantic ending can be reached.
Each Commit charges at least one work unit.
Therefore the number of Commit events is at most the initial W.
Unbounded recursion needs infinitely many paid calls, which is impossible at finite W.
Between paid events, structural steps traverse finite syntax, finite heads and finite stored value paths.
They create no new invocation without a call Commit.
Those steps terminate, assuming their required administrative functions do.
It follows that a healthy admitted logical run ends exactly once in a return, allowance cut, unmatched failure or scheduled interruption.
Rejected starts never enter.
For a finite physically incomplete run, the first reported fault survives cleanup, but this is not a semantic ending or guaranteed successful publication.
A bounded delay or host termination cannot be deduced from the tariff.
The proof excludes arbitrary external divergence and missing administrative functions.

### T2. Prices are independent of allowance
**INFERENCE** · Fix a reached row and its obtained immutable operands.
All formulas use widths, kinds, field count, contributions or exact result size.
None uses W or C.
The same result therefore has the same requested pair under any grant reaching that row with those operands.
A content hit pays the same as a miss.
Allowance changes checks, which measurements occur and what deficit information is retained.
It does not change this price.
A symbolic construction term on WorkCheck refusal is not an observed size.
This is a statement about mathematical requests, not their early observability.

### T3. Larger grant
**INFERENCE** · Compare otherwise identical admitted healthy starts with W and C increased componentwise.
Hold the schedule, descriptors, identities, definition choices and deterministic administrative rules fixed.
Until the smaller run's first refusal, the same operands and branches arise by induction over ordered steps.
Their requests are identical by T2.
Subtracting the same debit preserves the componentwise inequality of balances.
Every smaller paid event is thus paid in the larger run as well.
If the smaller run returns, fails, or meets the same scheduled boundary, the larger follows that semantic path.
If the smaller refuses, the larger may refuse there or continue.
A primary work cut can become a construction cut when work is newly sufficient.
A larger grant can also reach a later interruption, unmatched failure, or cut, not necessarily a return.
The selected debit remains equal for common committed selections, but available balances increase.
If the selection only commits in the larger run, its sampled debit changes from zero.
There is no monotonic claim about physical storage, emission failure or unverified auxiliary limits.

## B. Open and distinguished readings

**SOURCE / INFERENCE** · These boxes distinguish genuine missing premises from older readings that E3 explicitly supersedes.
No conditional reading below is a proposed adoption.

> **B1 · Analysis outside.**
> An older else-on-any-outside reading would run else for analysis of natural 0 against option.
> E3's Reading A instead returns none with subject origin, skipping else.
> This is settled for E3, not the whole language.
> R12 follows A.

> **B2 · Get quote.**
> One might quote get.inside only after comparing index digits, then use an outside tariff.
> That would access 2 before funding Get(⟨7⟩,2).
> E3 gives identical formulas h(t)+h(i)+1=2+bits(i) for these tuple-natural routes.
> R10 follows the common funded check and E3 requires the width shortcut.
> Earlier GET permits an unnecessary digit read at the shortcut; E3's skip overrides it.

> **B3 · Bare none as argument.**
> The older LINE69 call sentence demanded a paid result origin for a call argument.
> A call receiving an outside analysis of literal 0 would fail that interpretation.
> E3 accepts it, keeps its structural origin and assigns the subject's earlier Commit.
> R4 follows this explicit replacement.

> **B4 · Structural output.**
> One could move a let initializer before sending its extension, or only after successful delivery.
> On failed send these produce different live owner maps.
> E3 fixes the latter, even if the full line's bytes arrive.
> E2 follows this order; not a remaining semantic ambiguity.

> **B5 · Content identity versus physical backing.**
> Repeating formation of empty tuple might appear free if a pooled empty tuple exists.
> E3 charges (1,1) and stages backing on a hit.
> S1 and R6 follow the paid reading.
> This preserves logical identity without assuming zero physical backing.

> **B6 · Ending qualification.**
> An unconditional assertion of exactly one public terminal line conflicts with failed output.
> A paid entry's send may fail before flush.
> The run then has an incomplete status, not a complete return.
> T1 is a conditional theorem of logical execution; E2 covers observed incomplete output.

> **B7 · Missing wire functions.**
> REF's exact rendering, envelope, stop fragments and obj functions are named in E3 but their code is not an allowed input.
> Even tuple(0) could be rendered with a different separator or name spelling if its renderer were not fixed.
> M assumes the specified named functions, without reconstructing their unprovided exact bytes.
> No exact byte witness or executable conformity is claimed.

> **B8 · Limits and failure.**
> A logical self replacement may preserve depth yet fail an internal ticket or counter check.
> Descriptor B11 describes a separate provisional D=64 depth guard at a funded ordinary call.
> A recursive ordinary call crossing depth 64 separates an image guard from an unbounded ideal logical evaluator.
> T1 uses the logical evaluator and explicitly assumes the administrative functions terminate.
> Actual capacity, overflow bounds and cleanup recordings remain qualifications.

> **B9 · Other pages' checks.**
> RESULT.md's supplied result-map checks and OUTCOME.md's wider outcomes govern other trials.
> A start with result_maps can be meaningful in B15 yet is a document error here.
> E3's exclusions control; no result-check operation, paid windows, requests, guards or separate account observer is imported.
> OBSERVATION.md and OUTCOME.md reinforce the separation of attributed records from checked facts, not extra E3 fields.

> **B10 · Missing reference populations.**
> The named checks.json, mixed records and BYTE-CASES are not allowed inputs.
> Their actual byte expectations may differ from a guessed fixture with the same short name.
> X records only the edition page's statements, not imagined fixture bodies.
> The second-reader exercises are new paper starts and cannot certify those populations.

## X. Evidence, conversion and release boundary
Source: 132–140; REFERENCE.md; QUESTIONS.md; descriptor populations.

**SOURCE** · The edition calls checks.json an index of 180 exact files, comprising 138 originals and 42 B611 gap starts.
Its amounts are [W,C], paid is cumulative debit and linked lists selected debit and available pair.
Text denotes expanded compounds; null result on cut means no return.
Errors and pre-entry reports lack linked projections.
Witnesses name row, prefix, request, premise and starts.
F funds exactly; W, C and WC remove one on named axes where legal.
A refusal pays only its prefix; S_interval supplies inclusive endpoints on arithmetic work refusal.
Repeat positions pay twice.
Unit controls pair the first refusal with payment.
Compare private quotes even when results coincide.
Use gap_coverage and exact funded grants for gaps.
Gap10 and Gap11 select calls before their final local.
Lists denote fields or [choice,alternative,payload].
MixA pays (56,4), including (24,2) to form fresh 2 and (28,2) for less.
MixB pays (43,6), matching a.1, wrapping 7, reading arm position zero, then adding 1.
ZeroSeed and ZeroNew distinguish zero identities and later ordinals.
G28 variants distinguish case contribution from its payload's width.
BareArg distinguishes actual structural origin from supplying payment.
Direct and ThroughLet exercise the live primitive restriction.
NoRules and NoAnalysis test whole-document grounds.
Fail and CallShort distinguish paid failure and work cut.

SST-map.json binds indexed ZIP members and gives S3 section 7 gate and comparison.
Now retains current route; E requires reviewed E3 support; X additionally needs pending-failure repair.
For its twenty candidates use the exact indexed ZIP member and retain written member order at every depth.
Remove admission_mode and rule_mode, replace profile in place with a3b-pair, append builtin_pool with empty and none labels in that order.
Reuse equal entries and append missing ones, empty before none, using the candidate's collision-free labels.
Change no other field, array or program order.
Use compact UTF-8, final LF, independently bind the result and scope labels by new file and descriptor digests.
Regenerate receipts and expected streams; transfer no old ledger.
T9 is program only.
Plants and derivative conditions remain the named S3 213–253 function.

Preserve older populations.
A-3a adds B4 G20–30,40,41; B8 G35–47,49–51; and B11 G21, totaling 30.
A-3b adds B6 G01–38, B14 G01–43 and B8 G48, totaling 82.
E3 closure precedes A-3a and needs reviewed descriptor, reference support and frozen mixed reference records.
A-3a also needs A-2m, S3 and P5 for G21.
Compare an image at its first admitting piece's exit; A-3b follows its own gates.
REFERENCE.md lists missing reference work including separate old-mode switch controls, actual identity probes, structural output failures and cleanup.
QUESTIONS.md requires independent runs, complete receipts and physical image and cleanup evidence.
No freeze, execution, qualification, installation or advancement follows from this text.
