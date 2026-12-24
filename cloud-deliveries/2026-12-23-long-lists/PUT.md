# X1 · A tuple with one member put

**PROPOSED · Trial.** This page adds one form, `put`, to edition 3 under a trial profile that no edition uses. Everything it doesn't say is as in edition 3 (`compiler/m2/editions/E3/EDITION.md`), read for `a3b-pair`. Words are those of that page. Sections named E3-a to E3-h are its sections. Nothing here is adopted.

bits(n) is the number of binary digits of n, bits(0) = 1. h(v) is the width of a natural and 1 for a tuple or a case. A tuple of j members has them at the positions 0 to j−1. An *obtained* value is what an operand returned.

## X1-a · Form and profile

`context.descriptors.profile` is `x-put-pair`. It has all the forms, rows, ground tests and free steps of `a3b-pair`, and the site form

~~~json
["put", T, I, V]
~~~

with three child sites, in this order: the tuple, the position, the value. The three are three sites: no two of them may be the same. The name of its event, and the `event` of its frame, is `put`. Everything else that edition 3 says of the profile name `a3b-pair` holds for `x-put-pair` (also `meaning_manifest`); the context repeats the name that the document has.

In every other profile `put` stays what it was, an unknown form of site.

## X1-b · Meaning

Let the operands return t, i and v.

| Case | When | Result |
|---|---|---|
| inside | t = ⟨t₀, …, t_{j−1}⟩, i a natural, i < j | the tuple of j members that has v at i and t_k at every other k |
| end | the same with i = j | the tuple of j+1 members ⟨t₀, …, t_{j−1}, v⟩ |
| outside | the same with i > j | the admitted none |
| wrong kind | t is no tuple or i is no natural | the admitted none |

t itself never changes. Whoever holds it reads the old members. v may be any value, also a none, a bare none, or t itself.

INFERENCE · Laws. Let i ≤ j and t′ = put(t,i,v). Then get(t′,i) = v, and get(t′,k) = get(t,k) for every k ≠ i. length(t′) = max(j, i+1). put(put(t,i,v),i,w) = put(t,i,w). For i ≠ k, both below j, two puts at i and k can change places. Putting v₀ to v_{n−1} at 0 to n−1, from the empty tuple on, gives ⟨v₀, …, v_{n−1}⟩.

## X1-c · Price

Let b = bits(i) and d = bits(i+1). So d is b, or b+1 if i+1 is a power of two.

| Row | Work / construction |
|---|---|
| put.inside | h(t)+h(i)+h(v)+1+3(b+1) / 1+3d |
| put.end | the same |
| put.outside | h(t)+h(i)+h(v)+1+3(b+1) / 0 |
| put.wrong-kind | h(t)+h(i)+h(v)+1 / 0 |

As h(t) = 1 and h(i) = b in the first three rows, their work is w = 4b + h(v) + 5. It can be read from the headers. The construction c needs the digits of i, so it is found after the work is held. The price doesn't mention j, and it doesn't ask who else holds t.

INFERENCE · Why this price is honest. Hang the members in a binary tree: position 0 at the root, the odd positions 1, 3, 5, … on its left as the positions 0, 1, 2, … of a smaller tree of the same kind, the even positions 2, 4, 6, … on its right likewise (a Braun tree). Position i lies d nodes deep, the root counted, and the lowest digits of i+1 say at each node where to turn. A node has three slots: a member and two branches. A put makes d new nodes, 3d slots, and one new header with the length; every other node is shared by the old and the new tuple. By the way of counting of E3-b a slot read and written is one step, so 3d ≤ 3(b+1) steps, h(i) for the digits of i, h(v) for the member as in a tuple, h(t) for the old header and 1 for the new. A get goes through at most b+1 nodes, which its price 2+b already covers. So the price of get stays as it is.

## X1-d · Order of the steps

The operands are obtained in written order: T, I, V. While one runs, a frame of the put is open (`pending_primitives`, as for get), with the position 1, 2 or 3 of the running child. A stopped or failed child ends the put without a quote. Then the visit is counted, the before-quote boundary is passed, and all three headers are read at Quote. Then:

1. *Wrong kind.* Quote, WorkCheck, FullHold, Stage, Commit, as get does it in its row get.wrong-kind, here with three operand headers.
2. *A tuple and a natural.* The quote is (w, not yet known). WorkCheck compares w with W. If W < w the event is refused for work: `requested` is [w,null], `deficits` is [w−W,null], and nothing is held. No possible widths are listed (no `width_evidence`, no `size_pass`).
3. Otherwise WorkHold holds (w,0). PositionCheck decides the case. If b > bits(j) it is outside, and no digit is read. Otherwise i is read, also for j = 0. It also gives c.
4. If c > C the event is refused for construction: a ConstructionCheck fragment, then the Release of [w,0]. `requested` is [w,c], `deficits` is [0,c−C], the phase of the stop is ConstructionCheck. For the case outside c is 0, so this can't happen.
5. Otherwise FullHold replaces [w,0] by [w,c], also for c = 0. Then Stage and Commit.

