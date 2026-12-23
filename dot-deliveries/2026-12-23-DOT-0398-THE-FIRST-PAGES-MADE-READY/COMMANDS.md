All checks serial under 1GiB shell cap (ulimit -v 1048576). Run in a fresh copy of delivery with staged ../inputs and metadata-only public bare base path available.
    python -B basecheck.py
    python -B assemble.py
    python -B readme_join.py
    python -B polish.py
    python -B example_model.py
    python -B prior_record.py
    python -B helper-controls.py
    python -B links.py
    python -B numbers.py
    python -B reader_revisions.py
    python -B extra_model.py
    python -B joined.py
The exact printed record command ran in separate fresh LoomLang scratch path with known historical record, as described EXECUTION.md. No literal current clone/build/suites/browser claim. basecheck generates scratch base-tree-paths metadata; listing not included in deliverable because unrelated tree names not needed. Reader packet recorded before final refinements. Current output manifests final.
