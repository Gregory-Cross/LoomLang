# Reference activation and ownership account

**Words.** An *activation* is one invocation of a definition, with its own map from resolved binders to obtained values. A *reference* names an obtained value. A *name* identifies one use-once value within a run. The *account* is a finite map from names to records. A value's *holder* is the activation that last received it. An *outcome* is the end of a run: a return, a stop for an allowance or a failure. A *Commit* publishes an event's value or binding together with its debit and its record, as the installed pages define it.

**SOURCE · Domain.** "An argument runs each time the operation that holds it runs, in that operation's activation." (L23, working rule.) The reference run's state keeps "consumed: a count for each use-once value", and its outcomes are returned(value), failed(payload, held), asked(request, continuation) and the two stops, each with what is held (L24, proposed). "`held` names the use-once values the run had and did not consume." (L25, decided.) A stop is no drop: the stopped run holds every use-once value it had not consumed, and its outcome names them (L26, decided). A run *moves* a value by binding it, passing it, putting it in a datum or handing it on, and *consumes* a datum when a rule's pattern takes it apart (L27, decided). Taking apart a use-once datum consumes it (L28, decided). Trying a rule's patterns consumes nothing, and only the selected rule's committed destructuring performs the consuming events, bound to that rule's logical activation (L29, proposed). A run *makes* a use-once value at each run of a constructor of a data sort declared use-once, and the count of consumption is a count of consumings, each with its activation (L30, proposed). The count is keyed by name and never by content (L31, decided). A name is a pair of a scope and a count that begins at 0 and is never used again, and a value from outside keeps the name it came with (L32, proposed). A compiled run must consume "each use-once value as $r_r$ does, value for value and activation for activation" (L33).

