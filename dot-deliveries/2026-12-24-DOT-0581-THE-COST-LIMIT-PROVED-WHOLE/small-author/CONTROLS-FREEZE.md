# Small program control freeze (before model panel)

From the published formulas and binary widths, predict E4 no-interruption paid pairs:
- 06 [6,3] yes 80/5; [6,2] no 80/5; malformed nat3 outside-choice none 22/0; malformed [6] outside-choice none 22/0 (both gets3, add wrong3, compare wrong 5, overhead8).
- 07 [3,3] returns0 at 45/2; [3,2] returns1 at 74/3; [2,3] paid unmatched minus failure [order.0,2,3] 44/2; malformed nat3 unmatched [none,none,none] 21/0. For [3,2] bits each2, p=4, compare28 W/2 C and sub28 W/1 C plus branch local2, base16.
- Exact grant returns its own end. Reduce W one with C unchanged: cut. Reduce C one with W unchanged where C>0: cut. Use logical theorem-derived examples and actual E4 model runFor 10000 steps.
No native C or record traces; report ending category, paid pair and cut status only. No production admission claim.
