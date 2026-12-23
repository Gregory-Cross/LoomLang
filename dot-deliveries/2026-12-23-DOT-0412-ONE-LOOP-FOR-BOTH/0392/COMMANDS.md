All checks on own scratch, serial under 1GiB address-space:
    (ulimit -v 1048576; python -B programs.py)
    (ulimit -v 1048576; python -B predictions.py)
    (ulimit -v 1048576; python -B run.py)
    (ulimit -v 1048576; python -B boundaries.py)
    (ulimit -v 1048576; python -B reader_check.py)
    (ulimit -v 1048576; python -B listing.py)
No compiler or native evaluator run for new forms. Program source AST frozen in programs/. Pretty listings independent output; retained model traces in archives. Reconstruct exact tar/JSONL archive chunks by base64 decode, concatenate, verify gzip hash, decompress and verify raw SHA/bytes; verify member hashes.
