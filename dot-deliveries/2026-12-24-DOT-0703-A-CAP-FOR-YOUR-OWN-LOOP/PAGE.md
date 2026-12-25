# A cap for your own loop (E3, no interrupt)
A price is a pair of natural numbers, work and construction.
Compare pairs component by component, not by their sum.
A cap is sufficient, not necessarily the exact price.

1. Give the actual resolved definition and the input shape.
2. Name the mathematical state, including any accumulator.
3. Pick an invariant saying what is known about that state.
4. Prove a terminal case using the actual source's reads, tests and result.
5. Prove a step, taking the bounded computation of the smaller state
   as a hypothesis. Show that the invariant survives the step.
6. Add the cost of reads, arguments and the single call to the callee's
   body. Use the call lemma; never charge the same body twice.
7. For a selected case, prove which arm is selected and pay for the
   subject and selected body using the case lemma. There is no separate
   fee for the analysis itself in E3.
8. Use the countdown lemma when a natural number drops by one.
   Use the list lemma for a remaining list, even a list of pairs:
   choose the pair as the element type, and keep the accumulator in
   the state. Consume exactly one element on each recursive step.
   A step cost may vary with that element and accumulator.
9. For uniform step cap S, terminal cap Z, n steps suffice at Z+n*S
   in each coordinate. A varying budget may instead be a recurrence.
10. Add entry once; the whole-entry lemma speaks about the actual
    unmarked run, assuming admission and the chosen entry definition.
    A sufficient cap does not predict the outcome for smaller grants.

Example mathematical state: list of pairs (a,b), accumulator t.
Invariant: t is the sum of all processed a+b.
One step updates t to t+a+b and consumes the pair.
A separate proof must bound both additions and any tuple reads.
The list lemma does not establish those costs, binding correctness,
or the invariant for you. It packages the induction.
