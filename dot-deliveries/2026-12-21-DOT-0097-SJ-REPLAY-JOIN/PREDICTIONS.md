# Predictions (written before suite)

UTC: 2026-12-21T15:41:02Z

PROPOSED: A keyed join should emit 16 distinct expectation obligations (8 per
mode), all compiled NOT RUN. Reordering the keyed controls, reach rows and
receipt map consistently should preserve the same 16 output rows in the
original KEYS source order. The single faults in FIXTURES.json should fail at
their declared first relations. A missing reach point must fail despite the
empty edge list. A count-preserving duplicate must fail despite still having
16 control rows, and reversing SJ4's O9 list must fail with identical members.

INFERENCE (pre-run): SJ4's first bounded stop and O9 cleanup history should
not be reconstructible from a jump count, and raw reference purchase hashes
must not be confused with the expected-stream labels for SJ4.
