Rehash all staged inputs per INPUT_BINDINGS.json. Run taxonomy.py BOUND_PEER_RULES_OWN_PATH, make-table.py, and stage.py from card scratch (create prepare/staged directory first). Stage verifies 18 raw/staged locks, compare source bytes with exact prior regular build and executable hash per IMAGE-REUSE.md. No new OCaml build. 
(ulimit -v 1048576; timeout 30 python -B generate.py BOUND_0402_DIR) > documents.jsonl
Panel invocation (under shared flock; each batch one process) with docs, exact prior regular image, isolated exact writer module directory, shared lock, output path, start/stop indices. e.g. (ulimit -v 1048576; timeout 240 python -B panel.py documents.jsonl EVALUATOR WRITER LOCK results-0000.jsonl 0 200).
Each evaluator child 1GiB AS,2MiB stdout/stderr file limit,5s; no parallel within batch. Writer edition() assumed fixed test-only pin; no compiler build or image run. 
(ulimit -v 1048576; timeout 120 python -B compare.py RUN_DIR BOUND_0402_DIR) > comparison.log
Archive results and documents losslessly in chunks, see archive.py. 
