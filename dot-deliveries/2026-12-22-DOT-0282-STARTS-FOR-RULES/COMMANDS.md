# Replay

Use a new scratch copy of the packet with all 21 acquired source blobs in the adjacent inputs directory, reproduced at each full commit from INPUT_BINDINGS.json. Run only one check at a time; the author held a serialization lock across the command. Python 3.12.16 and Git 2.56.1. All files UTF-8; inputs SHA-256 checked before use, no other input.

```sh
ulimit -v 1048576
python -B generate.py
sha256sum FREEZE.md STARTS.jsonl START-INDEX.json generate.py model_a.py model_b.py check.py
python -B check.py > RUN.log 2>&1
sha256sum ANSWERS-01.jsonl ANSWER-INDEX.json RESULTS.json FAULTS.json
```

The two models compare every normalized line before writing the final answer bank. Check.py also validates exact bytes of the input blobs. Bounds: 100 starts, at most 128 initial W and 32 C each, 10,000 model tasks per run, 1 GiB virtual memory. No cap reached. Actual reference/compiler/native or physical fault runs NOT RUN.
