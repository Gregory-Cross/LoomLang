"""Do the eleven chosen corners see every plant that can show? usage: chosen.py REPO BASE PLANT_IMAGE..."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import compare, corners
N = "hash-unknown-definition hash-parameters hash-two-definitions one-spelling-two-binders scope-ends-before-the-next-let names-alike-to-byte-9 repeated-parameters-pqp branches-022-ch-default branches-01010-ch b8-same-place-out-of-scope two-faults-definition-site".split()
D = {**corners.documents(), **corners.shared(sys.argv[1])}; T = {n: json.dumps(D[n], ensure_ascii=False, separators=(",", ":")).encode() for n in N}
base = {n: compare.run(sys.argv[2], t, "ordinary") for n, t in T.items()}
for p in sys.argv[3:]: print(Path(p).name, [n for n in N if compare.run(p, T[n], "ordinary") != base[n]])
