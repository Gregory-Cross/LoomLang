# Inclusive span of one arrival · reference version R2

A pair is an element of ℕ², in the order (work, construction). Addition, subtraction and order on pairs are componentwise. A start fixes the resolved program and entry, admission map, price descriptor, initial grant and account, starting logical memo state and scheduled controls. An occurrence d.n is a written expression position in a resolved definition or rule body. An activation is one invocation with its own resolved bindings. An arrival begins evaluation at an occurrence. Its forwarding delivers the value to the enclosing evaluation, or as the result for the root. An attempt is one reached event witness. Its visit is its ordinal among attempts at that event site in the run. A Commit publishes a debit with the event's result or mutation and required record. An extent is the interval from an arrival to its forwarding or to the terminal transition.

**SOURCE · Standing.** The owner's G decision adopts the repaired R2 definition on its SP1 domain as normative reference text. The reference clauses below have that scope. The reading adds no compiled observation, export purchase or compiled promise. LINKED-EXACT retains its own selector, account and purchased fields.

## SP1 · Covered domain and dispositions

The reading applies to an admitted reference run in a single serial root account. The run uses only the kinds in SP4, with a price for each reached event, and ends by return, allowance cut, failure or controlled reference host stop as in SP6. The starting logical memo is empty. In the following table the configuration refusal concerns the span selector.

| Disposition | Premise | Result |
|---|---|---|
| Malformed selector | A synthetic site, absent written occurrence or ordinal outside the positive naturals. | Configuration refusal before entry. |
| Outside domain | Pre-entry refusal of the reference run, a reached event with no price, a crash or uncontrolled or ambiguously published end, a supplied nonempty memo map, a non-serial schedule or a kind outside SP4. | Status `outside domain` for the start. |
| Well-formed selector whose arrival is absent | The run is in SP1 and the occurrence has fewer arrivals than the requested rank. | ⟨unreached, (0,0)⟩. |

The reached-but-unpriced turn under Reading A of the bounded checker is an instance of the missing-price condition. A reached priced entry that cuts before the root arrives is an execution allowance cut and has no arrivals. Pre-entry refusal is the outside-domain condition above. SP1's end forms do not include an outstanding request or an unanswered wait.

## SP2 · Selector

A selector σ = (d, n, a) gives the resolved definition, its written expression occurrence, and the positive arrival rank. A test definition or rule body can supply a written occurrence. Scope-qualified paths distinguish equal text at different positions. Top entry, loop turn and synthetic membership or condition test sites are event sites and cannot be selected as written occurrences. The selector fields are `definition`, `occurrence` and `arrival`. The reading is `span`. A linked-exact selection uses an event's site and visit.

## SP3 · Arrival, forwarding and ordinals

At any occurrence d.n, count arrivals from one over the whole run, in arrival order across activations. Evaluate covered premises in their written order. An arrival closes at forwarding. A Commit before forwarding leaves that arrival open. For an arrival that never forwards, its extent ends at the run's terminal transition. Top entry and the preceding admission lie outside all extents.

## SP4 · Contents of an extent

The ordered components below contribute only where reached. A structural record contributes no debit. Its own premises and their reached events can still be part of the extent. Each listed kind closes at forwarding.

| Kind | Contents, in order |
|---|---|
| Literal, local read, zero-field tuple | its own attempt |
| Tuple, case construction, primitive (add, sub, mul, divmod, compare, shift, bitwise, get, length, byte get, byte length, concat, wrong-kind arithmetic) | operand arrivals in written order, then its own attempt |
| Call to an unmarked or ruled definition, or a marked miss | argument arrivals in written order. In B15, the ready record, then each membership and condition test call with its test-body arrival and its guard verdict record. The written call attempt. A ruled invocation records selection after its paid call or test call, before any matched body. This includes B14 rules and B15 ruled tests. The callee root or matched rule body arrival. In B15, the result-check record |
| Marked call with a completed entry (hit) | argument arrivals, then the hit attempt |
| Let | initializer arrival, then body arrival. Let extension is a structural record |
| Counted loop | bound arrival, then seed arrival. For a natural bound n and each i < n: the turn attempt at `.turn`, then, if that turn committed and nothing stopped there, the body arrival. Loop control records. It forwards after Q0, after a zero bound, or after the control decision c = n |
| Case analysis | subject arrival, then the selected branch or else arrival. Q-CaseNone has none. Analysis records |

