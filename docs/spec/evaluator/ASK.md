# Ask: the output request and the saved continuation

**Words.** A *run* is a finite or infinite sequence of reference states from one start. An *activation* is one invocation, with its own finite map from resolved binders to references. A *reference* names one obtained value. A *frame* is the record of one activation not yet returned: its definition, its retained bindings and, when its body waits for a value, the let that will receive it and the body that follows. An *event* is a reached, priced step with the fragments Quote, WorkCheck (or PairCheck), hold, stage and Commit; a *Commit* publishes the event's value or record together with its debit (S33). A *grant* is the pair (W, C) of work and construction allowances. A *port* is a declared operation whose rules the host supplies (here the slice 1 output). A *request* is the pair of a port and the ordered list of its observed arguments. A *continuation* is the binder a port call carries as its last argument (S01). The *saved continuation* E is the continuation value together with the frames of every activation that waits on the request's answer (S07, S12). The *asked state* is the run state whose outcome is asked(request, E) (S10). The *request prefix* is the ordered list of requests a run has committed. A *name* is an injective label of one use-once value within a run; its *holder* is the activation that last received it; the *account* is the finite map from names to their records (OWNERSHIP.md). A *marker* is a supplied host stop at an occurrence, visit and edge (FUNCTION-HOLDINGS.md). Labels distinguish governing text, inference and proposed rules.

Use the installed CALL, LET, FUNCTION-APPLICATION, FUNCTION-HOLDINGS, OWNERSHIP, GUARDS and LINKED-EXACT rules. The abstract output port takes bytes and a formed continuation with one unit variable. The admissible reply is an empty done. The host can also leave the request unanswered. The exact source symbol, concrete signature and wire remain open. A purchased meaning manifest, uses query or first check follows the installed MANIFEST.md rules R-M2 through R-M4 with resolved-record identity from STORE-IDENTITY.md R-S2.

Local labels S followed by digits identify governing clauses.

**SOURCE · Batch 19 standing.** The owner adopted A1, B2, C1, D2, E1, F0, G0, H1, I1, J1, K1 and P1 for this abstract trial with the formed port binder. The manifest and uses purchase follows the installed scoped rules. W, Borrow/Retain and CU remain comparisons with adoption deferred.

## Governing text

**SOURCE.** "An effect is an operation whose last argument is a bound continuation, so order is written into the term." (S01, proposed). "Its output sends bytes and the host replies “done” carrying nothing. `[decided]` One request takes one admitted reply (§8.9)." (S02). "A request $f(\vec v)$ excludes the last, bound continuation $k$, saved with its pending frames as $E[k(-)]$. Compare the request at its observed arguments (§8.10)." (S07). G-Ask: from $P_f(\vec v,k)$ and "f requests", $E[f(\vec v,k)]$ gives $\mathsf{asked}(f(\vec v),E[k(-)])$ (S08; "This fixes what the reference does", decided, S09). "At an operation with a continuation the outcome of `step` is $\mathsf{asked}(\mathit{rq}, E)$, $\mathit{rq}$ the request and $E$ the whole saved continuation, including its pending frames" (S12, decided). "Refused: the output's own continuation whose body consumes a use-once value bound outside it … Not refused: a value that waits while an output is asked from inside a call" (S03, proposed). The bound "permits: one output operation reached through Ask" (S04, decided). "Every reached event has a positive work price $w$ and a nonnegative construction price $c$." (S27, proposed). "An effect that cannot be recalled is issued only once its record and ownership transition can be published at that same boundary." (S33, proposed). Open: "the output operation's exact symbol and signature" (S05); "the interface for use-once ownership at the host boundary" (S06); request charges "are unstated" (S19).

**SOURCE · inherited.** The port's last parameter is a bound parameter with a written multiplicity under the trial premise C2-port (BOUND-ARGUMENTS.md rule 4). The continuation is formed by Rule F at F-C before the request (FUNCTION-HOLDINGS.md, *The output continuation*). A before_attempt marker at the request fires at its first reach, before its Quote (FUNCTION-HOLDINGS.md, *Where a marker applies*).

## Rule

**Rule K1 · Reach.** At a call of a port, evaluate the written arguments left to right in the current activation by their own rules. The last argument is the continuation binder, formed by Rule F at its own site and visit. A cut or failure in an argument propagates at its own site; the request is then unreached and nothing below is recorded.

**Rule K2 · Guards.** Apply GUARDS.md to the complete obtained vector, including the formed continuation, before the request Quote. A rejecting condition fails with (port, condition(h), ⟨observed data arguments in parameter order⟩). Omit function positions under Y-a. The request is unreached.

