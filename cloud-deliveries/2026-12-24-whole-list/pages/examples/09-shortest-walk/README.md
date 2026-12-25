# A certificate for the shortest walk

`shortest.0(⟨a,b⟩)` means: the cheapest walk from s to t costs a − b. `shown` means that this is the distance in the question.

An edge [u, v, w] leads from u to v and costs w, which may be negative. Points and edges are counted from 1. The certificate has these parts:

- `path`: a walk from s to t that costs the claimed distance, as the numbers of its edges, not of its points. Edge 1 is the first in the list. It may have at most n − 1 edges, for n points; if there is a cheapest walk, there is one that short. If s is t, the empty list is enough. A walk that comes back to s and costs 0 in all is accepted too, within the same limit.
- `P`: a number for each point, 0 for s. Along an edge from u to v the number grows by at most the cost, if both points are marked in `S` and in `T` below. Every point on a walk from s to t is marked in both. Adding this up along the walk shows that none is cheaper.
- `S` and `T`: a 1 or a 0 for each point. `S` marks s and every point that an edge from a marked point leads to, so at least all that can be reached from s. `T` marks t and every point with an edge to a marked point, so at least all from which t can be reached.

In the first input there is one edge, from 1 to 2, with cost 2. `P` is [0, 2] and the path is [1], so the distance is 2. The second input claims 3 with `P` = [0, 3]. There the number grows by more than the cost, so it is rejected.

⟦8⟧**How much to allow.** For a graph with n points and m edges and a `path` of p edges, let M be the largest number in question and certificate, signs left off. Let B be the number of binary digits of the largest of 6, m and (p + 3) · M, let q be the number of binary digits of 4B + 4, and let k = 9m + 3n + 2p + 10. This is always enough:

- work: k · (25B + 18q + 55)
- construction: k · (2B + 6)

It holds for a right certificate and for a wrong one, also if the path names an edge that isn't there, as long as `S`, `T` and `P` have n numbers each. That is [proved](../../reference/lean/E3-shelf/README.md). It says that the run ends with an answer, not that the answer is yes, and nothing about seconds, memory or the length of the record.

For the first input n = 2, m = 1, p = 1 and M = 2, so B = 4 (the largest number is 8), q = 5 and k = 27. That gives 6615 and 378, less than twice what the run pays.

⟦/⟧Try the first input with the distance 3 in the question and the certificate as it is. The certificate still proves 2, so the line says `nothing shown`.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: shortest.0(⟨2,0⟩)` | 3678 work and 222 construction |
| [input-2.json](input-2.json) | `Result: truth.0(⟨⟩)` | 3015 work and 181 construction |

```sh
python3 examples/run.py 09-shortest-walk
```

⟦6⟧That each of the three yeses is right is proved for every graph and every certificate of its form, by the written rules of [edition 3](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem) and of [edition 4](../../reference/lean/E4-shelf/README.md#from-a-program-to-its-theorem), in Lean, a program that checks proofs.

⟦/⟧Back to [the shelf](../README.md).
