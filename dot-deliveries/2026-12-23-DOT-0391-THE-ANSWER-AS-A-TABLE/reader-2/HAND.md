# Independent simulated reader 2 — ten examples

I read only EXAMPLES.md (hash in READ.sha256); no JSON expected outputs,
implementation, proof or other reader consulted. All answers by hand.
I treated the A1 outer list as [format, tag table, node table, root indices],
nodes n as natural/numeral, t as ordered references, c as [kind,tag
index,payload node index]. I inferred that a case has one child (its
payload) at position 0, since the examples request that path. All indexing
below is zero-based.

| Example | Root node and followed child references | Table answer | Expanded long root answer |
|---|---|---|---|
| 1 zero | root list gives 0; path empty; node 0 = n,"0" | 0 | 0 |
| 2 seven | root 0; empty path; node 0 = n,"7" | 7 | 7 |
| 3 empty | root 0; empty path; node 0 = t,[] | ⟨⟩ | ⟨⟩ |
| 4 ordered-pair | 2 → field 1 = node 1 | 2 | 2 |
| 5 shared-pair | 3 → field 1 = node 2 → field 0 = node 0 | 1 | 1 |
| 6 none | 1 → payload 0 = node 0, t,[] | ⟨⟩ | ⟨⟩ |
| 7 unicode-case | 2 → payload 0 = node 1 → payload 0 = node 0 | 20 | 20 |
| 8 mixed | 3 → field 3 = node 1 → payload 0 = node 0 | 3 | 3 |
| 9 failure-arguments | first root = 3 → payload 0 = node 2 → field 1 = node 1 | 2 | 2 |
| 10 depth4 | 4 → field 1 = 3 → field 0 = 2 → field 1 = 1 → field 1 = 0 | 1 | 1 |

For row 7, tag 1 refers to 雪.1 and node 2's payload node 1 has tag 0,
雪.2. These are tag-table indices, not the numbers printed in the tags.
For row 9 the root vector is [3,2,0], not the first three node rows;
the root occurrence requested starts at node 3. Rows 5, 8–10 illustrate
multiple edges to one node or a root shared with another. A1 still permits
distinct paths to the same node; dropping one field because its target
equals another would lose position information.

## Ease of reading

Both forms yielded matching answers on all 10 cases. With no legend,
I found the long form easiest for roots 1–4 and 6–8: read a printed
value or follow the parentheses. For a single large completely symmetric
depth-4 tuple the long form takes visual nesting/counting; the table
is far less redundant and tracing four indices is clear. However this
example cannot reveal a wrong branch choice (every leaf is 1), and
the same symmetry affects repeated paths in example 5. A stronger
navigation control would use a repeated subtree with distinct leaves
and ask two differing paths, plus a tree with one perturbation in an
otherwise symmetric subtree. Row 9's long roots let me choose root 0
directly while the table makes the shared representation explicit.
No measured timing. The A1 table is useful to see repeated identities,
but long roots are readily accessible for small cases.

Potential ambiguity: EXAMPLES.md alone does not explicitly define what the
outer four positions, n/t/c tags, node references, case tag-table index,
or path into a case mean. I inferred these from agreement with the long
roots; a reader without the long expansions could not prove this reading
from the examples alone. A one-sentence legend and zero-based path
description could settle it. No claim of decoding arbitrary malformed
records or preserving canonical bytes; LF is implied but not verified.
No evaluator was run. The result is a simulated manual reader check,
not a human test or machine execution.
