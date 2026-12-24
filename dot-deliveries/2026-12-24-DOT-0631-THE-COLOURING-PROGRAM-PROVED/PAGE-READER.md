# Independent page reader: two graph controls, frozen before any evaluation

Only delivery/PAGE.md read, SHA-256 2e3f475f84554c6d5f595f846276e6635d1c3c82e9bf5180da6fa23fab8f55c4. No author code, prior outcome or evaluator consulted. The following inputs and forecasts are fixed; no execution is claimed.

| Control | Offered input [n,k,rows,colours,clique] | Forecast |
|---|---|---|
| Confirmed mathematical yes, cycle C4 | [4,2,[10,5,10,5],[0,1,0,1],[0,1]] | 1 given adequate allowance |
| Negative certificate, cycle C5 | [5,3,[18,5,10,20,9],[0,1,0,1,2],[0,1,2]] | 5 given adequate allowance |
| No answer, reuse the C4 evidence with grant (0,0) | [4,2,[10,5,10,5],[0,1,0,1],[0,1]] | allowance stop, no answer, not a returned code 2–5 |

The C4 edges are {01,12,23,30}, every graph row is symmetric, loopless and below 2^4; the alternating colours are proper and 0,1 are joined. Thus chi(C4)≤2 from the colouring and chi(C4)≥2 from the edge. This is an independently chosen yes example.

The C5 edges are {01,12,23,34,40}, every row is symmetric, loopless and below 2^5. The displayed three-colouring is proper. An odd cycle cannot be coloured with two colours, so chi(C5)=3. But 0 and 2 are not joined, and the proposed sorted 3-element clique fails; indeed C5 has no triangle. Under the specified failure order no earlier check fails, so return 5. This illustrates the distinction between evidence refusal and a false mathematical claim: the claimed k is right, but this certificate format cannot demonstrate it. A stopped C4 computation gives no certificate judgment whatever; its underlying math is still right.

## Grant and interpretation

A yes answer (1) establishes the exact chromatic number by two inequalities. Codes 2–5 reject evidence at the first named check, not the graph's chromatic-number claim itself. “No answer at all” denotes a stop, which must not be interpreted as either a yes or a rejected witness. This checker does not search. Its accepted-certificate domain is intentionally smaller than the class of all graphs.

The page gives the measured exact grant (10028,643) only for its specific K4 example. It neither gives the size-only allowance formula nor event-level price rules needed to forecast a sufficiently large grant for my C4 and C5 examples. They are bounded ordinary fields; the existence of a usable bound is stated but its numerical value cannot be independently reconstructed from this page. The zero-grant forecast assumes the reached ordinary logical check requires a positive paid event; the page says insufficient allowance stops but does not specify a concrete minimum charge, so this is a conditional stop forecast, not observed evidence.

## Wording notes

No uncertainty about row bit orientation: digit j means neighbor j and the K4 example fixes it. It could explicitly say each row is *less than* 2^n, so leading zero bits are implicit, rather than “row widths” (the page's own K4 row 7 has only three significant bits). The domains for k=0, k>n, n=0 are unspecified, and “malformed shape/kind” might include some of them; these cases are outside this hand check, not assumed rejected. A one-line bound or reference to an exact allowance recipe would make the page directly runnable by a new reader rather than only interpretable.

PASS for mathematical explanation and stated first-failure interpretation on the two independent controls. Exact grants/actual native run NOT RUN.
