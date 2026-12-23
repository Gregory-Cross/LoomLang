Independent five rule overlap controls. Source E3-a/c/d only, no author rewrites. Each main entry reads parameter then pays call f, so first 3/0; head matching no separate debit, selected literal/local body 1/0, total4/0. Cases:
1. option.1(v) then var(w), input option.1(7): both fit, first selected index0, v7 returns7; second not tested.
2. reverse catchall first, it returns zero, input option.1(7): first index0 selected, result0, specific never tested.
3. option.0(empty), option.1(v), catchall; input option.1(7): first rejected different-tag, second matches index1 before overlapping catchall; result7.
4. outer option.1(v) then nested option.1(option.1(w)), input nested option.1(option.1(7)): both match, first returns inner option.1(7), not7; payload variable bound reference inner, no second rule tried.
5. two overlapping option.0(empty) heads, input natural7: neither matches, two non-case rejections, paid call stays, failure f(7), no body and total3/0.
Freeze before run. No compiler assertion; exact Linux regular reference. Scope names unique. Unknown/refused result not accepted as complete. Compare selected/rejected fields from actual record rather than assume message format.
