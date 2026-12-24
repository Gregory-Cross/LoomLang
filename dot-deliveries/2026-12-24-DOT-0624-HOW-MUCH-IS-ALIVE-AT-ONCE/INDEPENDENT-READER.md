# Independent pre-comparison logical-live forecast

Scope: hand-derived solely from PAGE.md of Dot-0563 and the three nominated example program.json documents. Provisional A/A/A trial, not adopted, not execution evidence. Assumptions: sufficient W,C,L, unmarked complete run; literal and input graph not formed here, each committed arithmetic result newly formed, including a zero or an equal value. Natural cells = binary width (zero one). A0 = values + calls before growth, g = page's prospective growth. All peaks below are maximum passed requests, not physical storage. Calls count logical open frames and suspended places, not bytes. Direct definitions have parameter places, no extra rule-head variable places. Ordinary calls to another definition retain caller parameters even in logical tail position; same-definition calls here are not jumps (within add operand). A branch without a payload binder has no retained payload binder. Subject drops at choice; comparison carries two formed cells, not an extra formed empty tuple. Running-frame owners have zero place charge, although they keep formed values alive. Unknown physical representation, scratch, allocator, source, record or actual RSS is outside these predictions.

## 01-add-and-budget with 7

| Reached LiveCheck | values | calls | g | A+g |
|--|--:|--:|--:|--:|
| entry | 0 | 0 | 1 | 1 |
| add(7,2) | 0 | 1 | 4 | 5 |

Return 9. Peak 5. No new values from reads/literals, no suspended calls.

## 03-recursive-sum with 3

| Reached LiveCheck | values | calls | g | A+g |
|--|--:|--:|--:|--:|
| entry | 0 | 0 | 1 | 1 |
| main -> sum(3) | 0 | 1 | 2 | 3 |
| compare(3,0) | 0 | 3 | 2 | 5 |
| sub(3,1) -> 2 | 0 | 3 | 2 | 5 |
| sum(3) -> sum(2) | 2 | 3 | 3 | 8 |
| compare(2,0) | 2 | 6 | 2 | 10 |
| sub(2,1) -> 1 | 2 | 6 | 1 | 9 |
| sum(2) -> sum(1) | 3 | 6 | 3 | 12 |
| compare(1,0) | 3 | 9 | 2 | 14 |
| sub(1,1) -> 0 | 3 | 9 | 1 | 13 |
| sum(1) -> sum(0) | 4 | 9 | 3 | 16 |
| compare(0,0) | 4 | 12 | 2 | 18 |
| add(1,0) -> 1 | 3 | 9 | 1 | 13 |
| add(2,1) -> 3 | 3 | 6 | 2 | 11 |
| add(3,3) -> 6 | 2 | 3 | 3 | 8 |

Return 6. Peak 18. main keeps x (one place); each recursive suspension keeps parameter n and the obtained head operand (two distinct places even though same reference). The new argument is transferred, not retained. Hence active call sums 1,3,6,9,12; reverse path removes one child call and its caller's suspended-place charge each time. The comparison case dies before the sub or base return. At base return the formed decrement 0 dies, because returned zero is a pool literal; earlier decremented identities are kept by outer parameters and heads. After add(1,0) returns its newly formed 1, the previous formed argument 1 dies, leaving formed 2 (width two) and new 1 (width one); after add(2,1) returns 3, all these die leaving new 3 (width two). Equal contents do not collapse formed IDs. If parameter lifetime or direct-definition binding treatment differs from this page's reading, those are assumptions to check against the actual replay rather than silently revise.

## 06-check-a-double with start tuple [6,3]

| Reached LiveCheck | values | calls | g | A+g |
|--|--:|--:|--:|--:|
| entry | 0 | 0 | 1 | 1 |
| add(3,3) -> 6 | 0 | 1 | 3 | 4 |
| compare(6,6) | 3 | 1 | 2 | 6 |

Return pool truth.true (its empty tuple also pool). Peak 6. Both gets and let handoffs merely retain start values, therefore no construction charge or LiveCheck here. The newly formed six can equal the start six without becoming the same formed reference; its width survives until comparison Commit. The lexical owners of n and q stay in the running frame but charge no extra call places. The comparison subject is released at choice. Owner trial blocks can merge equal content in output records; this doesn't merge formed identities for live accounting. A content-equal input does not constrain real host storage.

These forecasts are independent paper inference from the nominated texts. A failed LiveCheck would not contribute its prospective request to largest_alive; a plan stopping at hold after a passed LiveCheck would contribute it even without Commit.
