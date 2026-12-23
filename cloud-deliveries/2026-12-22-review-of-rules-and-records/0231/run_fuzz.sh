#!/bin/bash
# four seeds of the comparison at once, results in fuzz.log; then the reader part against a planted model
cd "$(dirname "$0")"; W=${REVIEW_SCRATCH:-/tmp/claude-0/-home-user-LoomLang/08d9d66d-496a-5137-927f-223f6bd8c503/scratchpad}/work-0231; mkdir -p $W
for s in 11 12 13 14; do python3 -B fuzz.py $s 4000 > $W/f$s & done; wait
for s in 11 12 13 14; do echo "seed $s"; grep -avE '^  ' $W/f$s | cut -c1-900; done > fuzz.log
echo "--- planted: pages.read reports a repeated member one byte later" >> fuzz.log
sed 's/if k in out: pos -= 1; bad()/if k in out: bad()/' pages.py > $W/pages.py; cp common.py ways.py translate_quiet.py fuzz.py $W/
python3 -B $W/fuzz.py 11 3000 | grep -aE '^(documents|byte)' >> fuzz.log
