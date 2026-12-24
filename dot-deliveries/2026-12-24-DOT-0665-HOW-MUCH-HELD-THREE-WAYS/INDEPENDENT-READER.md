# Independent page-only reader • 0665

Read only delivery/READER-PAGE.md, SHA256 35bf281fae487e94c631c6d59b143830ff3ca58d2d21c37a869ddecc864f5f2e. No author choice, code, proof, result or run inspected.

My three choices, independently:

1. **Treat a final call to another definition as a transfer.** If the caller has no remaining work after the call, do not count its waiting obligation merely because a written definition is still structurally enclosing the call. Conversely, recursion that adds each returned result must retain the waiting calls, since they still owe work. This is a logical rule, not a promise of physical tail-call elimination, and does not change the existing self-jump rule.
2. **Count a binding while it may still be read in the remaining computation, not for its entire lexical lifetime.** Before a branch is chosen, conservatively include a binding that is read in any still-possible branch; after selection, drop it if no remaining path reads it. Do not use hindsight about the finished run, because an online or prospective bound cannot rely on knowing which future branch wins. For the comparison followed by an independent tuple, release the formed number after comparison if the continuation does not refer to it.
3. **Count held name/operand positions of genuinely waiting calls, as well as their reachable value cells and call obligations.** A waiting caller retaining two references to the same formed tuple holds two positions, but its tuple cells and already-formed reachable parts are counted only once. This records a real distinction between holding one reference and holding a large ordered continuation full of aliases, without pretending the value itself has been replicated.

One real drawback: these choices require an exact prospective liveness/ownership rule and a canonical way to count positions in continuations; that is a harder specification and proof burden than retaining lexical scope and counting only values. Before a choice, conservative may-read can overestimate actual retained information; two implementations must agree on the logical potential-read convention rather than deciding it from their physical storage layout.

My priority is a logical measure meaningful in the middle of a computation, usable without hindsight, and capable of distinguishing genuinely pending information from the same cells reached through aliases. I would not choose a variant solely because it gives smaller peaks. These choices make no changes to program execution, budgets, answers or paid work/construction. No physical heap/stack/record/process-memory inference or measured limit follows.

Verdict: the page makes all three independent choices comprehensible. My choices are recommendations, not an adopted semantics or an implementation result. No run performed.
