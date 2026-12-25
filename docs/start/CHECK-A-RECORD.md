# How to check an E3 record

This page is about edition 3. A record of edition 4 (`a4-pair`) has other members in places: its rules are on [the edition's page](../../compiler/m2/editions/E4/EDITION.md) and in [its list of members](../../compiler/m2/editions/E4/MEMBERS.md).

A **start** describes a program, its input and the allowances for work and construction. A **record** is the sequence of JSON lines for one observer. A **Commit** pays for a step and publishes its effect. A **projection** is the last line of a run that reaches entry and finishes with a result, a cut, a failure or a stop of the schedule. A pre-entry report stands alone.

**Decide what you can claim.** Checking the shape of each line establishes only that shape. For exact agreement, predict each line from the start and what you have already verified. Get E3's own rule file (`descriptor.json`) and verify its digest independently, even if the producer supplies a matching copy. Keep separate evidence that output and cleanup succeeded. See E3-a, Domain and document, and E3-e, Observation and interruption.

**Check for a run first.** If a [run sheet](RUN-SHEET.md) came with the lines, check it: it checks the named file fingerprints and reported ending, and can repeat the start; it does not prove provenance or correctness. Follow E3-a's input rules for the reference evaluator or the compiled program. For an evaluator invoked by [the E3 runner](../../compiler/m2/editions/E3/tests/README.md#judge-your-own-evaluator), read exactly BYTES bytes and then the end of input (EOF). The runner omits the document file's final line feed (LF). A compiled image instead follows E3-a's LF and EOF framing.

Validate the whole document, including unused definitions. Then count independent reasons for refusing entry under E3-d, Pre-entry decision and located records. One reason gives one report and exit 0. Several give an exact count in a diagnostic, no record lines and exit 2. With none, apply E3-d's final check (B14) even at zero work. If it rejects, expect no lines and exit 2. Empty output alone proves nothing.

For a B14 refusal the E3 runner recognizes the words “analysis as a live primitive operand”. The runner can accept other words, count the expected ending and still report that the message did not show its kind.

**Reconstruct each step.** Use E3-b, Charges and timing, E3-c, Identity, continuations and calls, and E3-h, Members of the records. Follow only reached children, in written order. Track each visit, invocation, binding, waiting operation and open analysis. Derive reads, prices, reservations, results and balances. Refusal pays nothing. Number newly formed values from one, even when their contents repeat.

**Check the names in `start_context`.** Follow the offered handle through `admissions` to its pool value. Write its label in `admitted_input`, except that zero is named `["canonical","natural-zero"]`. Include `canonical_zero` with that name exactly when the pool contains zero, even if no root reaches it.

For the empty tuple and `none`, reuse the matching pool entry if a root reaches it. Start from the offer, every literal (even in an uncalled definition) and each label in `builtin_pool`. Follow tuple fields and case payloads. If no root reaches a matching entry, use the built-in name from E3-c.

Only `a3b-pair` includes `meaning_manifest`, in every `start_context`. List every definition with rules in `head_coverage`, called or not. If there are none, write `{}` for `head_coverage` and `[]` for `possible_effects`.

Check where each operand came from. A returned call uses the call's own Commit. In E3-h's example, record line 9 names Commit 4, even though Commit 7 made the sum. A direct `Q-CaseNone` means the subject had the wrong kind or choice. Keep its origin. As a ready call argument it also needs the payment that supplied the subject.

For a chosen branch, count branches in written order from zero. Write that position in both `selection.position` and the binding’s `branch_position`.

**Check the ending under E3-e.** When a call to ordered rules runs out of work at its check, expect `rule-selection` with `unreached` immediately. An interruption at the call has no selection line. A stop after Commit keeps the payment. Close still-open analysis subjects innermost first on a stop. If no rule matched, keep the ordered failure arguments and emit no subject cuts.

Expand repeated values and their accesses at every position in the projection. For a cut or a stop of the schedule, write `[]` for `private_projection_accesses`. Only `linked-exact` adds the selected payment and balances immediately afterward. If that visit never committed, use zero payment and final balances.

Check E3-d's exact byte spelling, including sorted object keys, array order and one line feed per line. Require one final projection, end of output and exit 0 for a completed run that reached entry. Treat a failed capture as incomplete, even if the last line looks right.

Keep the bytes received and compare them with the beginning of the expected record. If they match but stop short, E3-e requires evidence of output failure. The run is still incomplete. The runner’s table of exits covers answers only.

The rules named here, E3-a to E3-h, are the sections of [the page of edition 3](../../compiler/m2/editions/E3/EDITION.md). [The test set](../../compiler/m2/editions/E3/tests/README.md) has the right records to compare with.
