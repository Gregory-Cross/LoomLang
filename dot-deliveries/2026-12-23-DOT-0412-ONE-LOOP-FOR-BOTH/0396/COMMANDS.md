Work in scratch with all exact bound inputs; e3_model.py copied from bound0392 evaluator.py. Each script one at a time under1GiB AS; model limits in source. All model comparisons, no native execution required or claimed.
    (ulimit -v 1048576; python -B programs.py)
    (ulimit -v 1048576; python -B predictions.py)
    (ulimit -v 1048576; python -B run.py)
    (ulimit -v 1048576; python -B -c 'import controls')
    (ulimit -v 1048576; python -B controls.py)
    (ulimit -v 1048576; python -B reader_check.py)
    (ulimit -v 1048576; python -B failure_check.py)
    (ulimit -v 1048576; python -B unify_check.py)
    (ulimit -v 1048576; python -B listing.py)
    (ulimit -v 1048576; python -B bounds.py)
Predictions before actual runs, read frozen ledger for later cut controls. Rehydrate archived traces from ARCHIVE-INDEX by concatenating decoded base64 chunks, verify gzip and raw hashes, decompress, verify tar member hashes.
