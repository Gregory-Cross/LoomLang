Linux by Dot. Verify 385 card-bound SHA/length inputs; no unbound files. From q0534 scratch working folder:
- Independently read PAGE.md, seal GUESSES.md before other source. Model/adapt.py applies exact source replacements to copies of bound 0521 model-revised/blind.mjs and admission.mjs; integer.mjs handwritten. MODEL-FREEZE.sha256 binds completed files before author READMEs/patch. 
- Dry-run patch -d buildtree -p1 --dry-run < bound 11-integers.patch after copying exact bound reference raw source into buildtree; failed, no apply. 
- Under ulimit -v 4194304 and flock ../loom-workshop-r5/build.lock:
  bash -c 'set -o pipefail; timeout 240 python -B model/generate.py | timeout 240 node --max-old-space-size=2048 model/check.mjs'
  timeout 60 python -B delivery/laws_prices.py
  timeout 30 python -B delivery/check-widths.py
  python -B model/extra.py >model/EXTRA-STARTS.jsonl
  timeout 30 node --max-old-space-size=1024 model/extra.mjs <model/EXTRA-STARTS.jsonl
  bash -c 'set -o pipefail; python -B model/phase-input.py | timeout 90 node --max-old-space-size=1024 model/check-phases.mjs'
All loops sequential heavy-slot; output summaries only. Package model sources in delivery/model for replay (copy them into q0534/model, not over evidence).
