Independent stage2 reader identifies a fourth separating case:
candidate obtains literal b then a, still consumes a,b in correct
order; ownership can remain sound while event chronology differs.
Our candidate plan has no free action sequence: the writer derives
recursive child traversal directly from source-bound row order.
Supplemental plan-data control makes that explicit with a symbolic
action schedule from the independent physical tree, swaps the first
two literal-obtain steps only (unchanged source roles and consumption)
and compares exact sequence against derived one. No C text mutation
or execution. Local read retains its source holder; only transfer
operations consume source holder. Failure paths may be reached but
do not reach successful join; fixed cleanup template, helper
detailed failure semantics still trusted. Root never cross-hands.
