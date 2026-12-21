# Reproduction and bounds

The commands below are the author's public read and bounded Python checks. `INPUT-CHECK-LOG.txt`, `PREDICTIONS-LOG.txt`, and `MODEL-RUN-LOG.txt` carry command-clock UTC timestamps. The final regenerated `ORDER.json` supersedes the first evidence encoding (same fixed fixtures/predictions and verdicts; explicit per-fixture site counts were added before the final replay).

## Public inputs

From the card's scratch root only, create a separate clone without checkout and bind the pinned public inputs byte for byte. No repository code, hooks from the checkout, or imported source are needed by the model. Only the three paths below are read for the card. Tool versions captured by the author: `git version 2.56.1`, `Python 3.12.16`; Linux `6.18.64` on `x86_64`.

```bash
set -euo pipefail
pin=928720a550f0a51cc93b88a417163b16562f5a94
GIT_TERMINAL_PROMPT=0 git clone --quiet --no-checkout --filter=blob:none --depth=1 \
  https://github.com/Gregory-Cross/LoomLang.git public-LoomLang
GIT_TERMINAL_PROMPT=0 git -C public-LoomLang fetch --quiet --depth=1 origin "$pin"
git -C public-LoomLang rev-parse FETCH_HEAD
test "$(git -C public-LoomLang rev-parse FETCH_HEAD)" = "$pin"
mkdir -p public-inputs/compiler/m2/machine public-inputs/compiler/m2/frozen/A1/batch-A/starts
for file in compiler/m2/OPEN-ITEM.md compiler/m2/machine/a1_emit.py compiler/m2/frozen/A1/batch-A/starts/AG01.json; do
  GIT_TERMINAL_PROMPT=0 git -C public-LoomLang show "$pin:$file" > "public-inputs/$file"
done
(cd public-inputs; sha256sum -c <<'SUM'
6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a  compiler/m2/OPEN-ITEM.md
1ccec24e65d4abb0526a8de397d1f929039580eca2f97acc455660460418b4c1  compiler/m2/machine/a1_emit.py
8555d1a8b7bf5e742f7666ff33a6eb8c36bbce06b113486d2c067b84c6150393  compiler/m2/frozen/A1/batch-A/starts/AG01.json
SUM
)
```

Direct source excerpts were inspected with `nl -ba` and `sed -n` in the three extracted files only. Git is used for raw commit objects; scratch extraction preserves byte endings.

## Deterministic author-model commands

From the delivery directory, run these **serially**. `--verify` is read-only and compares the entire regeneration with `ORDER.json`. `--write` is the author regeneration command, not needed to inspect the sealed packet. The last command works with just the packet, with public rebind expressly NOT RUN in that invocation.

```bash
(ulimit -v 1048576; timeout 30s python3 -B check_order.py --write --inputs ../../public-inputs)
(ulimit -v 1048576; timeout 30s python3 -B check_order.py --verify --inputs ../../public-inputs)
(ulimit -v 1048576; timeout 30s python3 -B check_order.py --verify)
```

Each model command has a 1 GiB address-space ceiling (shell and script) and a 30 s wall limit; Python’s standard library alone is used and `-B` avoids bytecode cache files. The code caps total fixture IDs at 32 and any fixture graph at seven written sites, caps traversal visits for those site counts, caps a passed evidence file at 1 MiB, and requires exactly 120 unique permutations of five tokens. The 29 fixture IDs are counted once each (D01/D02 each have an explicitly labeled direction control); the schedule census is separate. Maximum actual graph: five sites. There were no reached caps, missing inputs in the author rebind, repository execution, native selections, or reference replays.

## Read-only secondary desk cross-check

The author team also derived the partition by parent acquisition position and the four live sequences without using the model. This following bounded command compares the derived facts with the recorded census, without importing the author checker. It is not the requested separate reviewer’s work.

```bash
(ulimit -v 1048576; timeout 30s python3 -B - <<'PY'
import json
from pathlib import Path
from itertools import product
p = Path('ORDER.json')
assert p.stat().st_size < 1024**2
census = json.loads(p.read_bytes())['permutations']
keys = ('operand_only_live', 'verify_order', 'first_A3_last_use', 'first_R1_misplaced', 'first_R2_misplaced')
expected = [(0,0,24,0,0),(0,0,12,6,6),(4,4,4,8,8),(6,0,6,9,9),(6,0,6,9,9)]
rows = census['by_A3_position']
actual = [tuple(rows[str(i)][k] for k in keys) for i in range(1,6)]
assert actual == expected, actual
assert census['first_A3_failure_missing_operands'] == {'1': 9, '2': 9, '1,2': 34}
authored = {tuple(r['event_tokens']) for r in census['schedules'] if r['verify_first'] is None}
assert authored == {a + ('A3',) + r for a,r in product((('A1','A2'),('A2','A1')), (('R1','R2'),('R2','R1')))}
print('PASS: five parent-position partitions, three missing-operand counts, four exact full-lifetime sequences')
PY
)
```
