# Author replay commands

SOURCE: the packet's original scripts were run serially under a 1,024 MiB virtual-memory limit in a separate cloud workspace, Python 3.12.16 and Git 2.56.1. In a scratch copy of the packet, with INPUT_BINDINGS and the incoming public source blobs available as the source store described in the scripts, use:

```sh
ulimit -v 1048576
python -B model.py > FINAL.log 2>&1
python -B audit.py > AUDIT-FINAL.log 2>&1
python -B bound.py > BOUND6.log
```

The author used a shared serialization lock and a single check at a time. First and final model logs are retained; the first author syntax-parentheses correction occurred before model results. Final replay and independent catalogue comparison passed. No order-six mate search, actual compiler, installed E3, native or record-wire replay occurred.
