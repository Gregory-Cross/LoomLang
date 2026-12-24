Make the reference evaluator faster and let it need less memory

No record, price, name or exit changes. Two messages change, see 4. Eight
patches in one commit:

  1. A run of edition 3 keeps its last payment alone in memory, so a long loop
     needs no more room than a short one. New test: reference/ocaml/tests/kept.py.
  2. The text of a record is written in whole pieces between two escapes, and a
     number below 2^60 directly. The source gate knows the new functions.
  3. A site is found by its name in a table, not by a search through all sites.
  4. A misspelt profile and too many faults in the reserved roots are now named
     as such in the messages.
  5. The table of step 3 is a balanced tree, so no choice of names makes it slow.
  6. The kept test sees five more faults: a table that takes only 1,024 sites,
     choices that differ by capitals counted as one, a known profile called
     unknown, an account that keeps every tenth payment, and a missing site
     read as another one.
  7. It sees that last fault also when the nearest name before it is taken.
  8. contrib/evaluator-rust/compare knows the new message on the reserved roots,
     which it took for another kind of refusal.

The two images and the digests that follow from them are new.

Partial milestone, no acceptance claim.

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_0152VVeTArXPZQqJqYePn4Rx