Binding, forwarding, lexical exit and body transfer are structural. In the checked-result rule the named record is read after the called body returns and before the caller forwards that result. This check is a structural transition with its own verdict and allowance. It has no execution attempt or execution debit.

## SP5 · Numeric reading

Write Σ(t) for the sum in ℕ² of Commit debits in the root account through prefix t. Let Σ_open(α) be Σ at arrival α, before its first premise. Let Σ_close(α) be Σ at its forwarding or the final committed total Σ_m for an arrival still open at the terminal transition. The span is

    span(α) = Σ_close(α) − Σ_open(α).

This sums exactly the Commit debits within the extent. For a reached selector the reference reading R(s, σ) is ⟨tag, span(α)⟩ with the tag from SP6. Σ_open and Σ_close are derivation quantities. The answer's numeric field is the difference.

## SP6 · Phase tag and terminal owner

The terminal owner is the arrival at which a non-returning run's original end arises. An end at entry before the root arrives has no terminal owner and has an empty open chain. These clauses determine the owner for ends during an extent.

- At an attempt refusal or controlled stop at a reached attempt, use the innermost arrival containing that attempt. This applies before Quote, after its hold and after its Commit.
- An unmatched rule selection belongs to the written call that invoked the selection, including the written call triggering an unmatched synthetic test. A failed match has no matched body arrival.
- A rejecting guard verdict and a rejecting or exhausting result check belong to the triggering written call once the test or checked body has forwarded. The propagation keeps the originating terminal owner and end kind.

The open chain is the owner and its enclosing arrivals at that end. The last priced attempt can belong to a different arrival.

| Tag | Condition |
|---|---|
| `finished` | arrival a of d.n was forwarded |
| `cut inside` | arrival a is in the open chain and the end is an allowance cut on any named axis, including B15's `result-check` (RESULT.md, result-check exhaustion) |
| `failed inside` | arrival a is in the open chain and the end is a failure |
| `stopped inside` | arrival a is in the open chain and the end is a controlled host stop with a physical cause |
| `unreached` | d.n has fewer than a arrivals |

A return closes every reached arrival. If an arrival forwarded before a later terminal transition, it keeps its finished tag.

## SP7 · Ends and cleanup

- **Return.** The reading of each reached arrival is finished.
- **Allowance cut at an attempt.** The refusal debits zero. The open chain starts at the owner identified in SP6.
- **Structural failure.** Earlier commits stand. The selection or verdict adds no priced attempt, hold or debit.
- **Result-check exhaustion.** The execution pair remains at the checked body's last event. The body has forwarded to its call. The call and its enclosing chain are cut inside on the separate result-check allowance.
- **Controlled reference host stop.** Before Quote there is no debit at the stopped attempt. After its hold there is no debit and the hold is released. After Commit the debit stands. The stopped arrival stays open at that end because forwarding was unreached.
- **Cleanup.** Releasing holds leaves Σ_m unchanged. With an admitted priced entry cut before any arrival, every well-formed selector reads unreached.

## SP8 · Relation to balances

**INFERENCE.** At a settled root-account prefix with initial grant g, available = g − Σ. Settled opening and closing balances k and k′ in that account therefore give span = k − k′. For an allowance cut the closing value uses final settlement. A result-check end takes the same execution total even though the stop uses a separate axis. For a failure or controlled stop use the committed prefix definition in SP5. A live reservation affects the free pair and leaves Σ unchanged. Use two settled endpoints of the same account with the same fixed cap, if any. Mixing a root sample with a locally capped remainder need not give the span.

## SP9 · Nested arrivals and sums

Distinct activations can reach the same occurrence, producing distinct nested arrivals. The enclosing extent includes the nested spending once within its own total. In a sum of spans, each attempt's debit is multiplied by the number of summed extents that contain it. The sum equals the debit of their union exactly when no positive debit is counted more than once. The extents form a family ordered by nesting and disjointness. Entry is outside that family.

