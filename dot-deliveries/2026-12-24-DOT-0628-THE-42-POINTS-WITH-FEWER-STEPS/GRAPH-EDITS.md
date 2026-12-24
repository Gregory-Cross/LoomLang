# Abstract clique-route theorem (author aid)
The source imports only Init from Lean 4.34.0, and does not refer to the source evaluator. The graph colours are independent applications of a predicate E; this proof works for either colour.

- clique_routes_iff: a distinct live list of size k forms a final clique exactly when it is in the supplied translated base catalogue and none of its base edges is removed, or it contains an added-colour edge whose residual vertices are common neighbours and pairwise joined.
- no_clique_iff_no_routes: absence of any live k-clique iff neither route produces one.
- residual_count: erasing two distinct members of a nodup k-list gives a nodup k−2-list with exactly residual membership.
- added_witness_assemble: conversely a residual k−2-clique in the common neighbourhood, disjoint from its two distinct live endpoints and with the added edge, gives a live final k-clique.
- not_killed_iff: a translate is unmarked exactly if no dead vertex or removed base edge occurs in it (membership-level bit-mark criterion).

The fixed orbit catalogue completeness and soundness are independent mathematical hypotheses and must be discharged by the finite catalogue proof. Final-edge symmetry is a hypothesis; actual graph or colour validity must be checked by the caller. The specific bit arithmetic implementing rotation, dead bits and changed-edge masks is not proved by this file. Nothing here is a raw Runs, source-value, tariff, graph-validation, or compiled-observer agreement theorem.

Executed Lean 4.34.0 (commit 293d5d0c0c3f3dded4688b3ccd6a33939ac5102b) in the shared locked cloud environment, 4 GiB virtual-memory cap, 100-second run timeout, 180-second lock wait, one Lean thread and 1024 KiB stack. Command, with the workshop root-relative Lean path:
`flock -w 180 <build.lock> bash -c 'ulimit -v 4194304; timeout 100 <lean> -j1 -s 1024 GraphEdits.lean'`
Early default-stack attempts could not create a thread, and importing Lean requested a missing optional private tactic olean. The final source uses Init and basic tactics plus omega; the final run succeeded, all five printed axiom dependencies among propext, Classical.choice, Quot.sound. No sorry or native_decide.
