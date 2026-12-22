#!/usr/bin/env bash
set -euo pipefail
ulimit -v 1048576
prior=${1:?supply sealed 0178 delivery directory}
new=${2:?supply new 0185 delivery directory}
export LC_ALL=C
printf '%s\n' 'Independent t=8 replay, exact authored JSON and three derived purchase grants. No author script executed.'
date -u +%FT%TZ
python -B --version
for p in "$new"/{programs,compact}/H{4,6,8}.json; do
  test -s "$p"
done
cmp "$new/programs/H4.json" "$prior/programs/H4.json"
cmp "$new/programs/H6.json" "$prior/programs/H6.json"
printf '%s\n' 'Exact archival/readable H4/H6 bytes identical.'
sha256sum replay_cards.py audit_candidate.py audit_probes.py "$new/PROFILE.md" "$new"/{programs,compact}/H{4,6,8}.json
sha256sum "$new"/allowance-cuts/H8-{W,C}-short.json
printf '%s\n' '$ python -B audit_candidate.py [readable] [compact] [profile] --bound-shorts [cuts]'
if test -s EARLY.jsonl && test "$(wc -l < EARLY.jsonl)" -eq 4; then
    python -B audit_candidate.py "$new/programs/H8.json" "$new/compact/H8.json" "$new/PROFILE.md" --bound-shorts "$new/allowance-cuts" --bind-only > CANDIDATE-BOUND.jsonl
    cmp <(head -n 1 EARLY.jsonl) <(head -n 1 CANDIDATE-BOUND.jsonl)
    cat CANDIDATE-BOUND.jsonl <(tail -n +2 EARLY.jsonl) > CANDIDATE.jsonl
else
    python -B audit_candidate.py "$new/programs/H8.json" "$new/compact/H8.json" "$new/PROFILE.md" --bound-shorts "$new/allowance-cuts" > CANDIDATE.jsonl
fi
printf '%s\n' '$ python -B audit_probes.py [fault-fixtures]'
python -B audit_probes.py "$new/fault-fixtures" > PROBES.jsonl
sha256sum CANDIDATE.jsonl PROBES.jsonl
date -u +%FT%TZ
