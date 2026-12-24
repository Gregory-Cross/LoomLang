# E4 author source helper

SOURCE: all 685 staged inputs matched byte count and SHA-256. Patch 1's six OCaml-path sections were applied to a scratch copy only; unchanged non-OCaml paths not needed. The regular staging procedure from that exact patched runner produced 18/18 raw matching sources and 18/18 matching regular outputs. Each output was byte-identical to the earlier Linux evaluator's build inputs; the reused image's SHA-256 is 72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8. SOURCE-CHECK.json carries both complete source hash lists. No new compiler build is claimed.

PROPOSED program: generate.py writes program.json, one E4 program accepting the five-tuple (n,D,P,W,K). Structural checks validate lengths, natural exponents, strictly increasing lex order, nonzero canonical coefficient pairs, positive weights and positive D. It checks membership of every P exponent and every ordered square-term-pair exponent sum in K. The target coefficient comes from its unique P row or 0; the positive and negative parts from all square products are accumulated separately. The samePair comparison uses equal cross sums, never truncated signed subtraction. Every K entry compares the target to the weighted expansion; no issue if K has extra zero entries. No runtime formation of rational coefficients; D is a common positive denominator in the question. The proof and program share the schema; the checker does not discover squares. Only the typed mathematical schema is claimed: wrong value species can return a non-truth result or a typed evaluator error, neither of which is a yes. Negative weight is not representable by a natural field. Zero weight is a well-typed refused input.

The original 15 mathematical fixtures were frozen before running; generate.py and fixtures.py create the compact program and exact starts in a fresh temporary directory named in workpath (not distributed). FORECAST.json SHA-256 80a0097ea30ae890ce24834c5ba3252fa625d809814fbdd176e014e09d7f4e0a. The published supplements are encoded from the lead's transcription by published.py; independent exact integer expansion checks target rows before each start is made. FORECAST-PUBLISHED.json SHA-256 c7c3a6dac1a97299b15a7d9818b3f0e0a588e538a403d7f9e2e2754866fadb83; target is not read from evaluator outcome. Printed costs are aggregate paid reference units, not physical time predictions or proof of full allowance.

Commands (relative paths from the working root; set `T` to a fresh temporary directory, `PRIOR` to the verified prior evaluator build directory; make/source work directory before running):
```sh
python -B source-helper/verify-source.py . "$T/verified" "$PRIOR"
printf '%s\n' "$T" > source-helper/workpath
python -B source-helper/generate.py
python -B source-helper/fixtures.py
python -B source-helper/published.py
flock -w 180 "$LOCK" python -B source-helper/run.py "$PRIOR/evaluator" "$T/starts" results.jsonl
STREAM_MIB=1024 TIME_S=60 flock -w 180 "$LOCK" python -B source-helper/run.py "$PRIOR/evaluator" "$T/starts" results-supplement.jsonl five-var-variance
FORECAST_PATH=source-helper/FORECAST-PUBLISHED.json STREAM_MIB=1024 TIME_S=60 flock -w 180 "$LOCK" python -B source-helper/run.py "$PRIOR/evaluator" "$T/starts" results-published.jsonl
```
Omit names to run every row in the chosen forecast. Original run used run-original.py; current run.py defaults to same 4 GiB memory, 30 second elapsed, and 256 MiB stream cap, and supports explicit separately recorded larger host caps. Every process sequential; a cap hit is incomplete, never a mathematical answer. No raw records retained. The output is public answer, total paid logical pair, host time, exit/cap status, stream size/digest and input digest; incomplete paid prefix is not a full price.

NOT RUN: native/compiler/Windows, theorem covering file-to-runtime, whole class of nonnegative polynomials, or arbitrary ill-typed document handling.
