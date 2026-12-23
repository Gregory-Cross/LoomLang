# Independent reader trial (page-only derivation)

I read READER-PAGE.md and the four generated reader JSON starts before consulting the counter. Predictions and assumptions were frozen in PREDICTIONS.md, whose pre-run SHA-256 is recorded in PREDICTIONS.sha256. I then executed:

```
python -B q0462/delivery/counter.py q0462/delivery/generated/reader{A,B,C,D}.json
```

Unmodified output is retained in COUNTER-OUTPUT.txt.

| Case | Frozen static prediction | Counter | Conditional finite exact peak | Why |
|---|---|---|---:|---|
| A | 2 | 2 | 2 | entry -> go opens; go's s5 tail self-call reuses |
| B | UNKNOWN | UNKNOWN | 7 | self-call is an add operand; positive self-cycle |
| C | 3 | 3 | 3 | entry -> g -> h; last-place calls across definitions open |
| D | UNKNOWN | UNKNOWN | 7 | g -> h -> g retained; at input 5 terminates after five cross-calls |

All four static predictions agree. The counter reports syntax bounds, not finite peaks, so the exact peaks are hand predictions, not counter-confirmed execution observations. In B the six active go invocations are go(5) to go(0); in D the six active g/h invocations are g(5), h(4), g(3), h(2), g(1), h(0). Entry adds one in both. A has only existing entry and go frames even with five tail self-calls; C reaches three distinct frames.

The page communicates its narrow compiled-lane policy well enough for these examples, giving no discrepancy. The conditional exact peaks depend on conventional semantics for natural primitives, tag 1 denoting equality, the ordinary interpretation of case_of/default, sufficient grant and admitted entry; the page does not define those or guarantee a run. It also does not specify observer/interruptions or whether unrelated administrative frames appear in a physical stack. UNKNOWN is neither an infinity claim nor a failure-to-terminate prediction. C and A happen to reach their upper bounds under those assumptions. Nothing in this test establishes the counter as an implementation of all source forms or the actual compiled lane. A short clarifying sentence that the bound counts active *definition frames* only and is independent of grant and branches not reached would strengthen the page.
