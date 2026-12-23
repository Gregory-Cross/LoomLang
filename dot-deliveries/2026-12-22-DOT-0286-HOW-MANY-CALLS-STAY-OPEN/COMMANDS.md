# Reproduction

Read only the exact public source blobs named in INPUT_BINDINGS.json. Rehash each staged blob at its recorded commit before using it. In the delivery scratch copy with ../inputs available, one check at a time:
```sh
ulimit -v 1048576
python -B run.py > RUN.log 2>&1
python -B audit.py > AUDIT.log
```
Author used a shared serialization lock with a 1,024 MiB virtual-memory cap; all operations were small ordinary desk model checks, no repository execution or native runs. run.py and audit.py reproduce the finite results; no unlisted source files read.
