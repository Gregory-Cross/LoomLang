# Independent statement reader (0652)
Read only STATEMENT.md SHA-256 b1c19005b980d160db26320aab03bb1ebe0b99edf78df7437de4b90cbbc87af1. No implementation, proof, outcomes or evaluator consulted; no run.

## What the proposed totality buys

The proposed reader is a structurally/fuel-bounded version of E4's proof-side reader, not a new semantics or runtime allowance system. Previously the proof had to assume the step equation of an opaque partial function. Giving recursion a finite decreasing bound makes its defining equations accessible to Lean's kernel. The numerical fuel here belongs to decoding/elaboration and the proof of its recursion. It is not the program's W/C grant, and does not imply a host run fits memory or time.

The claimed theorem starts from a **checked finite written tree**, furnished with an explicit height witness. For that domain it should show the total reader returns the certified resolved expression: local references have the same unique scope binding positions, calls have the same definition indices, recursion follows the specified ordered traversal, shared primitive positions preserve the one-written-child/repeated-expression convention, and analysis arms use their written positions. Corresponding finite written patterns are covered by their own witness. The total wrapper can use this result only if its actual allowed bound covers that witness. This removes the old opaque partial-equation premise for the certified finite fragment, not every other assumption.

For a finite legitimate tree, a path depth bound by the number of distinct sites makes sense when each descent extends the seen path. But the proof must connect that bound to the actual fuel consumption: depth is not automatically a cumulative number of visits, particularly if a shared position is used twice. Likewise, the parser's bound needs a strict token-progress or other well-founded measure at each recursive step; nested patterns need proper-subpattern descent; pool paths need a proven acyclic graph and a path measure rather than an unsupported global visit guess. The proposed text says all such bounds must be proven sufficient, which is an essential condition. A total function with too little fuel can still refuse harmless well-formed inputs, so totality alone does not prove acceptance completeness.

## What remains open from file to run

To promote this to an unconditional statement about a user's file one additionally needs:
1. Exact bytes, their text decoding/tokenization and grammar parsing bound, with a correspondence from successful parse to the written tree and declared site/pool/pattern structure.
2. Correct construction of the checked finite-tree certificate, including declaration, scope, order, identity and graph assumptions; proof that every admitted document has the required certificate, not just that certified trees resolve as expected.
3. Sufficiency of each actual wrapper bound on that whole admitted document domain. A result conditional on a supplied height witness does not establish that the real wrapper's computed bound always fits it.
4. Correspondence of the resolved expression/pattern result and whole graph to the previous partial/runtime reader and the actual admitted start. Preserving recursive text/order is evidence of intended equivalence, not a proof of it.
5. A separate semantic bridge from the admitted resolved graph and input to the operational run and its results under the chosen schedule and allowance. Coherent rename of the whole document also needs its own theorem, not merely a fact about one certified expression.
6. A binding of the exact file, graph, input, schedule, edition/observer and execution artifact to the claimed run and record; installed/native correctness and record delivery are separate.

The new theorem is therefore meaningful even before those joins, because it turns part of a formerly opaque reader into a kernel-checkable certified correspondence. It does not yet prove every valid input file is read correctly or returns, nor every different representation corresponds, nor anything about an actual machine failing to finish. The distinction E4-only versus unchanged E3 is explicit and should remain.

Disposition: PASS for a clear conditional proof target and separation of premises. Full source-to-run correctness, old-reader equivalence, arbitrary coherent rename and full-domain parser/pool/wrapper bound sufficiency are unestablished by this statement alone. No independent kernel or evaluator check performed.
