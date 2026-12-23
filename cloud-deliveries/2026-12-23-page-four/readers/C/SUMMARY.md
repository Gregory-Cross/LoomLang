# Summary (by hand from the text; no evaluator)

| Start | Observer | Exit | Lines | End |
|---|---|---|---|---|
| 21 | ordinary | 0 | 9 | result 6 |
| 22 | ordinary | 0 | 5 | refused, axis work |
| 23 | ordinary | 2 | 0 | screen of B14: left operand of `d.k` (`shr`) is the analysis `d.l`; `k` is live although its branch is never taken; no ground |
| 24 | linked-exact | 0 | 5 | stopped at `hold`, cause power; available [397,30], selected_debit [0,0] |

| Start | Event | requested | deficits | last `phase` |
|---|---|---|---|---|
| 21 | d.entry | [1,0] | [0,0] | Commit |
| 21 | d.a local | [1,0] | [0,0] | Commit |
| 21 | d.t tuple | [3,2] | [0,0] | Commit |
| 21 | d.z literal | [1,0] | [0,0] | Commit |
| 21 | d.n divmod (divmod.wrong-kind) | [5,0] | [0,0] | Commit |
| 21 | d.c call (then rule-selection, matched rule 0) | [1,0] | [0,0] | Commit |
| 21 | f.r literal | [1,0] | [0,0] | Commit |
| 22 | d.entry, d.a, d.b | [1,0] each | [0,0] | Commit |
| 22 | d.m mul | [54,null] | [17,null] | WorkCheck |
| 24 | d.entry, d.a, d.b | [1,0] each | [0,0] | Commit |
| 24 | d.n divmod (divmod.funded) | [156,9] | [0,0] | HostStop (last fragment: Release) |

22: a=1 b=3 R=4 p=4 T=32 γ=14, w=54 > 37; S={1,3}, C=2, D={0,1}.
24: a=5 b=3 B=4 K=3 R=9 p=5 T=44 γ=95, w=156; q=4, r=5, c=9.
