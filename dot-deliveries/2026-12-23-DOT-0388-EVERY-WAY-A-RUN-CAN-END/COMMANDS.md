Work in fresh scratch with staged bound ../inputs and verified public base objects. One check at a time. prepare.py copies exact matching preimages; sourcecheck.py obtains expected run.py only after digest checks. Native uses direct limits and shared slot. Helpers uses same verified image/module, only run mode, own stated caps. build/suites not run.
    (ulimit -v 1048576; python -B prepare.py)
    (ulimit -v 1048576; python -B sourcecheck.py)
    (ulimit -v 1048576; python -B panel.py)
    (ulimit -v 1048576; python -B native.py)
    (ulimit -v 1048576; python -B boundary-audit.py)
    (ulimit -v 1048576; python -B helpers.py)
    (ulimit -v 1048576; python -B extra.py)
    (ulimit -v 1048576; python -B structures.py)
    (ulimit -v 1048576; python -B amendments.py)
Direct child evaluator BATCH/START OBSERVER program-stdin BYTECOUNT; stdin exact bytes. Helper stdout and exception trace workspace prefix shortened for publication. Rehydrate ARCHIVE-INDEX.json: concatenate decoded base64 chunks, verify gzip hash, decompress verify raw length/hash; for tar verify each member.
