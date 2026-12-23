# Replay procedure
From standalone folder, verify R1-PLAN-FREEZE.sha256 and R1-RUNTIME-FREEZE.sha256. New model consumes bound local files; run in isolated copy under ulimit -v 1048576:
`timeout 240 python -B r1-identities.py plan`
Then verify raw R1-NATIVE-PLAN.sha256 against regenerated plan. Native requires prior source-bound Linux evaluator and shared lock named in r1-runtime.py; verify R1-BINARY-BINDINGS.json before running. Do not substitute current or unbound binaries.
`timeout 600 python -B r1-identities.py native`
No native mutated graph. Use restore-r1.py for exact compressed logs, preferably in a scratch copy.
