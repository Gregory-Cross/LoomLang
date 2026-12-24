# Commands for the completed bounded data analysis

Stage only exact public input paths and files at the full commits recorded in INPUT_BINDINGS shards. The author's first pass checked all 1,363 input rows (1,266 direct, 97 explicit 0302 manifest members), then wrote the forecast before inspecting the historical measurements. The completed replay parses only the two published aggregate tables:

```
(ulimit -v 1048576; timeout 30s python -B historical.py \
    INPUTS/cloud-deliveries/2026-12-24-compiler-hour/MEASURED.md \
    INPUT_BINDINGS.json) > historical-replay.json
cmp historical-replay.json HISTORICAL.json
```

Linux by Dot, Python3.12.16, 1 GiB virtual limit, 30-second timeout; actual replay <1 s, exit0, byte comparison identical. The non-heavy data pass did not launch any compiler or evaluator. There is no new native timing series. Do not confuse a computed division of historical medians with a newly sampled function profile.

Historical timing collection, per-function profile, five programs/two sizes, patch implementation and five-repeat byte-by-byte comparison of altered runtime with 200 set starts: NOT RUN. Exact missing provenance enumerated in INPUT-AUDIT. The proposed future high-level preservation obligations are not source changes or runnable runtime patches.
