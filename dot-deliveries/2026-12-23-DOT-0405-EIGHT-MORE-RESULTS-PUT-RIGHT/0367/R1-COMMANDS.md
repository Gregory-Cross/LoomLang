# Replay procedure
From standalone folder, original hash-bound archive restoration instructions remain in REPLAY.md. Verify R1-PLAN-FREEZE.sha256 and R1-RUNTIME-FREEZE.sha256. The new model consumes only local bound files; run in an isolated copy under ulimit -v 1048576:
`timeout 240 python -B r1-homology.py plan`
Then verify raw R1-NATIVE-PLAN.sha256 against regenerated plan. For native, the Linux prior evaluator and shared lock named by r1-runtime.py must be staged and verified against R1-BINARY-BINDINGS.json first. Do not substitute current or unbound binaries.
`timeout 600 python -B r1-homology.py native`
No native mutation of programs. Use restore-r1.py for exact compressed logs, preferably in a scratch copy.
