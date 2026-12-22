# Commands actually used

Scope: read-only six sealed public inputs in q0246/inputs; writes to q0246/delivery only. No repository source editing, native compile or native execution.

1. Read the six verified public files with line-numbered text output; recheck SHA-256 using Python hashlib as in INPUT_BINDINGS.json. Six matches.
2. Write FREEZE.md, mul_candidate.c.txt, desk.py before value run, then record their SHA-256 in PRE-RUN.sha256 with `sha256sum FREEZE.md mul_candidate.c.txt desk.py`.
3. From delivery directory, acquire queue-check lock and execute one standard-library Python process with virtual-memory cap:

    flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B desk.py' > DESK.json

Exit status: 0. DESK.json is the complete stdout result; no native executable. Every length-pair statistic is present in random_by_length_pair. A separate reporting-only Python read printed summary groups.
4. Read PRE-RUN.sha256 and output digests when making final manifests; output binding written last.

Post-run annotation: inserted five block comments in mul_annotated.c.txt, then used Python re.sub to remove only the five named blocks (Init invariant, Outer invariant, Inner invariant, This destination remains zero, Trim invariant) and asserted equality with the original frozen text. The original remains bound by PRE-RUN.sha256. No rerun, model or code-token change.
