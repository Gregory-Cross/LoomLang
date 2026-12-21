# DOT-0136 handoff

**PASS, bounded parser-only author evidence.** Exact public pin and 3/3 blob digests verified. Four scan-stop cases, four missing-flag prefixes, and six cumulative repairs matched the handwritten predictions (14/14); the serial model caught 10/10 deliberately separate faults. Sole parser `Ok`: `("-", "f", "0", "2")`, with both limit fields `"0"`. No program path was opened, and no compiler executable or report formatter ran.

Review inputs: `REPORT.md`, `FLAGS.json`, `ACTUAL.json`, the Python-only `check_flags.py`, and the clocked digest and execution logs. The default is taken from `DRIVER.md:13`; the implementation's inherited default is outside the pinned files. Build, installation, acceptance and external independent review remain unclaimed. The proposed independent reviewer was not contacted or routed; independence and availability would need verifying before such routing.

Lessons: A first diagnostic is insufficient to prove first-error collection stopped. Check the retained prefix and limits as well as the code; a limit-validation reorder can change just the facts.

New ideas: Use the two same-site flag cases to guard duplicate-versus-missing priority, and keep each zero projection as a separate negative control rather than making one broad falsy-value mutation.