## SP10 · Counted loop

Each loop arrival contains its bound, seed, reached turn attempts and reached body arrivals. Within one loop evaluation, the kth body arrives after the turn at index k − 1 commits with no stop at that turn. A turn within the loop lies outside the body's extent. Q0 and a zero bound have no turn or body. Forwarding closes the loop. The loop's arrival rank counts evaluations of the loop expression, and its synthetic turn visits count turn attempts.

## SP11 · Memo

A hit extent includes its arguments and hit attempt and has no callee root arrival. A miss includes the callee root or matched body where reached. Reservation, installation and release add no debit beyond the call row. The reading depends on the reference memo history from the empty map and the installed key and completion rules. A change to memo marking can change later reachability and ranks.

## SP12 · Shared and interned values

For the covered nonsequence values, logical interning identifies equal contents and the obtained argument's node determines the memo key. Node identity of an obtained value leaves two written positions distinct. Physical sharing alone changes no reference charge or memo decision. Each construction pays at its occurrence under the installed tariff. Replaying one evaluated child into multiple positions is outside SP4.

## SP13 · Separate event sample

**SOURCE / INFERENCE.** LINKED-EXACT fixes the available-pair sample at a selected Commit, or the terminal available pair with zero selected debit when applicable. It retains its pre-entry rule for a structural selection. The inclusive reading uses the arrival extent and tag. A leaf with just its own attempt has the same numeric span as that attempt's debit when it is reached. For a compound arrival, reached premises and a reached callee's body can contribute to the span. Structural arrivals are selectable within SP1. Two settled samples give the span by difference when they establish the endpoints of the selected extent in the same account.

## Consequences and scope

**INFERENCE.** The span of a forwarded arrival is the sum of the reached immediate sub-arrival spans and of the debits in its extent outside those sub-arrivals. Use the same decomposition through the terminal transition for the open chain. If entry committed, its debit plus the first root arrival's span is the final committed total. The reference reading is determined by a fully bound SP1 start and selector. That inference depends on the reached transitions, including forwarding, the end cause and attribution. Equal priced attempts alone can leave those facts undetermined.

## Open choices for a future purchase

**SOURCE / PROPOSED.** Reconsider a compiled purchase at a named consumer's workload, or at the slice 2 or slice 4 design return when an actual use depends on it. The separate decision would set the exported selector vocabulary, timing and source-path contract, any enclosing export scope, the checked stop mapping and its fields, and the policy for partial answers. It would price reference and compiled correspondence, evidence retention and answer latency for that workload. The present adoption leaves compiled metadata and the existing compiled-agreement contract at their existing scope.

- **P1, cost claim withdrawn.** For a future allowed selector the exact tag and span would have to be obtainable. A proved summary is one means. The information requirement gives no universal per-path or per-event metering cost.
- **P2, information constraint for a future purchase.** If two admissible executions agree on retained information and require unequal purchased answers, that information cannot support the purchase. A checked exact aggregate can suffice without recovering each constituent debit. This applies to the bought fields at the promised version and scope. Funding from a bound requires a known returning path that the grant does not change, matching replies, and no intervening stop or tighter cap. A numeric root projection from existing metering needs checked root correspondence, the same account's settled total and the entry contribution. There is no required physical pricing pass or general ban on a transformation family from this condition.
- **P3, future stop and partial-answer policy.** At a compiled-only stop keep established mismatches and the comparison's inconclusive unexamined suffix. A claim that a selected arrival already closed needs checked evidence. The reference tag stopped inside needs a matching reference host stop. Injecting a new stop into a replay changes the start. An incomplete or unavailable field, an explained omission or a restricted domain remains a public policy choice.
- **P4, future selector scope and source paths.** A contract exposing a reusable private source path can expose an additional observation. Pre-run and post-run selection can both use a finite exported vocabulary, or expose raw paths if allowed. Link-time binding can identify that vocabulary and version. Compatibility after edits needs separately justified correspondence. Selection time and path exposure remain separate choices.