**Rule K3 · Request event.** At the port call’s site and visit in the current activation, Quote (1,0) for publishing the already obtained references. WorkCheck uses the work balance. When it passes, hold (1,0), stage the request and saved continuation, and Commit. The quote needs no byte traversal. The saved frames belong to the storage account B (S34). The reference keeps the formed port binder in the saved continuation.

- *Stage.* Stage the request record ⟨id, port, observed arguments⟩, where the observed arguments are the data references in parameter order and the continuation is excluded (S07). Stage the asked record ⟨id, E, holdings⟩ (K5).
- *Commit.* Publish together the debit, the request record appended to the request prefix, and the asked record. The run step then ends with asked(request, E). The Commit is the only place the request becomes visible (S33).
- *Refusal.* A WorkCheck refusal is an allowance stop at the port call's site and visit. No request record, asked record or debit arises. Earlier Commits stand, and each name stays with its holder. The refusal records the requested pair, both balances before the attempt, both deficits and the primary axis (S28).

**Rule K4 · Identity.** Number requests r0, r1, … in Commit order within this run. Number delivered, checked attempts starting at one within each request ([REPLY.md](REPLY.md)). The supplied schedule addresses that occurrence. Correlation on a real wire remains open.

**Rule K5 · The saved continuation.** E consists of:

1. the continuation value ⟨binder, saved environment⟩ with its formation origin (site, visit, activation), parameters and body;
2. the saved frames: one entry for each activation created and not yet returned, in creation order, each with its definition, its retained bindings as references, and, where its body waits, the receiving let and the following body. A returned activation is no frame;
3. the holdings: each name made or given and not consumed, with its holder (S37, proposed; OWNERSHIP.md *Holding*).

Saving copies no value. Each binding keeps its reference and each name stays beside its reference.

**Rule K6 · Ownership.** Saving the formed continuation preserves existing names and holders. Request Commit neither makes a name for the continuation nor moves or consumes any name. Include all outstanding names in the holdings, including a name whose last recipient has returned under the provisional holder rule.

**Rule K7 · Markers.** before_attempt fires on first reach before Quote. after_full_hold fires after the full hold and before staging. Release the hold last, publish no request or debit and report host interruption with the current holdings. At after_commit the request, its debit and the saved asked record are already published. The outcome remains asked(request, E) with the request outstanding and each live name held (asked). Record the enclosing host end separately.

**PROPOSED · K8 Formation before the request (Borrow/Retain comparison, adoption deferred).** The port continuation is priced F-C under every reading. The installed baseline is F-C. For another bound function formed before a request, readings BR: **BR1** F-C (1, 1 + r) at every formation; **BR2** a view (1, 0) for a function proved to end within its forming activation's lifetime, counting a suspended activation as live; **BR3** the same view, with suspension ending the proof. Use F-C whenever the view premise is not met.

## Observers

**PROPOSED.**

- *Request prefix*: the ordered request records, each as id, port and observed arguments, a bytes argument written as its byte sequence.
- *Continuation frames* record E at each request Commit, with its current disposition outstanding or resumed ([RESUME.md](RESUME.md)). The enclosing host end after Commit leaves the disposition outstanding.
- *Ordinary at an asked end*: an asked slot holding the request id, port and observed arguments, and the held names with their holders. A function value appears in neither slot.
- *Linked-exact* samples an earlier selected Commit at that Commit. If the selected event has no Commit at the asked end, sample (0,0) with the available pair after applicable cleanup. A bare selection of the port call’s occurrence and visit denotes the request. Selecting its resumption requires the resume discriminator in the purchase. Resolve admission for each named observer on its own fresh copy. A per-step event selection belongs to the linked-exact purchase. A structural selection refuses that offer before any event projection (LINKED-EXACT.md). Independently purchased Ordinary and Account copies use their own admission conditions. Account includes Ordinary and adds the per-name record (OWNERSHIP.md). A shared start defect, such as a missing required grant, still applies to every copy that requires it.
- *Account*: as OWNERSHIP.md, with the state *held (asked)* and its holder for each live name at an asked end.

## Bounds

**INFERENCE.** A serial step can wait on at most one outstanding request. Bound the saved live activations by the initial activation and funded creations since entry, including applications. A full-entry run also pays for the initial entry. A supplied suspension needs its own initial frame and holding capacities. Account separately for references, attempt records and ordered field slots, continuation storage, index widths and buffers. Empty done carries no fields. The independently checked frame and storage terms and descriptor bytes remain due.
