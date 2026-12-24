# Keep the run together
**PROPOSED.** For edition 3 and 4 start documents and their lines; no frozen line changes.
Every capture gets a new folder. Keep these four files together:
- start.json: exact start bytes supplied to the program.
- record.jsonl: exact standard output bytes caught by the launcher.
- stderr.txt: exact diagnostic bytes, if any.
- run.json: fingerprints (SHA-256 and byte counts), measured build file, observer, signed exit, timeout/input-delivery flags and observed ending.
The sheet is written last. No valid sheet means no complete capture to check.
The sheet names the measured executable file; script mode measures the script actually passed and its interpreter. Files measured before and after must agree.
The capture deadline includes draining the child pipes; on Linux the launched process group is isolated. Windows drain failure leaves no sheet; Windows is NOT RUN.
A new format, loom-run-2, separates the diagnostic and observed ending from the fingerprints. A negative exit preserves a signal's number on POSIX.
An accepted terminal form at exit 0 without stderr may be a result, cut, scheduled stop, unmatched failure or pre-entry report. None certifies the result.
A document refusal needs empty stdout, exit 2 and words reporting refusal on stderr. Unrecognized diagnostic or silent exit 2 remains incomplete.
A broken-off run, contradictory terminal, diagnostic at exit 0, malformed record or unscheduled compiled guard is incomplete, even if some bytes match on replay.
The beginner's Linux run command prints its new folder. Or capture directly:
```sh
python3 docs/start/run_sheet.py run my-run docs/start/first.json ordinary -- ../loom-linux/evaluator '{key}' '{observer}' program-stdin '{bytes}'
python3 docs/start/run_sheet.py check my-run
python3 docs/start/run_sheet.py check my-run -- ../loom-linux/evaluator '{key}' '{observer}' program-stdin '{bytes}'
```
On Windows use an exe or --script FILE before -- and the interpreter executable after --.
Each destination must be new; another run gets another folder. No existing generation is replaced.
What a check shows:
- The saved bytes agree with the sheet's fingerprints, and the line labels and grants were compared where present.
- A replay compares exact stdout, stderr and exit; it reports whether the measured build fingerprints differ.
- Matching an incomplete run is still incomplete. Diagnostics and terminal forms are observations, not independent admission or meaning checks.
The wrapper does not establish that a run took place, prove that the measured file was executed, or establish semantic correctness.
It does not capture a compiled offer/conversion or all libraries, environment and dependencies. A malicious same-user change-and-restoration is not ruled out.
A sheet can be forged or substituted. The person who sends a sheet and its trusted digest matters.
Keep the entire generation, not only record.jsonl. No claim about whose computer, when it ran or Windows testing is made by a sheet.
