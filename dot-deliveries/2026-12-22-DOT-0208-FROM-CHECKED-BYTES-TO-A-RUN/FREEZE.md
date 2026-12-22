# Frozen hand-over obligations (before source reading)

PROPOSED, a target assurance contract for the finite experiment, not an assertion about current implementation.

1. Receipt: immutable identity of received image bytes, format, source/edition/compiler identity, and receipt identity.
2. Resolution: exact approved input and image selected, with all identities preserved and any stale/missing/inconsistent input refused.
3. Verification: checked image identity, valid scope, and exact checking premise carried forward; a check of a pathname alone is not a proof of invariant contents.
4. Admission to launch: verified bytes and the actual loaded image tied by a stable object or an explicitly justified revalidation/lifetime invariant; launch context and arguments controlled.
5. Transport: selected start's exact bytes framed, complete transmission, response associated with that start and process, finite output and deadlines, distinct failure causes; partial capture accounted for.
6. Lifecycle: record launch failures, early termination, deadline expiry, failed read or write, excessive output, nonzero exit, and cleanup; finite resources held until complete capture, with no unaccounted process.
7. Judgment: distinguish valid output and comparison from incomplete/failing runs, carry actual image/input/capture identity, compare all required fields; no fabricated success or omission.
8. Ledger: exactly one final disposition or explicitly pending row per offered start, correct reason, stable source bindings. Independent reviewer must be able to reconstruct intended vs actual.
9. Limit: review ordinary lifecycle and evidence assumptions only. No adversarial substitutions or bypass construction, no live compiler, no actual launches, imports, native tests or private captures.

The abstract model will enumerate >=20 *benign* outcomes (normal and incomplete) and check one terminal disposition for each, complete records demanded before a successful conclusion, reason distinguishability, and cleanup accounting. This is an independent specification-oriented model, not actual implementation execution or a reproduction of a wrong-run mechanism. Any missing evidence in the listed sources is OPEN. Freeze done before opening technical inputs; source acquisition already verified by root.
