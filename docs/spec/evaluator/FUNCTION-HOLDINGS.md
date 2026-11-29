# Bound arguments: holdings, ends and continuations

**Words.** A *use-once value* is a value with a *name* that the run must consume exactly once or hand on (L31). A *use-once function* is, in the governing text, a binder whose body has a site of an outside use-once variable (L33), a pattern variable standing for a bound argument of multiplicity 1, or a continuation holding use-once state (L31, L25); the naming rule below specifies the effect of binding a function to a parameter declared 1. The *account* is a finite map from names to records. A value's *holder* is the activation that last received it. *Consuming* a use-once datum is taking it apart; *discharging* a use-once function is running it (L25). An *outcome* is a return, a failure or a stop. A *capture* is an entry of a function value's saved environment. An *interruption* is a controlled host stop that the schedule offers at an occurrence, visit and edge. The schedule’s triple is its *marker*. A *continuation* is the binder an output request carries as its last argument (L30). Labels: SOURCE, INFERENCE, PROPOSED. Read the labels with the [label directory](CASES-FUNCTION-VALUES.md#source-labels).

Apply these holdings rules together with the application rules.

**SOURCE · Domain.** A parameter declared 1 carries a duty to call the function once (L03). Running a function discharges its obligation (L25). Binding, passing, putting in a datum or handing on moves a value (L26). The held set names what the run had and did not consume (L27, L28).

**SOURCE · Standing.** The owner adopted N-b (one name per bound formation), X-a (moves of captures) and Y-a (omit function positions in failure) for B18A in the f3-and-b18a-leans record. B17's last-recipient convention N3 and the held-watch activation reading review-C1 remain provisional. Only the private watch convention uses that activation reading. Under B17 C3, a named input or a marked entry result holds the run offer pending a host ownership interface.

**PROPOSED · Trial boundary.** A committed formation of a case marked use-once makes a fresh name at its site, visit and activation. A call binding that value, or a value holding it, makes the callee its holder. Returning such a result moves it to the caller. A local read leaves the holder unchanged. A matching constructor pattern consumes the marked case that it takes apart when the complete head is selected. A failure moves the unconsumed names held by each exiting activation outward. A stop preserves each holder. Under provisional N3, a name's holder is the activation that last received it, even after that activation has returned. Ownership acts add no event or debit. This page adds function values, captures, the application boundary, interruptions and the continuation's shape.

## Use-once functions

**PROPOSED · Identity.** A function value's identity for naming is the reference one formation produced (one reach of one binder occurrence, at its site, visit and activation), carried with that reference through every binding. As for data, a name is kept beside the reference and never merged by content: two formations never share a name, even with equal binder and equal saved environment. A refused formation produces no function value.

**PROPOSED · Naming.** The first call Commit that binds a function to a parameter declared 1 makes a name from the shared making count (L29). Its maker is the call site, visit and new activation. Later call Commits binding that formation's reference move the existing name at either multiplicity. Application Commit consumes the name in the fresh activation. Record each consuming if the same named function is applied again. A formation with no such binding has no name.

## Captures

**PROPOSED.** Forming the function moves no name. A call Commit binding the function moves each captured name to the callee. An application Commit moves each captured name to the fresh activation. These moves do not consume captures.

## Ends

**PROPOSED.**

1. **Return.** At the return of an application, a value that is the result, or held by it, moves to the activation standing at the application.
2. **Failure.** A failure in an applied body propagates out of the application like a failure out of a callee; held values move outward at each crossing, to activation 0 at the outcome.
3. **Unmatched call with a function argument.** Leave out every function position. Binding to a parameter declared 1 names a previously unnamed function. An existing name follows its reference at either multiplicity. At failure list each unconsumed name, including any such function or capture, and transfer the names held by each exiting activation to its caller. Keep the other payload-eligible arguments in parameter order.
4. **Stop.** An allowance stop, on work or on construction, or an interruption moves nothing; each unconsumed name is held by its current holder.
5. **Uncalled function.** A named function neither applied nor handed on is in state *none of these* at a return and *held* at a stop or failure.

<a id="interruption-markers"></a>

## Interruptions

**PROPOSED.** An interruption at an occurrence, visit and edge is a controlled host stop at the first matching reach of that event. *before_attempt*: before its Quote; nothing of the event is recorded beyond the reach. *after_full_hold*: after the full pair and mandatory private resources are held, before staging; no stage, no debit, the hold released last. *after_commit*: after Commit, before forwarding or any continuation; the paid record, result and debit stand, and an application's bindings and consumings exist. The Ordinary stop slot writes the stop as *host interruption*, with the held names; it names no allowance axis. A selection that has not committed when the run stops gives (0,0) with the pair after cleanup.

**PROPOSED · Where a marker applies.** At an occurrence whose reach begins an event of its own, a *before_attempt* marker fires at the first matching reach, before Quote, even when the price or later fragments remain pending. A port request has such a reach. The stop records a host interruption and the held names. At the pending request, *after_full_hold* and *after_commit* require the corresponding fragments from batch 19.

## Entries and quote scopes

**PROPOSED.** When the entry definition is defined by rules, the top entry binds its parameter and then selects a rule as a call does, in activation 0; if no head matches, the run fails with payload (entry, ⟨input⟩). For an application-premise start the outcome is that of the application at the premise site: its result is returned there, and no enclosing frame exists.

## The output continuation

**PROPOSED.** Form the port's last binder by the [formation rule](FUNCTION-APPLICATION.md#formation) before the request reach. Its saved environment holds captures as above. The request has no ordinary call Commit. Whether saving the continuation names it, and the behavior of the request, reply and resumption, belong to batch 19. Apply a matching before-attempt marker at the request reach and sample any already committed selection.

## Observers

**PROPOSED.** A function value appears in neither a returned value nor a payload. Its name can appear in held sets and Account entries. For a named function record its binding call's site, visit and new activation, its consumings with activations, and its state. Order names by making.

## Price and evidence

**PROPOSED · Price standing.** Naming, moving and discharging a function and moving a capture have no separate price edge; holding is part of the terminal record; an interruption is a supplied input.

**PROPOSED · Evidence.** Bind each function name to its making Commit, each move to its Commit or return, each consuming to the application Commit and the held set to the terminal record. An activation and its holdings stay separate from the saved-reference identities. The compiled watch for the promised-once function remains due (D1281).
