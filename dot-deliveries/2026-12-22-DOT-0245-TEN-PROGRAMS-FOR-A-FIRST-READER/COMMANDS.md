# Replay

At delivery directory:
```sh
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B model.py'
```
This invokes newly authored stdlib-only Python, with 1 GiB virtual-memory ceiling and queue check lock. It does not invoke any input source script, reader, evaluator, compiler, build, or actual image. The Python model has separate bounded event and invocation checks. For portable replay in a private scratch directory, use an exclusive local lock and the equivalent memory cap, with Python 3.

The separate audit of the tutorial's reported sample pairs and model prefix ledgers was run next:

```sh
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B audit_tutorial.py'
```

Its parity and common-divisor controls are independent of the model's result calculation, but the audit consumes the model's normalized trace, not an independent runtime trace. See AUDIT.log.
