# Expected, written before the proofs of 0242 were opened

Read first: UNMATCHED, MATCH, CALL, OWNERSHIP, ARGS, LET, TUPLE, CASE, ANALYSIS, OUTCOME, OBSERVATION, CASES-MATCH (docs/spec/evaluator);
E3 EDITION, QUESTIONS, REFERENCE, mixed/Fail, mixed/CallShort and descriptor.json, whose member `contract` holds the text of S3
(numbers below are its keys); the reference evaluator's `invoke`; the compiler's calls.py, arms.py, choices.py and the runtime.
Only the headline of the delivery was known.

## What must hold on a call that matches no rule

E1. Arguments left to right, each once, each into its own cell. A cut or failure in argument j ends the run's evaluation of the call:
    no later argument, no quote.
E2. Quote (1,0) with all k arguments ready and each position's earlier payment checked, also when the quote is then refused.
E3. W = 0: a work stop at the call, debit 0, selection "unreached" (one line after the stop line). No head tried, no failure.
E4. W >= 1: Commit of (1,0) first, then the new activation, then the heads.
E5. Heads in written order from rule 0; positions 1..k; a constructor tests kind and whole tag before its slot; no subpattern means the
    payload must be the empty tuple; first mismatch discards the tentative bindings of that head.
E6. Only after the last head fails: failed((f, <v1..vk>), held = {}), f the callee, not the caller; all positions, duplicates kept.
E7. No fragment, event, debit or construction for the failure or its propagation. Committed prefix, spent pair and sample stay.
E8. Propagation: no let binding or body, no later argument, field, operand, no enclosing quote, no arm of an open analysis, no
    analysis-subject-cut (S3 B07, key 90): a cut has such lines, a failure has none.
E9. Exactly one end: result, stop or failure. Linked-exact adds the selected event's debit and the pair after it, or (0,0) and the final pair.

## Ownership (S3 B06, key 88; B10, key 106)

O1. k separate terminal cells outside every frame. Check the whole vector (cells, tickets, generations, holders, blocks, marks, distinct
    tickets, empty destinations) before the line; send the "unmatched" line; then move 1..k with nothing that can fail between.
O2. Then drop only what is still live: innermost frame first; in a frame temporaries, binders, parameters, each in reverse order.
O3. Project from the terminal cells; then release k..1.
O4. After a self tail call the vector is that of the newest replacement call, not of the call that made the frame. The old formals and
    binders were released before the jump; the creator is kept for a return only.
O5. A failed storage or send of the unmatched line moves nothing: the parameters are still the callee's and the sweep releases them.
    A failed projection releases the rest of the vector k..1 and the run is incomplete.

## Smallest cases that could break it

1. k = 1, one rule, wrong kind: d(p) = f(p). Grant (3,0) fails, (2,0) is a work stop (mixed/Fail, mixed/CallShort).
2. f(p,p): two positions, one block, two tickets. A vector kept as a set, or by block, loses one.
3. f(x) in the arm a.1(x) of a case that nothing else holds: the argument is a field of the subject. After select the subject is
   released; the argument lives only if the binder and then the read took their own owner.
4. g(e1, f(e2)): argument 1 is in g's temporary when f fails: released by the sweep, never in the vector; no quote of g.
5. Self tail call then failure: d1(ch0.1(x)) => d1(x). The vector is <x>, not <ch0.1(x)>.
6. A failure in a let initializer, in a let body, in an arm, in a subject, in a field, in a primitive operand.
7. k = 0: with no parameter every head is the empty vector and matches, so a nonempty rule list never fails; an empty list is refused
   at admission; and E3 has no nullary calls at all. So no unmatched nullary call exists.
8. The send fails after the line is complete: the published count includes it, cells unchanged.
9. A head that fails at position 2 after binding position 1: binding discarded, nothing was owned.
10. Reading every head again after failure, or testing heads before the payment: same end, wrong price on the refused twin.

## Expected of the counts

A complete failing run with grant n has n priced events of (1,0) when it has only entry, reads and calls, and exactly one start one short for
each of its priced events: the event at step j is refused at W = j-1. Formation events break this (they also have construction and more than
1 work). So one-short runs = the sum of the priced attempts of the base runs; the committed ones are 0+1+..+(n-1) for a base with n events.
Page cases that must fail: CASES-MATCH G12, G14, G16, G18, G19, G20, G23, G25, G27 (by hand); stops G28, G29, G33 to G36 if the grant is short.

## Added after the checks

One expectation was wrong: G27 returns, since P11 has a second rule with a variable. The failing page cases are G12, G14, G16, G18, G19, G20,
G23 and G25.
