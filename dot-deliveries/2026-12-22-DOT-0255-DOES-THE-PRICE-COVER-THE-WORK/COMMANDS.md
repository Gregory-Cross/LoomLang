# Replay of this desk audit

Only the files supplied by the card, acquired individually from the pinned public Git commit, were inspected. The audit operates from its own delivery directory and reads the card-specific input copies. It imports Python standard library only. No repository module, solver, native runtime or installed executable is run.

Commands used:
- date -u +'%Y-%m-%dT%H:%M:%S.%NZ' > START.utc (record of packet preparation start)
- sha256sum audit.py > PRE-RUN.sha256
- flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B audit.py' > LOG.txt
- Verify recorded pre-run script hash against its unchanged bytes; verify public input digests again and bind all output files SHA-256.
- date -u +'%Y-%m-%dT%H:%M:%S.%NZ' > END.utc

LOG.txt includes Python version and counts. The 1 GiB process virtual memory limit was enforced; serial check only. No generated executable, imported library from the repository, or input stress family. The loop index includes all lexical matching lines in the named runtime sources (including inactive branches and printer helper loops), and the report narrows its theorem to healthy selected E3 paths. It is not a compiler/control-flow execution trace. Arithmetic examples are independent small numerical desk controls for inequalities and exact combinatorial counts, not program evidence. The target's native ABI, installed behavior, exact total-machine quotient maxima, and lower-bound witnessing executable families were not run or established.
