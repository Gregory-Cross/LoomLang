# Frozen independent predictions — page plus JSON cases only

The page's rule counts currently entered definition frames, including entry as 1; it removes only current-definition calls in last place. Calls to other definitions remain even in last place. All four starts admit the natural 5.

| Reader | Residual syntactic call graph, reachable from entry | Page-only bound | Predicted finite peak, conditional on conventional primitive semantics and sufficient allowance |
|---|---|---:|---:|
| A | entrypoint -> go; go -> go removed (result arm, last place) | 2 | 2 |
| B | entrypoint -> go; go -> go retained (operand of add) | UNKNOWN | 7 |
| C | entrypoint -> g -> h; cross-definition last-place calls retained | 3 | 3 |
| D | entrypoint -> g; g -> h; h -> g; neither cross-definition edge removed | UNKNOWN | 7 |

A: go(5,0) through go(0,5) reuses one go frame; entry persists.
B: go(5),go(4),go(3),go(2),go(1),go(0) coexist before return; peak 6 go frames + entry.
C: entrypoint(5),g(5),h(5) coexist before returning 6.
D: entrypoint(5),g(5),h(4),g(3),h(2),g(1),h(0) coexist, despite the calls being last-place.

The finite peaks and results (A=5, B=5, C=6, D=0) assume compare(a,0)'s equality tag is 1, natural sub/add have ordinary meanings, the case selects the listed tag or otherwise its default, and the supplied grant covers these small runs. Those conventions, actual charges, exact input admission and any non-definition runtime frame categories are not stated on the page. The page alone suffices for all four graph bounds (assuming JSON syntax is understood) but does not itself license all the exact peaks as unconditional claims about actual runs.
