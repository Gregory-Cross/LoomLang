# Independent simulated visitor: grant-2, linked-exact

Scope: I read the viewer's labels/disclaimer and the single grant-2-linked-exact JSON-lines capture. This is a desk walkthrough, not a browser execution, evaluator run, or independent correctness check. The capture has three private-event records followed by one public-projection record.

## What happened

The run starts with 2 work units and 100,000 construction units. Its entry is definition d, and the admitted input is the reference named "one". The start names a selection (d, entry, visit 1) under the linked-exact observer.

1. At d.entry, visit 1, entry asks for [1 work, 0 construction]. WorkCheck accepts it. FullHold records the reservation, Stage introduces activation 1 with parameter d.p bound to "one", and Commit number 1 publishes the binding. One work unit remains.
2. At d.x, visit 1, the local read asks for [1,0] and succeeds. The source is the d.p binding established by Commit 1; Commit 2 publishes the reference "one". The record shows this is child 1 of the pending add at d.r. Now zero work remains, while all 100,000 construction units still remain.
3. At d.y, visit 1, the literal's source names "two". This is the second child of that pending add, with the earlier x reference already recorded as completed. The literal quotes [1,0], but WorkCheck fails with deficit [1,0]. There is no FullHold, Stage or Commit for y; its event debit is [0,0] and its attempted_debit is null. The chosen stop is work, at d.y, WorkCheck, under serial-root. I see no committed value for y, no completed add and no returned result. In particular one plus two should not be mistaken for a returned three.

The cumulative paid pair in the final private event is [2,0]; the final settled allowance is [0,100000]. That differs from the linked-exact public projection, which records selected_debit [1,0] and available [1,100000], corresponding to the selected entry visit. Publicly the stop is simply axis "work", with no public actions and an empty later-readable-state object. The public sample isn't a final balance, and isn't a second debit. The capture's names "one" and "two" are reference labels; it does not independently establish their numerical interpretations or the contents of a supplied value pool.

## Where a new visitor might stumble

- "Selected record" and "selected sample" mean different things: navigating to y or the projection does not change the fixed linked-exact selection at entry. A tiny caption saying exactly which site and visit the sample refers to would help.
- "Work and construction over time" with a public projection showing 1 work available and a terminal private record showing zero could look like a refund. Explicitly repeating "after selected entry / not end of run" beside the sample would prevent that reading.
- "WorkCheck", "FullHold", "Stage" and "Commit" are unfamiliar labels. On this refusal path the crucial distinction is quote versus charge: asked 1, paid 0, no construction touched. A plain-language gloss would make the stop apparent.
- "Named values and shared references" could imply that a mentioned literal is already obtained or that reference names prove numeric values. Showing y as quoted but never obtained is useful. Repeated names alone don't prove numeric equality or live storage.
- "Program / current occurrence" is a helpful orientation label, but with only the record file I can infer a pending add, not reconstruct the complete source program or verify that source and graph agree.

## Evidence boundary

The disclaimer says the viewer reads recorded data; it does not execute the program, verify an answer or decide correctness. I agree with that boundary. This record tells a coherent story about an allowance-limited refusal and a selected sample, not that admission was valid, ordering/tariffs were right, the trace is complete or genuine, a compiler conforms, or an installed run occurred. Its identifiers and paid-prefix fields are claims within the capture. The viewer can help me inspect them, not certify them.

No algorithms, evaluator, other records or live page actions were used in this interpretation.
