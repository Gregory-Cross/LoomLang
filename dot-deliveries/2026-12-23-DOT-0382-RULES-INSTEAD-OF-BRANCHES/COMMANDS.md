Run in delivery with bound staged ../inputs and source-verified prior reference workshop image. All serial checks under 1GiB. Recreate exact archives using ARCHIVE-INDEX.json: concatenate base64-decoded chunks, verify gzip hash, decompress, verify raw hash, or extract tar after checking every member. Input binding JSON compacted without changing entries. Model logs with workspace prefix redacted for publication. Native capture hashes and counts remain original. 

    (ulimit -v 1048576; python -B sourcecheck.py)
    (ulimit -v 1048576; python -B rewrite.py)
    (ulimit -v 1048576; python -B corners.py)
    (ulimit -v 1048576; python -B compare.py)
    (ulimit -v 1048576; python -B checkers.py)
    (ulimit -v 1048576; python -B extra.py)
    (ulimit -v 1048576; python -B native.py)
    (ulimit -v 1048576; python -B tuple_corners.py)
    (ulimit -v 1048576; python -B selections.py)

Run each command independently, no concurrent check. Native.py uses shared slot and child limits, exact argv reference image BATCH/START ordinary program-stdin BYTECOUNT; UTF8 canonical input. R0 captures preserve original errors, R1 fixes documented and final sources supplied. Independent reader script uses its own scratch directory (see root hand notes), no reproduction through compiler.