A put of the cases inside and end is a formation: it makes one value and takes the next number of the one counter of E3-c, also if the member put is the one that stood there, or an equal tuple exists. The cases outside and wrong kind hand on the admitted none and take no number. The boundary `hold` lies after FullHold, `commit` after Commit, as for every event. The free steps, the release of operands and the jumps are those of edition 3.

## X1-e · What is refused before entry

- As a document error: a `put` with another number of parts than three children, a child that is no string, two equal children, and whatever E3-a refuses for the children of a site (an unknown site, a site used twice, a wrong scope).
- By the test of B14 (end of E3-d): at each live put the operands T and I are inspected as the two operands of a get are. A `case_of` there, also behind lets, is refused. V is not inspected: like a field of a tuple it may be an analysis, and may be a bare none.
- No further ground and no new cause of a report.

## X1-f · Record

A put writes one private-event line with the members of E3-h. The ones that differ or need saying:

| Member | Value |
|---|---|
| event | "put" |
| source | operands: the three completed operands. A bare none for V has `origin` in place of `paid_event` |
| requested, deficits | as in X1-d. When paid, [w,c] and [0,0]. A wrong kind refused for work has [w,0] and [w−W,0], as in get |
| holds_reached | [] when refused for work. [[w,0]] when refused for construction. [[w,0],[w,c]] when paid or stopped under the hold. For the case outside the last list is [[w,0],[w,0]]. A wrong kind has [] when refused, otherwise [[w,0]] |
| holds_released | [[w,0]] when refused for construction, [[w,c]] at a stop under the hold, otherwise [] |
| primitive | left out |

Fragments, beside `phase`:

| Fragment | Members |
|---|---|
| Quote | requested, which is [w,null] here and [w,0] for a wrong kind; operand_headers, three, as E3-h has them for a get (a tuple without its arity); and, unless the kind is wrong, put_price with index_width b, value_contribution h(v) and work w, also in a line that is refused |
| WorkCheck | affordable |
| WorkHold | pair [w,0] and unreserved [W−w,C] |
| PositionCheck | tuple and index, two references; arity j; in_range, which is true for i ≤ j; construction c; and accesses: [] if b > bits(j), otherwise one, with access "index-value", phase "PositionCheck", position 2, reference (the index) and value i |
| ConstructionCheck | affordable false and deficit c−C |
| FullHold | pair [w,c], unreserved, and, unless the kind is wrong, replaces [w,0] |
| Stage | see below |
| Commit | debit, paid_event, and publication with all members of Stage except phase |
| HostStop, Release | as in E3-h |

| Case | Members of Stage beside phase |
|---|---|
| inside | route "inside", header {kind "tuple", arity j}, base (the reference t), index (the number i), placed (the reference v), reference (the new name), accesses [] |
| end | route "end", the same with arity j+1 |
| outside | route "out-of-range", result_source {kind "admitted-none", reference}, reference, accesses [] |
| wrong kind | route "wrong-kind", and the same |

The line doesn't list the members of the new tuple. So its length doesn't grow with j, apart from open frames. A reader of the record finds member k of the new tuple by going from the line to `base`, which an earlier line or the document explains, until a line places k. The projection writes a tuple out in full as before.

## X1-g · What a compiled program owes

PROPOSED · For every program and every sharing of its values the steps and the cells that a build spends on a put stay below a fixed multiple of the price, and those of a get below a fixed multiple of its price. The multiple belongs to the build and doesn't depend on j, on the number of holders, or on the run. So a build may write into the old tuple when nobody else holds it, but it may not answer a held one with a copy of j members. The tree of X1-c does it always. A tuple that came flat, as input or by `tuple`, needn't be turned into a tree first: a branch that nothing has changed is written as "the members at q, q+s, q+2s, … of that flat tuple"; its own branches begin at q+s and q+2s, with the step 2s. Such a branch keeps the whole flat tuple in store, also members that the run no longer holds. A build that wants no more in store than the reference holds makes nodes at `tuple` already, at three cells for one.

## X1-h · Changed after the second evaluator

SOURCE · The second evaluator was written from this page as it stood before three clarifications in X1-f, which it asked for: the two rows with the holds and requests of a wrong kind and of the case outside, and that `put_price` stands also in a refused line. It had read all three as they now stand. X1-g was corrected as well (how a branch of a flat tuple is written); it concerns no evaluator. The questions are in [QUESTIONS-SECOND.md](QUESTIONS-SECOND.md).
