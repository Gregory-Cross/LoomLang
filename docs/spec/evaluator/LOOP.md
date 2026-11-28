# Counted loop

**SOURCE / PROPOSED.** The counted-loop relation P-For governs natural bounds. The paired profile and its record conventions apply at trial standing. [Inputs and observer contract](CASES-LOOP.md) · [Paid turn](TURN.md)

## L01 · Bindings and order

A *reference* identifies a value in this start. A *binder* is a resolved variable position. An *activation* is one invocation of a definition with its own binder-to-reference map. A *site* identifies an occurrence within a definition. A *visit* counts reaches of that event site, starting at one over the entire run, including all activations. A *turn* is the event before one pass through the body.

The natural-bound loop order, zero-bound result and non-natural result are decided. The order of obtaining a non-natural bound and its seed and the paired composition are proposed. Claude A chose Q0, WD and C1 under the owner’s delegation for this revisable trial. In `for x < e1 from y = e2 do e3`, evaluate the bound `e1` once and then the seed `e2` once, under the balances and state left by its predecessor. Neither new binder is in scope in those premises. A stop propagates immediately with its original witness. An unreached premise contributes no fragments. After both values are obtained, inspect the validated kind of the bound. This kind test reads no payload digit and has no event.

For natural bound n, let the initial accumulator be the obtained seed reference. Visit the indices i with 0 ≤ i < n in increasing order. A turn at a loop written at dK.nZ has event site dK.nZ.turn. Each committed turn binds dK.nZ.x to the constructed index and dK.nZ.y to the current accumulator. Evaluate the body in that extended map. Only a returned body supplies the next accumulator. Forward the final accumulator on completion. At a zero bound, forward the seed without a turn or index construction. No separate event arises from binding an obtained reference, ending the loop or forwarding a result. Nested loops maintain separate binding environments and control state. Use the originating entry, call or turn when recording a binder read.

## L02 · Q0

When the obtained bound is outside the naturals and the seed has returned, the loop forwards the admitted built-in `none` with the pair left by the seed. This end has no turn, quote, hold, stage, fragment or debit. The built-in `none` is the option alternative carrying the empty tuple. Events reached while obtaining the bound and seed retain their own prices and records.

<a id="loop-control"></a>

## L04 · C1


The loop control tests whether the current counter c is below the obtained natural bound n. Its bounded reachability reads are auxiliary work outside both allowances. They add no event, fragment or price.

Let Wₛ be the work remaining at this loop’s first control decision, b = bits(Wₛ) and u = bits(n). Use the width metadata prepared at admission or at paid construction of the bound. The read bound assumes a normalized binary width count in a sized sequential header. Inspect at most bits(b) count digits and an end indicator to classify u as exact u ≤ b or wide u > b. In the wide case keep only the flag. Every reachable c satisfies c ≤ Wₛ < 2ᵇ ≤ n. This branch reads no digit of n and stores no position u−1.

In the exact-width branch with u ≥ 2, the implicit top position h = u−1 distinguishes c = 0 from n. With u = 1, read the single digit to determine equality or the live position. In a live state c and n agree above h, with zero in c and one in n at h. After a body returns, increment c and maintain its width. When the carry reaches h, examine lower bound digits in descending order. The first one becomes the new h. Exhausting the scan gives equality. The scans are disjoint. For u ≥ 2 they begin only after at least 2^(u−1) committed turns.

Each loop execution inspects at most b bound digits, in addition to the capped header access. With bounded sequential header and digit access, each decision and increment uses O(b) bit operations and O(b) extra private frame bits beyond the bound-reference slot. The invoice uses the width of c, distinct from the bound width u. An implementation must account for its actual header, backing, cursor and frame costs.

**INFERENCE · Bounds of the comparison account.** A bound-digit read inspects one digit of the obtained natural's payload. A flip is one change of a private counter digit during an increment. With the normalized header and sequential backing assumptions above, each bound digit is read at most once per loop execution and a wide bound needs no payload read. For t committed turns of that execution there are at most min(b, 1+t) digit reads and at most 2t counter flips. Only returns of bodies increment the counter. Each increment sets one zero digit and resets trailing ones, so total resets cannot exceed the number of settings.

**INFERENCE · Run bound.** Let W₀ be the initial work grant. In this expression model each completed seed evaluation starts with a paid event disjoint from turns. These first seed events are distinct across loop executions. If two seed evaluations are nested, the inner bound reaches an event in the outer seed before the inner seed's first event. Disjoint seed evaluations have distinct first events directly. These seed events and all committed turns each cost at least one work unit. The number of control executions plus their total committed turns is therefore at most W₀. The resulting bounds are W₀ bound-digit reads, 2W₀ counter flips and W₀ control decisions for the run. Reached phases during an interruption must account for the work actually performed. The bounds are for the stated bit-access model. [Private records](CASES-LOOP.md#record-contract)
