# Replay
Extract exact input and model details using ARCHIVE-INDEX.json: strip newlines from named base64 chunks, concatenate in order, decode, gunzip, verify original byte count/SHA. Details are a JSON keyed by relative trial folder/file, each value itself a base64 exact model-detail file. PANEL-V2 recovers original full panel JSON; PANEL-V1 recovers initial panel. Recreate the named file in scratch, never repository.
Run serially with 1 GiB address-space limit. For native E3 control hold the shared native slot, use the verified Linux regular evaluator SHA-256 c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. Do not confuse old E3 with proposed L:
    
    ulimit -v 1048576
    python3 -B compare.py PANEL-V2.json --exe /path/to/verified/evaluator --details fresh-details > fresh-run.jsonl
    python3 -B compare.py SUPPLEMENT.json --exe /path/to/verified/evaluator --details fresh-supp > fresh-supp.jsonl

Without --exe the symbolic arms and four threshold reruns still execute. Native checks remove L and use a3b-pair, ordinary observer, exact W/C from model. Expected old-E3 price/result match, not actual L. Replaying initial panel should reproduce six old-native refusals; preserve them. Exact stdout digests and byte counts are in RUN files; raw model detail streams are archived. Native raw bytes were not retained beyond digest/count. No changes to S model source, no Git or repo action required.
