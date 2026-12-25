"""Make an input for 16-proth-prime: python3 find.py K E   (K odd, 1 <= K < 2^E). Tries a = 2, 3, 4, ..."""
import json, sys
k, e = int(sys.argv[1]), int(sys.argv[2])
if not (e >= 1 and k % 2 == 1 and 0 < k < 2 ** e):
    sys.exit("need E >= 1 and K odd with 0 < K < 2^E")
n = k * 2 ** e + 1
for a in range(2, min(n, 10000)):
    if pow(a, (n - 1) // 2, n) == n - 1:
        print(json.dumps({"data": [n, k, e, a], "grant": {"W": 1000000000, "C": 10000000}}))
        break
else:
    sys.exit(f"no a below 10000: n = {n} is almost surely not prime")
