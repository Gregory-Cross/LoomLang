# Four records from the page of edition 3

SOURCE · Used: `compiler/m2/editions/E3/EDITION.md`, `descriptor.json` beside it (contract, rows, names, projection) and the four starts. No evaluator, compiled program, stored record or other answer was run or opened. The records are in `by-page.jsonl`, spelled out by `by_page.py`.

## Events

INFERENCE · Pairs are [work, construction]. The amounts are worked out from the table in E3-b. Each start commits every event; no line stands between the events, because none of the four has a let, an analysis or a ruled call.

| Start | n | Event | Pair | Left | Value |
|---|---|---|---|---|---|
| G21-a3a, [40,7] | 1 | d0.entry | [1,0] | [39,7] | v2 |
| | 2 | d0.n2 literal | [1,0] | [38,7] | v4 |
| | 3 | d0.n3 literal | [1,0] | [37,7] | v5 |
| | 4 | d0.n5 tuple | [1,1] | [36,6] | formed 1 |
| | 5 | d0.n4 case | [3,2] | [33,4] | formed 2 |
| | 6 | d0.n1 tuple | [11,4] | [22,0] | formed 3 |
| | 7 | d0.n6 local | [1,0] | [21,0] | v2 |
| | 8 | d0.n0 get, inside | [4,0] | [17,0] | formed 2 |
| | | result `option.0(⟨⟩)`, linked [4,0] and [17,0] | | | |
| Gap21, [7,0] | 1 | d.entry | [1,0] | [6,0] | e |
| | 2 | d.n1 literal | [1,0] | [5,0] | v3 |
| | 3 | d.n2 literal | [1,0] | [4,0] | v4 |
| | 4 | d.n0 get, inside | [4,0] | [0,0] | canonical zero |
| | | result 0, linked [4,0] and [0,0] | | | |
| M20-two-site, [99,99] | 1 | d.entry | [1,0] | [98,99] | c |
| | 2 | d.x local, visit 1 | [1,0] | [97,99] | c |
| | 3 | d.x local, visit 2 | [1,0] | [96,99] | c |
| | 4 | d.a add, wrong kind | [3,0] | [93,99] | builtin none |
| | | result `option.0(⟨⟩)`, linked [3,0] and [93,99] | | | |
| M30-one-site, [99,99] | 1 | interned.entry | [1,0] | [98,99] | n |
| | 2 | interned.x local | [1,0] | [97,99] | n |
| | | result 1, linked [1,0] and [98,99] | | | |

## Places where the page is silent or ambiguous

PROPOSED · What was chosen in each.

1. **Where `public_actions` and `later_readable_state` stand** (all eight records). E3-e: "Retain public_actions [] and later_readable_state {}." It points to REF 5275–79 for the envelope, which was not opened. Chosen: inside `projection`, beside `result`, since E3-h's list of the members of the line does not have them.
2. **`choice` in the source of a case** (G21, event 5). E3-h: "case | operands, choice, count, alternative". In a header `choice` "is the name alone", in the lines between the events it is "the pair [name,count]". For the source neither is said. Chosen: the name alone, `"option"`, because `count` stands beside it.
3. **A manifest without ruled definitions** (M20, M30). E3-e gives `head_coverage` as "mapping ruled definitions" and says what it holds for each, not that it stays when there is none. Chosen: `{"head_coverage":{},"possible_effects":[]}`.
4. **The Quote of an empty tuple** (G21, event 4). E3-h: "A tuple or case has also arity, the number of its children, and contribution_reads." That an empty list is written is not said there; "A member named here is always there" decides it. Chosen: `"arity":0,"contribution_reads":[]`, and `"operands":[]` in the source.
5. **`activation` of the entry's paid event against its line**. E3-e: "The top entry event has `activation` null. Its Commit makes activation 1, and every paid_event that names it says 1." Clear for paid events; the Stage follows from "activation, which is the new one". Chosen: null on the line alone, 1 in Stage, publication, commit and paid_event.
6. **`canonical_zero` in G21**. The zero v0 is in the pool but on no root. E3-e: "Include canonical_zero only for a zero seeded from the catalogue". E3-c: "Seed every catalogue natural". Chosen: included. This is a deduction from two sentences, the page has no single one.

INFERENCE · Items 3 to 6 follow from sentences read together. Items 1 and 2 are the ones that the page leaves to a guess.
