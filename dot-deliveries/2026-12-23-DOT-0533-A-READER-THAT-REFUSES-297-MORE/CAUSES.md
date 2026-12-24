# Classification of the 297 previous false acceptances
SOURCE: 0530 sealed INDEPENDENT-RESULTS.json has 11 attack families that produced YES. Six root causes, counted by the first omitted invariant rather than by each generated specimen. They are disjoint because each specimen in that panel has one type of fault. All six are visible from start+complete record; none is a deficiency of the page.
| Root cause | Families | Count | Exact sentence/clause in E4 MEMBERS.md | Independent obligation |
|---|---|---:|---|---|
| Numeric type conflation | numeric_bool_debit | 30 | line 7, Forms: "number: a natural number"; line 34 event_debit is pair | Type-aware equality at every depth; truth is not a number |
| Missing literal stop invariant | scope_wrong | 30 | line 997 limiting_scope is serial-root | Derive scope and terminal conditional members |
| Open object schemas | projection_extra_member; arithmetic_new_member_mirrored | 60 | line 3 "An object has exactly the members listed for it"; Stage at 755, public-projection at 1216 | Close schema for each row and transition, not equality between copies |
| Unchecked ordered rule evidence | rule_rejected_delete | 14 | lines 1078,1161–1203 rejected are rules tried before, in order; "A variable makes no access." | Derive failed-head accesses/reason/position/discarded bindings from written patterns and values |
| Unchecked analysis access evidence | analysis_access_delete | 13 | lines 1094–1115 "The second one only if a branch is chosen." | Header once and payload reference if branch; exact enter/select/cut identity |
| Unchecked Get provenance | index_read_delete; index_read_wrong_value; get_slot_deleted_mirrored; get_slot_index_wrong_mirrored; get_route_wrong_mirrored | 150 | 566–605 PositionCheck "one item if j ≥ 1 and bits(i) ≤ bits(j), else []"; 791–800 and 944–952 Stage access and route | Derive exact index access cardinality/value and field slot/ref/index/source; empty on outside/wrong-kind |
| Total | 11 families | 297 | | |
INFERENCE: six is a useful engineering partition, not a unique mathematical number of causes. Splitting Get into two independent phases gives seven. Combining every missing derived invariant into one would conceal the distinct repair obligations. The field equations all fail on the corresponding record even if another copy mirrors the same lie.
