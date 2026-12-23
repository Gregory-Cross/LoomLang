# Source standing and five alternative forms

SOURCE, DESIGN.md §15 opening, line1865: “The evaluator holds finite sequences, not arrays: a sequence is mathematics, an array a representation of one, which belongs to representation”; decided. Same paragraph excludes sequence operations from first build. §17.1 line2098: “A sequence keeps its length”; named mutable identity has shared changes and remains paper design. §17.3 starting sequence state/trail is an added record obligation. §17.4 line2134: make(n,e) evaluates e once and gives new sequence with each slot holding that value; not n separate body executions. §17.5 lines2138–2147: position write charged by position size; contents charged by length, full entries still owed. 
SOURCE, §15.4 line1889: “e_1, then e_2, run once before the loop.” P-For carries y=w_i into turn i; counter 0,1 for bound2, decided. Paired turn proposal explicitly “Its construction includes the logical digits of the natural index supplied to the body.” No adopted numerical turn schedule (§15.6 lines1903–1904). §15.10 counted loop default given bound or tuple of nodes. E3-a excludes counted loop, so E3 experiments below use recursion not an implemented loop. DESIGN is a wider paper program, not the current E3 contract. 
SOURCE 0365 DESIGNER-PAGES lines9–11 recommends graph sugar and says counted-loop rows need proof. 0373 REPORT shows author models of future actual natural multiplication and changed cost, not settled E3 natural multiply. We deliberately retain E3 recursive addition. No literal multiplication, shifts or hidden host operation in the six programs.

All following alternatives PROPOSED for flat immutable output except existing pair-chain. Prices are event charges on obtained values; written operand reads and calls charged separately.

1. Join two rows (concat)
- Evaluate L then R as flat tuples; quote only after both return.
- Output ordered positions L followed by R, j=length(L)+length(R), s=sum h of both.
- Quote (s+j+1,j+1); copy all logical slots, no free rope claim.
- Balanced concatenation can reduce copy complexity relative to append; still pays all intermediate tuples, roughly O(n log n) slots for balanced unit rows.
- Wrong-kind quote (h(L)+h(R)+1,0) returns none; failure earlier suppresses join; source shape differs from E3.

2. Fill one step at a time in immutable row (selected second-best)
- Recursively carry accumulator t and next i, starting from admitted empty.
- Append(t,v) produces a fresh flat row; j=length(t)+1.
- Quote (s+j+1,j+1), s contributions of old positions plus v; wrong-kind as binary above.
- New each time, no logical sharing credit: total n(n+3)/2 construction for append sequence.
- Supports unknown stopping length and dependence on previously accumulated values; may be costly.

3. Pair-chain (existing E3)
- Return tuple(head, tail), tail computed recursively; admitted empty tuple base.
- Each pair quote (h(head)+h(tail)+3,3) = (h(head)+4,3) when tail tuple.
- Total row cells3n plus paid reads/calls/conditions; no flat tuple in E3.
- Can reuse/share existing tail, no dynamic length requirement; indexing traverses links.
- Flatten requires new admitted operation, not free normalization; compare external oracle only.

4. Private linear builder (independent reader favorite)
- Compute bound once, carry exclusive non-value builder, append each obtained v.
- Index event (1+bits(i),bits(i)); append slot quote (h(v)+1,1), finish (1,1).
- Total (sum h+n+1+sum index W, n+1+sum index C), same funded invoice as upfront table.
- No n-sized reservation up front; prefix pays only constructed slots, so stop varies and no partial row published.
- Supports data-dependent length and carried state; requires ownership/linear scopes and release proof, not current E3.

5. Use changing sequence and contents (DESIGN paper, not selected)
- Make(n,seed) evaluates seed once, returns named mutable sequence. Write each position; freeze via contents.
- Illustrative future schedule make (n+3+bits(ν)+h(seed),n+3+bits(ν)) after a paid reading of n, with ν the count of earlier makes (size of a sequence, DESIGN §15.11), write(i,v) (1+bits(i)+h(v),0); contents (sum h+n+1,n+1).
- These numerical quotes are our proposed complete example, not DESIGN’s owed rows; includes copying contents to immutable flat result.
- Sequence state/identity/trail observable; multi-holder mutation cannot be a silent implementation of table.
- Suitable for sieves and overwrites with shared state, but separate effect/usage/evidence and scope decisions needed.