**PROPOSED · Trial boundary.** Use the run table in [the starts](CASES-USE-ONCE.md) and [its scope premises](CASES-USE-ONCE.md#scope-premises). This reference run uses the priced events in [the execution rules](CASES-USE-ONCE.md#execution-rules) and records its state (L12). Each ownership act belongs to its originating event or terminal record. The static check addresses a separate judgment, and its answer leaves the run table’s rules applicable (L21). A start that passes a use-once value across the entry boundary is held while the host interface is open (L34). Apply the boundary rule from the scope premises.

## Names and activations

**PROPOSED.** Activations are counted from 0. The top entry's body runs in activation 0. Each committed ordinary call creates a fresh activation, which takes the next count (I02). A let and a case analysis begin no activation (L35; I05). Each use-once value has a name. A value the run makes is named made.j, where j is the run's making count: it begins at 0, advances by one at each making and is never used again (L32). A value given at entry keeps the name its admission map supplies (L32). Each committed making receives a fresh name independently of its content (L15, L31). Interning still uses content (L49, decided). The name is kept beside the reference, and a reference carries the names of every use-once value inside the node it refers to. The account's entries do not depend on how a build lays this out.

## Making

**PROPOSED** (L15, L30). A committed case formation of a choice marked use-once makes a new use-once value. Its Commit publishes the value under its fresh name. The *maker* is the formation's site, visit and activation. A refused formation makes nothing. A paid formation whose content equals a node already held commits its full quote and returns that node's reference (I03). The value it makes still has a name of its own.

## Moving and the holder

**SOURCE / PROPOSED.** Binding a value to a parameter, a pattern variable or a let binder moves it. So do passing it as an argument, returning it and carrying it out with a failure. Its name stays and nothing is consumed (L27, decided; for the let, L30, proposed). A local read selects the bound value and moves nothing. A value's holder is set when the run comes to have it: the formation's activation at its making, and activation 0 for a value given at entry. The following two rules govern changes of holder at a paid call and at a successful return. Failure propagation follows the rule in Holding below.

1. at the Commit of an ordinary call whose ordered bindings include the value, or a datum holding it, the holder becomes the call's new activation;
2. at the return of an activation whose result is the value, or holds it, the holder becomes the activation in which that call stands.

A refused call quote and a stop change no holder. A failure moves the values it carries, as Holding below says.

## Consuming

**SOURCE / PROPOSED.** A use-once datum is consumed when it is taken apart (L28, decided; L27, decided). This happens in two ways.

1. **By a selected rule.** After a call's Commit, the first rule whose whole head matches is selected (I04). Each use-once datum that a constructor pattern of the selected head matches is then consumed, in the callee's activation (L29, proposed). Several are recorded in parameter order, outer before inner, a convention of this trial. Trying a head that fails consumes nothing, and a variable pattern binds its value without consuming it (L29; L27).
2. **By a case analysis.** An analysis whose subject is a use-once case of its own choice consumes the subject when it selects a branch, in the current activation (L28, decided). The consuming happens at the selection, after the subject's last event and as the branch binder is bound, before the branch's first event. Its else, and its none answer for a subject outside the choice, take nothing apart. The use-once check refuses this form (L04, decided), but the run is defined all the same.

The account records each consuming in run order, with its activation. In a run of a term that the check refuses, a value can be consumed more than once. Each consuming is recorded, and the run is not stopped by it (L37: the state counts consumption for each value).

## Holding

**SOURCE / PROPOSED.** When the run ends in a stop or a failure, each use-once value that it made or was given and never consumed is held, and the outcome names it (L26, decided; L25, decided). At a stop, a held value's holder is the one it had when the stop arose: a stop moves nothing. A failure hands on what its scope still holds (L18, decided), and handing a value on in a failure moves it (L27, decided). So each time a failure leaves an activation for the activation in which that activation's call stands, the values held by the activation it leaves move to the enclosing one. With no handler in these programs the failure reaches the outcome, where the values it carries are held by activation 0. Under provisional N3, an unconsumed name whose last holder has returned keeps that Account holder and is still listed in the terminal held set. Propagation adds no event (I04). At a call that no rule matches, the use-once argument positions are left out of the payload (I04). A name from a left-out position is held only if the run has not consumed it, as for every other name; when it is held, the call's Commit made the callee's activation its holder, and the failure then hands it outward.

## Outcome states

**PROPOSED.** At a return, each value of the account is in one of three states: *consumed* (one or more consumings), *handed on with the result* (the returned value is that value, or holds it), or *none of these* (neither consumed nor handed on). At a stop or a failure, each value is either *consumed* or *held*, together with its holder.

## Observers

**SOURCE / PROPOSED.** The observers are those that [the input grid](CASES-USE-ONCE.md) fixes.

- Ordinary: the returned value, or the failure slot with its payload and the names held, or the stop slot with its visible primary axis and the names held. A value of a sort marked use-once is written with @ and its name.
- Linked-exact: ordinary plus the selected event's debit, and the available pair after its commit or, when it is not committed, at the run's end after any stop cleanup. A failure has no cleanup, so its pair is the one left at the failure.
- Account: ordinary plus one entry per value, in the order the run came to have the values. Each entry gives the name; the origin, either made with the maker's site, visit and activation, or given at entry; each consuming, with its activation; and the state at the outcome.

A pre-entry refusal has no projection. The held names belong in the public slot, because the outcome of a stopped run names the values it holds (L26, decided). For this trial, the visible stops and failures of the default public behaviour (L50, L51, decided) include the names held.

**INFERENCE · Relation to the check.** The one-way agreement of the check with the reference run asks three things for every term the check accepts and every input. Each value is consumed at most once. At a return, each value is consumed once or handed on. At a stop or failure, each value not consumed is named as held (L21). The account gives these quantities name by name: the number of consumings and the state.

## Price and evidence

**SOURCE · P1 classification.**

| Ownership act | Class in this trial | Source |
|---|---|---|
| Making | Structural, no separate price edge; it rides on the formation's Commit, priced by the candidate case row | L38: hold the full pair and all required private workspace, record capacity and ownership metadata before starting the operation (proposed); L39 (proposed) |
| Moving, and the change of holder | Structural, no separate price edge and no event | L27 (decided); I02: parameter staging belongs to the call |
| Consuming at a selected rule | Structural, no separate price edge, as selection is | L29 (proposed); I04 |
| Consuming at a case analysis | Structural, no separate price edge, as the analysis is | L28 (decided); I05 |
| Holding at a stop or failure | Structural, no separate price edge; part of the terminal record, reserved once | L40 (proposed); I04: the report of references already held has no construction charge |
| Bookkeeping of names, holders and consumings | Structural, no separate price edge; storage in the memory ceiling's B, never in either price | L41 (proposed) |

Ownership acts are structural in the owner's trial. Each belongs to its originating event or to the terminal record. The memory term bounds the bookkeeping. None is a required row missing from this descriptor, so no ownership act gives a pre-entry profile report.

**PROPOSED · Memory term.** Each making costs at least the two construction cells of the case row, so a run with construction grant C₀ makes at most ⌊C₀/2⌋ values, and a making count has at most bits(⌊C₀/2⌋) digits. A consuming happens only after a committed call, or at an analysis whose subject reached an event. A run with work grant W₀ records at most h·W₀ consumings, where h is the largest number of constructor patterns in one head, taken as at least one so that it also covers a consuming at an analysis. Each consuming records an activation count of at most bits(W₀) digits, and each value's maker visit, maker activation and holder have at most bits(W₀) digits too, since each is bounded by the paid events or the committed calls. These bound the account's part of B (L41) by known terms in the grants and the program.

**PROPOSED · Evidence.** Bind each making to its formation's Commit and name. Bind each change of holder to the call's Commit, the successful return, or the failure crossing from the activation it leaves to its enclosing activation. Bind each consuming to the call's Commit with the selected rule and head position, or to the analysis with its branch. Bind the held set to the terminal record. These correspond to the watch's three events: made, consumed and held, each with a name and an activation (L42).

## Held watch

**SOURCE · Provisional C1 (i).** At a failure, a stop or a fuel cut, the compiled watch reports one held event for each name made or given and still unconsumed at that end (D1275–D1276). Check that every report has an actual runtime act and each such act has exactly one report. The propagation crossings do not add held events.

**Attribution.** The report gives the logical raising activation, where the failure or cut arose. For an unmatched call this is the new activation whose probe failed. A fuel refusal before an ordinary call commits belongs to its existing caller. The Account holder continues to record the last recipient.

**Comparison.** At corresponding failure or stop ends, compare the names and their raising activations against the corresponding reference end. For a one-sided compiled resource cut, check the compiled reports, including their activation, against the actual cut. Compare the runs under D1260: the compiled requests form a prefix of the reference requests, and the compiled consumption count is at most the reference count for every name. Record the run as stopped for a resource. A checked violation establishes a mismatch under D1245. Otherwise the unfinished comparison remains incomplete under D1246. Actual watch and act correspondence still requires evidence (D1279). Revisit before another page depends on this convention or if evidence about actual acts or lowering requires a different attribution.


## Governing excerpts

**SOURCE.** Read the excerpts with the [local label directory](CASES-USE-ONCE.md#source-labels).

> L23 · An argument runs each time the operation that holds it runs, in that operation's activation.

> L25 · `held` names the use-once values the run had and did not consume.

> L26 · A stop is no drop: the stopped run holds every use-once value it had not consumed, as an endless run does, and its outcome names them.

> L15 · Each run of a constructor of a data sort declared use-once makes a new value, whatever its content […]

> L31 · Each thing a run makes new has a name of its own: a use-once value in the reference run carries a name as a sequence does […], and the reference run's count of consumption […] is keyed by that name and never by content.

> L32 · it begins at 0, each making takes the next count, and no count is used again.

> L32 · A use-once value that comes in from outside keeps the name it came with.

> L27 · Returning a use-once value, passing it along and putting it inside a datum all move the same value.

> L27 · It *consumes* a datum when a rule's pattern takes it apart, and the fields pass to the pattern's variables under the names they had.

> L30 · binding a value to a let's variable consumes nothing

> L30 · is a count of consumings, each with the activation it happens in.

> L28 · Taking apart a use-once datum consumes it […].

> L29 · Trying a rule's patterns is non-consuming.

> L29 · Only the selected rule's committed destructuring performs the consuming events; the lowering must bind them to that rule's logical activation.

> L35 · A source core let begins no activation

> L43 · A run that returns has consumed each such value or handed it on.

> L38 · hold the full pair and all required private workspace, record capacity and ownership metadata before starting the operation.

> L41 · Storage a build uses for frames, memo, trail, interner or meter state never changes either price, whatever its form, and belongs in $B$.

> L40 · Reserve the final report once.

> L34 · Open: the interface for use-once ownership at the host boundary

> L18 · Performing a failure hands on what its scope still holds: in a scope whose last operation is a failure, a use-once value with no other site has that failure as its site.

> L27 · A run *moves* a value, keeping its name and consuming nothing, by binding it to a pattern variable, by passing it as an argument to an operation defined by rules, by putting it in a datum, and by handing it on as a result or in a failure.

> L12 · the reference run with the record of its state

> L49 · For $v, w$ not sequences, $\mathrm{node}(v) = \mathrm{node}(w) \iff v = w$ in content (interning)

> L50 · By default it is public behaviour: the returned values, the visible stops, the public actions, and the state a later call can read.

> L51 · Where a run ends in a failure, the failure is part of that public behaviour, as the run's result, with its payload where […] observes it.
