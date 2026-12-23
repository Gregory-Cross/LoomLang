# Division in the text with names: what the theorems should say

Written before any line of it was built. PROPOSED, all of it. SOURCE of the rules: page of dot/0430 with PAGE.patch, E4-b and E4-c.
Another contributor delivered a separate text on the same matter today (dot/0457). I saw its list of files and haven't opened one, so mine is a second, independent one.

## What a division does

x is the dividend, y the divisor.

| Case | Value | Values formed, in this order | Construction |
|---|---|---|---|
| y > 0 | ⟨q, r⟩, q = ⌊x/y⌋, r = x mod y | q, then r, then the tuple | 3 + bits q + bits r |
| y = 0 | ⟨0, x⟩ | the tuple alone. Its 0 is the standing zero, its x the dividend itself, name included | 3 |
| x or y is no number | none | nothing | 0 |

A stop before the commit takes no number; after the commit all three are taken. No stop lies between them.

## The three theorems that counted one value per event

| Theorem | Says now | Must say |
|---|---|---|
| `counter_counts` | the counter is 1 + the number of events of a forming row | the counter is 1 + the sum, over the events, of the number of values that the event's row forms: 0, 1, or 3 for a division by a positive number |
| `kth_forming_event` | the k-th event of a forming row makes value k, at the cost of its node | list the values formed, event by event, and within a division quotient, remainder, tuple: the k-th of the list has the name k. Each event makes as many as its row says, and if it makes any, its construction is the sum of their costs. For a run without such a division the old sentence follows |
| `made_number_paid`, first half | some event made the number and paid exactly its digits | some event made the number, and paid exactly the costs of all that it made. The second half (no more digits than construction paid, no more than the allowance) stays word for word |

`held_cost_paid`, `one_name_one_value`, `core_decides`, `dead_stays_dead`, `two_ways_one_run` must stay word for word. If one of them can't, that is a finding.

## The values

- The product: for all x, y the event `mul` gives xy, at construction bits(xy), between the two bounds that a refusal shows.
- The division: for all x, y the pair ⟨q, r⟩ has x = yq + r; if y > 0 then r < y, and no other pair has both; if y = 0 then q = 0 and r = x.
- The construction is what the table says and is the sum of the costs of the values formed.
- Everything of edition 3 still behaves as before.

Frozen (UTC):
2026-12-23T19:12:22Z
