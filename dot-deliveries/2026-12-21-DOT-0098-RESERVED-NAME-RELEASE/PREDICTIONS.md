# Pre-run predictions for the E3 desk checker

Recorded at 2026-12-21T15:41:46Z before the first execution of the checker.

PROPOSED. Eight synthetic positive controls: HOST after a live reservation, direct cancel with a live reservation, null allocation, failed copy, lookup hit commit, successful transfer, early work stop, and HOST cleanup followed by lost program transport. The two live paths and the transport-loss variant should show a local disposal return; the other five should show none. The transport-loss case is positive only for a separately complete diagnostic capture, not execution success.

PROPOSED. Reject 14 altered traces: omitted disposal with intact before marker, second non-null disposal, transfer then local disposal, wrong reservation token, missing post marker, publication after discard, omitted key digit clear evidence, credited null-only call, omitted result digit clear evidence, non-null slot after return, wrong cleanup site, incomplete collector, wrong publication token and Boolean visit. Mutants derived from a positive are re-numbered so that missing semantic evidence cannot be rejected merely because of a gap.

INFERENCE. The legacy pre-markers alone cannot distinguish an omitted call from the corresponding real call. A post marker closes that observation gap only conditional on truthful instrumentation bound to the implementation. An unfaithful no-op helper with the same observations is indistinguishable by a trace checker alone. Neither this prediction nor the synthetic controls exercises the runtime.
