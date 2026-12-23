# Simulated visitor — Add (linked-exact)

I read the viewer's visible static UI labels and disclaimer and the one supplied example record stream, without executing the viewer or evaluator. This is a reading of a capture, not a validation of the run.

## My account of the run

The recorded public outcome is **3**, with no public actions and an empty later-readable state. I interpret this as a completed addition, not a refusal or stop. The story in the four private-event records is:

| Record | Site, visit | What the record says happened | Debit (W,C) | Settled available (W,C) |
|---|---|---|---|---|
| 1 | d.entry, 1 | Activation 1 opened; binder d.p bound to input reference one | (1,0) | (99999,100000) |
| 2 | d.x, 1 | Local use of that same one, supplied as operand 1 | (1,0) | (99998,100000) |
| 3 | d.y, 1 | Literal reference two supplied as operand 2 | (1,0) | (99997,100000) |
| 4 | d.r, 1 | Add the ordered pair one, two; form fresh reference ["formed",1], reported natural 3, binary digits 11, width 2, not interned | (28,2) | (99969,99998) |

The initial grant is (100000,100000). Every event reports an affordable quote and Commit. The add record shows a work-only hold of (28,0), size pass reporting construction 2, replacement by a full hold of (28,2), staging and then one Commit. Those holds are not two separate committed payments. Total charged over the run is (31,2), with no outstanding holds or deficits in the four private-event records.

The fifth record is the linked-exact public projection, not a fifth charged event. Its selected debit is (1,0), available is (99999,100000), and result is 3. The selection in start_context is [d,entry,1]. That makes those two allowance figures the sample of the first event, not the final run balance: the selected entry precedes the actual add. The first event's reference binding and the later local use of one share a *recorded reference*, so I would not count them as two freshly constructed naturals. The two ordered operands have different source sites and commit ordinals. The projection accesses the payload of the formed result reference.

## What I cannot conclude

I can add the displayed amounts and see that the reported arithmetic result, reported selection and accounting are consistent with this story. I cannot determine that the evaluator really followed these rules, that every event was captured, that the quoted tariff is the correct tariff, that source text maps to these sites, or that the recorded identifiers correspond to particular real physical objects. Neither a reference token nor a repeated reference proves physical sharing. There is no independent adjudication or installation evidence here. I did not execute the interface, inspect parsing/rendering algorithms or consult other examples.

## Reading friction / potential misleading framing

- The opening disclaimer is strong and accurate in scope: recorded data only; no execution, answer verification, or correctness decision; historical captures are not installed runs.
- The labels "Selected record", "Program / current occurrence", and the selection of d.entry can be easily conflated. The record I am browsing (e.g. d.r) need not be the event the linked-exact observer purchased. Explicit separate labels for "Viewing record", "Observer's selected event (d.entry visit 1)" and "Final recorded allowance" would avoid the main misunderstanding. In particular (99999,100000) beside outcome 3 must not read like the ending balance (99969,99998).
- "Work and construction over time" could mean elapsed time or physical memory. These are recorded allowance/debit units ordered by recorded events, not a wall-clock performance trace, memory high-water mark, or physical bytes. I'd label the axes "By recorded event / commit ordinal" and "Remaining reference allowance" or "Committed reference units".
- "Named values and shared references" is useful for one, two and ["formed",1], but I'd qualify shared as shared in the recorded reference vocabulary. "Program / current occurrence" should not suggest this isolated capture contains a reconstructed or verified source program.
- The label "Walk the steps" can imply one navigation increment per phase, although a private-event JSONL line can include Quote through Commit and the final public projection is not a charge. A tiny persistent legend (record, phase fragment, paid event, observer selection) would orient a first reader.
- These are risks based on static labels and the supplied record, not observed defects in rendered behavior.

**Most useful first improvement:** keep the observer's selected event and its allowance visibly separate from the currently browsed event and the final recorded balances even on the result panel.
