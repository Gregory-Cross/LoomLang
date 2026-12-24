# A smaller certificate for a large prime
Use a number n=k·2^e+1, where e≥1 and k is positive odd and <2^e. The witness is a natural a with 1≤a<n and a^((n−1)/2) mod n=n−1. The program checks these conditions, with just one modular power. A yes (natural 1) means prime by the Proth theorem; a no means the submitted conditions did not pass, not that n is composite. The program does not accept every prime.

Keep this whole supplied folder together. With Python3 and an E4 regular Linux reference evaluator from the named source:

```sh
python3 - <<'PY'
import json
from finder import own
p = own(41)                # choose your own small Proth-shaped n
assert p is not None, "no certificate found"
open("own.json","w").write(json.dumps(p)+"\n")
PY
python3 run-own.py own.json /path/to/evaluator /path/to/shared.lock
```

Use your shared execution lock if sharing the machine; otherwise a new local lock file. The optional final W C arguments set the grant. In Lean, certificatePrice n k e a computes the exact sufficient pair. The example has k=5,e=3; the finder tries a finite witness range. The runner checks the mathematical certificate first, offers a large paired grant, and reports the complete result, paid work/construction and streamed record digest/size. A failure of search, interruption or physical time/stream limit is no proof of compositeness. The proof's logical allowance is not a promise of physical time. For larger deterministic examples run finder.py 50, 100, 200 or 300 separately; no random origin or external service.
