# Commands and status
Executed: re-hash all paths in staged public-inputs.json against actual bytes; re-hash 24 A4 certificate starts and 32 constant/check starts against their model records; copy sealed peer checks/both.py, checks/on_linux.py and author's shim into scratch tools; freeze plan and harness. Git tree metadata count only: 9,326 entries, 116,781,281 bytes (not content retrieval or source use).

NOT RUN: all build and full source retrieval commands below. They are proposed for an owner-approved subsequent run, not permission to run now.

- Check all exact explicit input hashes as before and verify explicit owner authorization to extend public source rule. python -B delivery/stage-fast.py --owner-approved would verify public Git blob ID and derive SHA-256 for each permitted regular path at the named commit. Stage.py is slower same-design alternative. Apply eight patches in review order; record exact postimage hashes. Do not execute this step under current R4 absent explicit owner approval.
- Verify tools/both.py and tools/shim/{windows.h,io.h,shim.c} and tools/on_linux.py against their explicitly named sealed peer inputs, not private local paths.
- Set PATH to verified existing official OCaml toolchain; build locked evaluator using sealed peer checks/build.py source native-build --locked under shared heavy flock, AS 4GiB and timeout. Then actual reference/compiled tests with proposed run.py, under same lock, AS limit and child timeouts. Native command path and arguments must be confirmed against the now hash-bound stage; not an executed command.
- Execute kept test through reviewed Linux wrapper when full dependencies are bound; no weakened source tests. Repeat three selected completed comparison rows independently.
