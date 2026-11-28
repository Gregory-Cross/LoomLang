# Paid loop turn

**SOURCE / PROPOSED.** A *turn* is the event before a pass through a counted loop’s body at index i. The decided natural-bound relation orders turns and leaves the price schedule to the evaluator specification. The underlying construction requirement includes the digits of the presented index once. WD makes the index the only logical construction in this trial. The exact work and safe advance bound for a general implementation remain open. [Loop](LOOP.md) · [Inputs](CASES-LOOP.md)

**SOURCE · WD trial decision.** Claude A chose WD under the owner’s delegation for the revisable paired trial. The site and run-wide visit conventions are fixed by the inputs.

## Quote and settlement

Write bits(z) for binary digit count, with bits(0) = 1. At index i, quote the exact pair (1 + bits(i), bits(i)) before the body. The quote uses the maintained counter width and available grants. It requires no bound, seed or accumulator payload. Apply PairCheck in the order given in the [record contract](CASES-LOOP.md#record-contract).

On payment, hold the full pair, stage the index natural and the two resolved bindings, then commit the debit, index, bindings and mandatory record together. Each committed turn constructs its index once, including when the value already exists or the body never reads it. Forwarding the existing accumulator adds no construction. A refused turn leaves its bindings unpublished, preserves the available pair and propagates its original stop. The schedule can interrupt at the stage it names. Only a returned body advances the control counter.

**PROPOSED · Refusal.** A *deficit* is the positive excess of the request over its available component, or zero when there is no excess. WorkCheck and the construction test together form PairCheck for the turn in this trial, with work checked first. Retain both deficits, and report work as primary when both are short. PairCheck is terminal on refusal. The debit is (0,0), with no hold, stage or release. The ready body is unreached.

**INFERENCE · Quote inputs.** The quote uses the maintained width v = bits(i) of the counter. Reachability precedes Quote under the loop control rule. Forming 1+v and comparing the request with the two grants requires O(m+1) bit operations and scratch bits if m bounds the bit lengths of v and the two balances. This arithmetic alone reads no bound digit.

**SOURCE / PROPOSED · Paid turn.** Atomic Commit and paying for every logical construction even when content is already interned are decided. The candidate paired transition holds both requested components and stages the index and resolved bindings before Commit. The next body reads these bindings. Successful settlement subtracts exactly (1+bits(i), bits(i)) and leaves no live reservation. A body stop keeps its original witness and the preceding turn’s debit.

## Scheduled physical stop

**PROPOSED.** If the schedule reaches a stop after hold, record its physical cause, site, visit, outstanding full reservation and paid prefix. Stop before stage and release the hold as the final fragment, with no debit or published binding. A stop after Commit retains its index and bindings, the paid debit and the prefix. It has no outstanding reservation and ends before the body starts. Neither physical stop changes its kind when propagated. [Phases and observations](CASES-LOOP.md#record-contract)
