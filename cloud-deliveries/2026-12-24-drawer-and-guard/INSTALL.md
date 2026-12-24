# Install

PROPOSED. For each patch: `git apply --index PATCH`, then `git commit -F MESSAGE`; the message has the patch's name with `.msg`. Digests: [SHA256SUMS](SHA256SUMS).

| Patch | When |
|---|---|
| `patches/1-guard-E3` | right after B's `guard/E3-guard` and `guard/E3-sentence` |
| `patches/3-page` | any time after `e3/05` of proofs-joined; it needs no edition 4 |
| `patches/2-guard-E4` | after B's `guard/E4-guard`; it needs patch 1 |

Tried: 1 and 3 on edition 3 with B's guard alone, and all three on the whole base.

~~~
python3 -B checks/check.py             in reference/lean/E3-shelf, and in E4-shelf
python3 -B checks/check.py --faults    there too, after a build
python3 -B docs/start/check_pages.py   on Linux
~~~
