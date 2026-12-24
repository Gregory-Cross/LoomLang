# Certify a prime of your own
A certificate proves a prime; running its checker isn't the search that finds one. Start with a small natural such as 29. Keep this supplied folder intact. In it, with Python 3 and the regular Linux reference evaluator for edition 4 built from the named public source:

```sh
python3 - <<'PY'
import json
from finder import certify, check
n = 29                    # try your own small number
p = certify(n)
assert p is not None and check(n,p), "no certificate found"
open("own.json","w").write(json.dumps({"n":n,"proof":p})+"\n")
PY
python3 run-own.py own.json /path/to/evaluator
```

For a large number, choose one whose n−1 you already know how to factor; replace certify(n) with certify(n, [(prime, exponent), ...]). The helper uses trial division for the smaller factors. It can fail to find a generator in its bounded search; that isn't proof of compositeness. For our deterministic large-prime family try finder.py 10 (also 20,50,100,200) and save its one JSON line.

run-own computes the proved allowance (both W and C), sends the exact bound shelf program and certificate, and streams the output under a 90-second/2-GiB limit. It prints a result, paid units, record digest/length and whether the reading completed. A completed prime.0(⟨⟩) has mathematical force through the checked Lucas-tree theorem (0572), not because one trial looked right. The price guarantee (0581) is logical, for admitted contents without interruption; it is not a guarantee against a physical limit. No certificate or incomplete run means no answer, not “composite.” Wrong certificates may return nonyes even for primes.
