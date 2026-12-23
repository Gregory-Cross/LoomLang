# How to check an E3 record

A **start** describes a program, its input and the allowances for work and construction. A **record** is the sequence of JSON lines for one observer. A **Commit** pays for a step and publishes its effect. A **projection** is the final report of a completed run.

**Decide what you can claim.** Checking the shape of each line establishes only that shape. For exact agreement, predict each line from the start and what you have already verified. Get E3's own rule file (`descriptor.json`) and verify its digest independently, even if the producer supplies a matching copy. Keep separate evidence that output and cleanup succeeded. See E3-a, Domain and document, and E3-e, Observation and interruption.

**Check for a run first.** Follow E3-a's input rules for the reference evaluator or the compiled program. Validate the whole document, including unused definitions. Then count independent reasons for refusing entry under E3-d, Pre-entry decision and proposed located records. One reason gives one report and exit 0. Several give an exact count in a diagnostic, no record lines and exit 2. With none, apply E3-d's final check (B14) even at zero work. If it rejects, expect no lines and exit 2. Empty output alone proves nothing.

**Reconstruct each step.** Use E3-b, Charges and timing, E3-c, Identity, continuations and calls, and E3-h, Members of the records. Follow only reached children, in written order. Track each visit, invocation, binding, waiting operation and open analysis. Derive reads, prices, reservations, results and balances. Refusal pays nothing. Number newly formed values from one, even when their contents repeat.

Check where each operand came from. A returned call uses the call's own Commit. In E3-h's example, record line 9 names Commit 4, even though Commit 7 made the sum. A direct `Q-CaseNone` means the subject had the wrong kind or choice. Keep its origin. As a ready call argument it also needs the payment that supplied the subject.

**Check the ending under E3-e.** When a call to ordered rules runs out of work at its check, expect `rule-selection` with `unreached` immediately. An interruption at the call has no selection line. A stop after Commit keeps the payment. Close still-open analysis subjects innermost first on a stop. If no rule matched, keep the ordered failure arguments and emit no subject cuts.

Expand repeated values and their accesses at every position in the projection. Only `linked-exact` adds the selected payment and balances immediately afterward. If that visit never committed, use zero payment and final balances. Check E3-d's exact byte spelling, including sorted object keys, array order and one line feed per line. Require one final projection, end of output and exit 0 for a completed run. Treat a failed capture as incomplete, even if the last line looks right.

The rules named here, E3-a to E3-h, are the sections of [the page of edition 3](../../compiler/m2/editions/E3/EDITION.md). [The test set](../../compiler/m2/editions/E3/tests/README.md) has the right records to compare with.
