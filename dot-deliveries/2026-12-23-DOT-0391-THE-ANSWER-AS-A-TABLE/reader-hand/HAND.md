# Card 0391 independent hand reader
SOURCE: E3/EDITION.md lines 63 and 122: durable keys distinguish natural digits, ordered child names and resolved case tag plus payload name; E3 prints compound results in full and retains every repeated access. PROGRAM-INPUT.md lines 14, 18, 28: catalogue entries are naturals, ordered tuples, cases carrying name, count, alternative and a reference; compound catalogue acyclic, interned by content; UTF-8 bytes preserve normalization. Verified both file hashes against card before reading; see INPUTS.txt. No author's proposal consulted. This is an independent proposed wire convention, NOT E3 output and not a review of author's exact encoding.

PROPOSED: one JSON array [root_index, rows], row indices zero-based. A natural row ["n",canonical decimal natural]; tuple ["t",[ordered child indices]]; case ["c",choice name,descriptor count,alternative,payload index]. Use compact UTF-8 JSON, no BOM, end with LF, canonical natural digits, no redundant escapes, preserve exact name bytes. Compare natural values, tuple arity and ordered field values, cases by full resolved descriptor/name/count and alternative and payload value. Assume the admitted value domain is finite acyclic, with resolved tag represented faithfully by name+count in the relevant program's choice declaration context. If cross-context semantics uses another identity, tag representation must be enlarged and claim restricted until specified. Do not use allocation ordinals, catalogue labels, pointers or hashes as output row identities.

## Frozen hand derivation: canonical DFS postorder
Walk ordered children before parent. Assign a row number only on the first encounter with its complete structural signature (using already-assigned child row numbers). Reuse exact signature thereafter, with hash at most an accelerator and full equality checked on collision. A memo for physical pointers may skip children after their first encounter. Full structural equality is independent of pointer sharing.

Three values, each wire text shown with the mandatory terminal LF omitted from display only:

1. Natural 7:
   [0,[["n",7]]]
   No field edges. One row.

2. option.0(⟨⟩):
   [1,[["t",[]],["c","option",2,0,0]]]
   Empty tuple row before its containing case. The case's descriptor includes count 2; choice and alternative are not a payload.

3. ⟨⟨1,2⟩,⟨1,2⟩⟩:
   [3,[["n",1],["n",2],["t",[0,1]],["t",[2,2]]]]
   A heap sharing the inner tuple has four physical nodes, whereas one duplicating its two inner tuples and all leaf cells has seven; order of first structural occurrence is the same. In both, tuple field slots are ordered occurrences: the root points twice at row 2, not once. Two distinct leaf labels denoting natural 1 produce one row (a hypothetical duplicated heap; not an admitted duplicate catalogue).

## Attempt to separate equal values
The duplicated tree can produce valid topological bytes with separate identical tuple rows, if a writer uses physical rather than structural identity. For the exact same value:
[4,[["n",1],["n",2],["t",[0,1]],["t",[0,1]],["t",[2,3]]]]
Refuse: row 3 duplicates signature row 2. Reconstructs the same expanded value but violates one row per distinct part.

A subtler counterexample to the rule "one distinct value per row and child row earlier" alone is:
[3,[["n",2],["n",1],["t",[1,0]],["t",[2,2]]]]
It has no duplicate row and all edges point backwards, yet denotes precisely example 3. Refuse this under the proposed first-occurrence postorder numbering; merely checking topological order and duplicate freedom is insufficient. Unreachable extra rows similarly change bytes without changing the root. Validate canonical key/encoding, child indices earlier, tags, arity, no duplicate, no unreachable rows, and rederive order by DFS from root; reject rather than silently normalizing.

A different defensible convention orders by height then exact typed signature among that height, using canonical child indices. That convention would choose one canonical numbering for a given structural root too, but might produce systematically different bytes and sorting cost; the edition must choose one convention, not permit both.

## Why no equal-root counterexample under this convention
For each finite value, its fully unfolded ordered tree is mathematically defined, regardless of physical storage. In full postorder, the first occurrence of each distinct subvalue has one determined position. Quotient by structural equality and label distinct values at those first occurrences. Every child of a newly labelled value already has a label (strict smaller height). A physical memo skip omits only descendants of an already completed node; every such descendant already occurred earlier. Structural hit after visiting physically novel duplicates adds no new rows, for equal parent implies equal ordered children. Inductively both sharing and copying traverse the same first-occurrence order. Exact typed signature keys decide equality of finite child-labelled trees; decimal and UTF-8 encoding convention then fixes the bytes. Equal root values cannot separate under these assumptions. Conversely canonical bytes reconstruct the same value inductively.

NOT RUN: manual reasoning only; no evaluator, serializer, decoder, compiler or author reference program exercised. Exact canonical serialization must specify UTF-8 and string escaping even if current inputs restrict names. Repeated access or waiting call evidence is not itself a value: two occurrences using the same row do not license deleting distinct events, activations, visits or operand positions. A table could reference value identities, while occurrence evidence must keep its separate ordering and multiplicity.
