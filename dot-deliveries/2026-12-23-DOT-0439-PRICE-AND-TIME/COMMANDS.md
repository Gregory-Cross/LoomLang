# Reproduction commands
Run only in an isolated Linux scratch directory. Verify the 470 normalized public path, commit, byte count and SHA entries against INPUT_BINDINGS.json first. Raw card source is https://github.com/Gregory-Cross/LoomLang at 93fdc265e41a1e910689d3c11165d84f41b45463; earlier Dot packets are named by branch/full commit in the same manifest. No new download or unbound source needed. Reconstruct exact regular stage using the bound 0426 stage.py and the card's `reference/ocaml` hierarchy; compare STAGED.json before any build. Existing 0426 binary SHA-256 d5311621ce357ab00906952e09e0c74a45af2f622b37c701302774ba687881f9 (regular, OCaml 4.14.1, GCC14.2) matches the original bound BUILD.log, which also gives the build command. This card reused that exact prebuilt binary rather than rebuilding. No changed source relative to its regular staging. 
```sh
python -B delivery/UNPACK-STARTS.py
# replay primary freeze hashes after unpack
sha256sum -c delivery/PANEL-FREEZE.sha256
sed -e "s@delivery/READER-FREEZE.md@delivery/READER-FREEZE-R0.md@" -e "s@delivery/reader-panel.py@delivery/reader-panel-r0.py@" delivery/READER-FREEZE.sha256 | sha256sum -c -
sha256sum -c delivery/READER-FREEZE-R1.sha256
# create one merged directory (not overwriting the published frozen originals)
mkdir -p retry-starts
cp delivery/STARTS/*.json delivery/READER-STARTS-R1/*.json retry-starts/
cp delivery/RETRY-INDEX.json retry-starts/index.json
# exact source bound binary and shared lock location supplied by reproducer
(ulimit -v 4194304; timeout 200 python -B delivery/measure.py ./evaluator ./build.lock retry-starts R2-RUNS.jsonl) > R2-RUNS.log 2>&1
```
The harness verifies the binary SHA and all start hashes, acquires flock for each child and releases between cases; lock time excluded from child wall measure but included in 180s panel allowance. Child virtual memory 4GiB, timeout 8s, 32MiB stdout cap, stderr first 2KiB retained; whole harness capped 4GiB and wall 200s. Raw stdout streamed, counted and SHA-256 hashed, then discarded; ledger parse tallies are not an independent semantic oracle. Negative results, malformed lines, incomplete outputs and killed processes are not COMPLETE. Starts archived in two base64/gzip text shards; unpack validates each before exposing its bytes. Each actual R2 row contains exact raw input SHA and stdout hash. Historical ratios from bound 0426 logs, not reruns here.

Final subset: after R2's bounded lock wait gave zero rows, FINAL-INDEX.json selects 56 unchanged documents and FINAL-FREEZE.md records the order before any new run. Copy exactly each indexed name from retry-starts into final-starts; use the same measure.py with final-starts and R3-RUNS.jsonl. R3-START.utc / R3-END.utc / R3-EXIT.txt bind actual launch/termination. Check FINAL-FREEZE.sha256 and RETRY-FREEZE.sha256 from the packet's parent. A blank run log and normal panel exit after 180s lock-inclusive waiting does not establish an evaluator invocation.
