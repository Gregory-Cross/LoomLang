# Commands and replay

Source acquisition: in separate scratch q0210, parent initialized bare source.git; fetched only the named public commit with `git --git-dir=source.git -c credential.helper= -c core.hooksPath=/dev/null fetch --depth=1 --no-tags https://github.com/Gregory-Cross/LoomLang.git <pin>`, public exact commit then verified FETCH_HEAD. For every path in the sealed public list used `git --git-dir=source.git cat-file blob <pin>:<path>`, SHA-256 checked the resulting byte string, then staged named inputs only. This was acquisition, not build or execution. No read of source.git worktree or unlisted component. Git version and exact FETCH_HEAD below.

All source locators were read with `nl -ba <listed path>` and ranges using sed, grep and wc on only the 26 allowed text sources. FREEZE.md written before those reads; sha256sum checked in log.

Run from cloud q0210 scratch (absolute scratch lock local to this run; lock serializes across cards):
```sh
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B delivery/verify_inputs.py' > delivery/INPUT-VALIDATION.log
cd delivery
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B calculator.py' > CALCULATOR.json
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B calculator.py' | cmp - CALCULATOR.json
```

No user repository code was executed or imported. The lock and 1 GiB virtual address ceiling apply to independent Python checks. No native toolchain invocation. Counts: one arithmetic run, one deterministic byte-for-byte replay; 3 desk-path total comparisons, 6 arithmetic size regime rows with 18 ratio/size assertions, 3 tuple rows. 26 public input hashes checked. None reached a cap. Actual runtime controls NOT RUN. A transient cloud transport disconnect occurred before writing calculator.py; exact cloud resumed, outputs then created, and replay matched. No PC action from this worker.
