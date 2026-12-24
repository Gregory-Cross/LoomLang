# Run a complete start without storing the long stream
After building the reference executable, on Linux:
```sh
python3 -B stream-loop.py /path/to/evaluator sum-4.json
```
It sends the unchanged start bytes, uses a 45s time limit and 4 GiB address-space limit, and prints a stream digest, byte and line counts, public result and last aggregate paid pair. A limit is a failure to finish, never a result. In a shared research worktree, acquire the shared build slot before running (release immediately afterwards). For short runs use the reference quickstart instead.
For the direct command, if your start's batch and start are long/sum4:
```sh
bytes=$(wc -c < sum-4.json)
evaluator long/sum4 ordinary program-stdin "$bytes" < sum-4.json
```
Change both identifiers in the command to match the file. Exit zero is not enough; check the terminal public projection.
Use a pipe instead of the unstreamed shelf runner for records exceeding its source-documented 64 MiB stdout cap.

## Commands for the table
Run these from docs/start with the reference evaluator executable as EVAL; the tool hashes the record and shows the public result and aggregate paid pair.

```sh
python3 -B stream-loop.py "$EVAL" long-loop-starts/sum-10.json
python3 -B stream-loop.py "$EVAL" long-loop-starts/sum-2000.json
python3 -B stream-loop.py "$EVAL" long-loop-starts/equal-10.json
python3 -B stream-loop.py "$EVAL" long-loop-starts/equal-2000.json
python3 -B stream-loop.py "$EVAL" long-loop-starts/last-diff-10.json
```
