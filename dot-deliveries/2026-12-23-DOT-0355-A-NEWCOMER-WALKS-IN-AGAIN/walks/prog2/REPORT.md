# Simulated newcomer programmer, round 2
All requested stages completed without a hint, failed launch, wrong prediction, or unexplained stop. This is one simulated newcomer, not a human usability trial.

## Pages read, chronological
1. README.md (New here? Linux; status and source-syntax distinction).
2. LINUX-QUICKSTART.md (followed Linux route, not Windows instructions).
3. linux-quickstart.py (read before executing it).
4. B2-T03.json and START-E3.json (read fixture and template).
5. SHEET.md (read exact syntax and charges; used aliases with two separate local sites).
6. QUICK-ERRORS.md (consulted before own launch).

## Commands and measured stages
PATH=<WORKSPACE>/loom-workshop-r5/prefix/bin:$PATH; versions in versions.log: git 2.56.1, OCaml 4.14.1, GCC 14.2.0, Python 3.12.16.
Copied the linked helper and JSON fixtures locally. 
```sh
git clone https://github.com/Gregory-Cross/LoomLang LoomLang
git -C LoomLang checkout --detach 3240bc189346a71dad3962dae1191fb6033a4ff8
flock <WORKSPACE>/loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux build
flock <WORKSPACE>/loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux one
```
Clone 7.551s, checkout command 0.3s including printing the helper; build 3.409s; first helper run 3.955s. Helper returned B2/T03: result 5 with empty public actions and state. Clone pin succeeded; helper raw/staged checks passed. Times include lock waits for native commands.

Each following command was executed via flock on the same lock with bash -c, ulimit -v 1048576, ulimit -f 7813, timeout 12s. Predictions were written before every launch (predictions.txt).
```sh
./loom-linux/evaluator B2/T03 linked-exact program-stdin "$(wc -c < B2-T03.json)" < B2-T03.json > first.jsonl
cp B2-T03.json changed.json
# Python json edit: pool.v0=7, start=T03-changed, context.admission_map=i1=nat:7; compact JSON and LF.
./loom-linux/evaluator B2/T03-changed linked-exact program-stdin "$(wc -c < changed.json)" < changed.json > changed.jsonl
# From START-E3.json, create own.json as described below; change start and grants for refusal.json.
./loom-linux/evaluator E3/OwnTupleLength linked-exact program-stdin "$(wc -c < own.json)" < own.json > own.jsonl
./loom-linux/evaluator E3/OwnRefusal linked-exact program-stdin "$(wc -c < refusal.json)" < refusal.json > refusal.jsonl
./loom-linux/evaluator E3/SheetLocal linked-exact program-stdin "$(wc -c < START-E3.json)" < START-E3.json > starter.jsonl
```
First 2.530s, changed 2.858s, own 1.220s, refusal 1.755s, starter 1.765s. All emitted projection; no diagnostics. B2 first and edit both spent 2/0, selected 1/0 and available 0/0, returning 5 and 7 respectively. Starter returned 0, spent 2/0, selected 1/0, available 0/0.

Own E3 program: n0 length(n1); n1 tuple(n2,n3); n2 and n3 each local d.p (zero). Prediction recorded in advance: entry 1/0; local 1/0 twice; tuple two zero positions s=2,j=2 costs 5/3; length two costs 3/2; total 11/5, grant 11/5, expected 2. Observed exact event sequence, committed pairs (1,0),(2,0),(3,0),(8,3),(11,5), return 2 with selected debit (3,2), available (0,0). No correction.

Refusal: change W to 1 and C to 0. Expected work refusal at first local n2 after paid entry, no later child or tuple/length reached; deficit (1,0), paid prefix (1,0), selected length never committed, debit (0,0), final availability (0,0). Actual event list entry/paid and local/unpaid; all predictions observed; output stop axis work, no result.

No full-suite comparison was attempted (not part of assigned first-use goals). Minor didactic note: first B2 fixture and changed result are intentionally just a local return, so the SHEET.md one-page tuple+length test is useful to show an actual computation. The hand calculation worked directly from the one-page guide and the distinct-site alias restriction.

## Three sentences
These runs establish that this Linux teaching build at the specified source pin produced the observed result, resource debit, and work-stop records for these exact documents. They do not prove evaluator correctness or compiler/reference agreement for arbitrary starts. The helper is not the pinned Windows build, and the caller labels do not establish independently verified descriptors or source-to-graph correspondence.
