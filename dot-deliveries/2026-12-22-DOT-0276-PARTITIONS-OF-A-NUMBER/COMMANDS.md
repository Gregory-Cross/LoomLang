# Executed checks

Author checks used Python 3.12.16, standard library only, capped to 1 GiB virtual memory and serialized with the shared work lock. No other language or code was installed or run. Reproduce inside a separate scratch copy of this packet (one command at a time, retaining the frozen source and hashes):

```sh
sha256sum -c FROZEN-CODE.sha256
(ulimit -v 1048576; python -B make_model.py) > RUN.log 2>&1
(ulimit -v 1048576; python -B crosscheck.py) > CROSSCHECK.log 2>&1
```

The first command checks the source/plan binding; second generates resolved trees, paper-model functions, two candidate start documents and exact aggregate ledgers; third independently checks prices per mathematical row/offset, paid and structural count formulas, candidate shape and the limited Franklin involution panel. The host lock serialized these checks with other author runs. The Python scripts are a bounded ordinary-value model; they neither import nor run any repository source, native program, actual E3 reader or installed evaluator. Memory bound from RUN.log/CROSSCHECK.log: RLIMIT_AS=(1073741824,1073741824). Frozen primary event caps 25M per arm/start, 120M overall. Capped outcomes would be reported, not changed into passes. Third convolution stops at n=420; added involution panel stops at weight 30. Input SHA verification used exact public blob bytes and final packaging rehashes.

The table and formulas in REPORT.md document predicted ordinary logical line counts (not physical bytes or installed stdout). A future independent reviewer runs candidate documents only after matching the descriptor and valid installed provenance. No native or installed command was attempted in this card.
