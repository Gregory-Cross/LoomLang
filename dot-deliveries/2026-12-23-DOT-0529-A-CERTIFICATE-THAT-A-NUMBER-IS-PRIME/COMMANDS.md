# Commands and standing

All steps use cloud Linux scratch (not Acer1, installed evaluator or Work task). Inputs were staged from the card's base, named E4 draft branch and named 0302/0521 delivery commits by parent; independently verified every direct and expanded SHA-256 before use. INPUT_BINDINGS.json lists 461 unique verified records (288 direct, 97 from 0302 OUTPUT and 76 from 0521 OUTPUT). Prior 0521 staged patched reference sources and binary verified against its bound BUILD-SOURCES/EXECUTABLE hashes; no fresh build on this card. Linux prior build commands/changes and current versions in SOURCE-VERIFICATION.txt. Second evaluator is the bound 0521 revised JS code, not new host arithmetic.

Run from scratch root, with one shared slot for evaluator purchases and 4 GiB per process:
```sh
python -B q0529/delivery/freeze-corpus.py | sha256sum
sha256sum q0529/delivery/CORPUS.jsonl
python -B q0529/delivery/model-coverage.py
python -B q0529/delivery/price-model.py
M=$(echo q0529/inputs/dot-deliveries/*0521*/model-revised/blind.mjs)
ulimit -v 4194304
timeout 2700s python -B q0529/delivery/run-panel.py --model "$M" \
 --reference q0521/build-ref/evaluator \
 --groups mutant,mutant-control,wrong,edge,large,carmichael,prime,composite \
 --time 30 --large-time 180 --lock-time 90
python -B q0529/delivery/summarize.py
```

V1 original command prior to resume was identical minus --large-time/--lock-time, used run-panel-v1.py. V1 used json.loads on every line; first six completed records persisted. Own interrupted process group was stopped, no other processes stopped. V2 uses nonblocking lock retry (90s) and records per-pair elapsed time and exact same digest/price, 30s per ordinary evaluator or 180s for large. If slot is busy, exit 75 without adding a row; resume appends only absent starts. Each attempted start serializes exact same bytes to reference program-stdin and a single persistent second evaluator worker based on 0521's verified model API. It hashes every line including LF; no raw event stream retained. Exact observers here are not purchased: ordinary only. Exit and projection classification separate from model/reference byte comparison.

Supplemental model-coverage.py reuses independent reader's paper-model AST interpretation, author-run over whole frozen suite; not a fresh evaluator or automatic theorem checker. The independent reader's own original script and separate report are in reader/. To reproduce original probe from scratch card root run `python -B q0529/reader_model.py`; model-coverage.py supplies equivalent file location for delivery-only copy.

Supplementary author full-price recurrence: `ulimit -v 4194304; timeout 60s python -B q0529/delivery/full-price-model.py`. This is an unfuelled direct AST tariff calculation on all 2,108 starts, not the second evaluator. V3 preserves V2 parser except guards on truncated final JSON lines at a timeout; v1/v2 scripts retained, and V3 uses the same frozen order and caps.

Final resumed shell: bash q0529/delivery/resume-budget.sh (45-minute total cap from START.utc). Final audit: python -B q0529/delivery/audit-ledger.py; final report and binding: python -B q0529/delivery/seal-report.py after the run stops and logs are stable.
