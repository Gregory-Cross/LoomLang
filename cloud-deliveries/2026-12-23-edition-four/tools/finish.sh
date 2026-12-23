#!/bin/bash
# finish.sh SET RUN README TEST : puts the runner and the page beside the data and writes the digests
set -e; cp "$2" "$1/run.py"; cp "$3" "$1/README.md"; cp "$4" "$1/run_test.py"; cd "$1"; sha256sum KEYS.tsv README.md SET.tsv expected.tsv records.jsonl.xz run.py run_test.py starts.jsonl > SHA256SUMS
