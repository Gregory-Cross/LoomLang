# Commands and bounds

All paths below refer to the public repository or to files in this packet. The Git commit and input digests were verified before technical inspection. See `logs/00-input-verification.txt` for the complete traced commands and digests. From a fresh scratch root, the fetch and extraction were:

```sh
ulimit -v 1048576
pin=928720a550f0a51cc93b88a417163b16562f5a94
git init --quiet public
GIT_TERMINAL_PROMPT=0 git -C public -c credential.helper= fetch --depth=1 --no-tags https://github.com/Gregory-Cross/LoomLang.git "$pin"
test "$(git -C public rev-parse 'FETCH_HEAD^{commit}')" = "$pin"
# For each path and digest in INPUT_BINDINGS, make its local parent, then:
git -C public show "$pin:$repo_path" > "inputs/$repo_path"
test "$(sha256sum "inputs/$repo_path" | cut -d ' ' -f 1)" = "$expected"
```

From the delivery directory, the prediction, comparison and anchor checks were:

```sh
ulimit -v 1048576
python3 -B -I predict_layouts.py
python3 -B -I -m json.tool POSITIONS.json /dev/null
sha256sum predict_layouts.py PREDICTIONS.md FIXTURES.jsonl POSITIONS.json
awk '/^[a-f0-9]+  (predict_layouts.py|PREDICTIONS.md|FIXTURES.jsonl|POSITIONS.json)$/ {print}' logs/10-predictions.txt | sha256sum -c -
python3 -B -I check_layouts.py --reader-fixtures ../inputs/compiler/fixtures/reader/cases.jsonl --results CHECK_RESULTS.json
awk '/^[a-f0-9]+  (predict_layouts.py|PREDICTIONS.md|FIXTURES.jsonl|POSITIONS.json)$/ {print}' logs/10-predictions.txt | sha256sum -c -
sha256sum CHECK_RESULTS.json
python3 -B -I inspect_examples.py
```

To verify a sealed packet instead of rewriting it, run `python3 -B -I check_layouts.py` under the same ceiling. The optional `--reader-fixtures` is for static overlap inspection only; omitting it reports that check as NOT RUN. No compiler module, linked dependency, or original fixture is executed.

Python 3.12.16, Git 2.56.1, GNU Bash 5.2.37, GNU coreutils 9.7. Each executable check ran serially under `ulimit -v 1048576` (1 GiB virtual address space). Primary bounds: exact 125-layout domain, at most 128 ASCII bytes and 64 span records per layout excluding the separate EOF point. The checker also bounds the fixture and position files at 64 KiB and 512 KiB, static overlap table at 128 KiB and 128 rows, lexemes at 129 including EOF, and recursive expression depth at 8 (root depth 0). The largest observed source was 50 bytes and every row had 15 spans and 25 tokens including EOF. Two tiny, separate syntax-shape controls and two anchor rows were checked. Logs have UTC timestamps from `date -u`. No application of an unavailable tool is counted as a run.

After the final text files were in place, the manifests were generated and independently rehashed as a whole packet, in this order:

```sh
ulimit -v 1048576
python3 -B -I seal_packet.py --write
python3 -B -I seal_packet.py --verify
```

`INPUT_BINDINGS.json` contains only the pinned public files. `OUTPUT_BINDINGS.json`, written last, binds all files in the packet except itself, including the input manifest; its verification performs no file writes.
