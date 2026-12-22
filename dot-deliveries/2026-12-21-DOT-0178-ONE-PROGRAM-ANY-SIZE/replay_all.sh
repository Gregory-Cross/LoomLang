#!/bin/bash
set -euo pipefail
# Run only in a separate writable directory holding the approved packet copy.
ulimit -v 1048576
printf 'Memory limit KiB: '; ulimit -v
date -u +%FT%TZ
python -B --version
set -x
python -B measure_ht.py --t 4 6 --out PANEL-46.json
python -B measure_ht.py --t 8 --arms clock --out PANEL-8-clock.json
python -B measure_ht.py --t 8 --arms index --out PANEL-8-index.json
python -B measure_ht.py --t 8 --arms scan --out PANEL-8-scan.json
python -B assemble.py --parts PANEL-46.json PANEL-8-clock.json PANEL-8-index.json PANEL-8-scan.json --out PANEL.json --tables TABLES.md
python -B verify_ht.py PANEL.json --out VALUE-CHECKS.json
python -B build_ht.py --measure PANEL.json --out generated
for n in 4 6 8; do cmp "programs/H$n.json" "generated/H$n.json"; done
python -B mutants_ht.py
python -B rank_alternatives.py PANEL.json --out RANK-ALTERNATIVES.json
python -B summarize_rank.py
set +x
date -u +%FT%TZ
