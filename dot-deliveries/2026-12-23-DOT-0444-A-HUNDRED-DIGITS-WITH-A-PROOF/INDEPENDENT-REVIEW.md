# Independent reader, before report
Reader's hand calculation supplied by coordinator (no access to candidate code): B=4096, n=5792. n²=33,547,264 < 2B²=33,554,432 < 5793²=33,558,849. Floors at d=3 both 1414. Widen upper to 5796/B=1.4150390625. Interval still proves sqrt(2) containment but endpoint floors 1414 and 1415, so only prefix 1.41 proved, third decimal digit UNDECIDED. Widen to 5794/B=1.41455078125: truncation still 1414 but nearest rounding gives different results 1414 and 1415. This is why the output is explicitly truncation. For d=100 choose widened U=ceil((q+1)B/10^100)/B. Reader did not run code.

Actual candidate model controls 3/3: exact narrow -> flag 1; wider -> flag 0; false lower 5793 -> flag 2. All results in RESULTS.jsonl. No false digit claims.

Coordinator also independently checked all 20 result intervals: flags 1; l≤h; equality q=r=l*10^d//S=h*10^d//S. Square-root and phi squared-endpoint inequalities verified all 8; no assertion about transcendental inclusion beyond PROOFS.md. Widths at d100: sqrt2 1, pi 1672, log2 282, e 91, phi 1. This is independent desk replay, not an installed review.
