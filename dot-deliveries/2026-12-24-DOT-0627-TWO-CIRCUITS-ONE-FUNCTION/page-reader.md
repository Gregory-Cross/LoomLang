# Independent page-only reader — 0627

**Verdict: PASS WITH NITS, bounded truth-table control.** I read only q0627/delivery/PAGE.md; no author implementation, proof, calculator, COMMANDS.md, or execution results were read. The page clearly defines the circuit output and mathematical equality, the distinction between malformed input and a negative answer, and a cut as no answer.

## Frozen forecasts

My inputs and predictions were written before the independent checker, in page-reader/FORECAST.json (SHA256 838cc1888b6d8f059ca2615f30760594829873bfe4a1bc457a79a8c7a32d4253). Assignment order 0,1,2,3 corresponds to input vectors (0,0),(1,0),(0,1),(1,1).

1. Equal, NAND against the OR of negated inputs (De Morgan): [2, [[0,0,1],[3,2,2]], [[3,0,0],[3,1,1],[1,2,3]]]. From masks 1010 and 1100, NAND gives 0111 and the alternative gives 0101 OR 0011 = 0111. Predicted circuit.0(empty), no differing witness.
2. Different, XOR against OR: [2, [[2,0,1]], [[1,0,1]]]. XOR gives 0110 and OR gives 1110. They differ only on assignment 3 (both inputs true), so circuit.1(3) is the unique possible witness.

The exact whole-execution grant is not derivable from the page: the quoted bit-operation tariffs do not give the costs of calls, reads, temporary tuples, input-mask generation, comparison, or witness search. For the two circuits within the first question, the bit-operation-only charges are respectively (74,7) and (102,8); within the second, (37,3) and (37,4). These partial sums cannot be passed off as sufficient whole-run grants. For example the first AND has operand widths 4,4, p=5, result width 4, hence (37,4).

## Independent execution

page-reader/check.py computes outputs as scalar Boolean truth tables by evaluating each assignment separately; only afterwards does it recover masks and compute the stated bit-operation tariffs. It verified both answers, all four output masks, the unique differing witness and all eight forecast partial-charge components exactly. See page-reader/RESULT.json and page-reader/RUN.log.

The page is adequate for choosing and mathematically evaluating these examples. A reader needs the separate exact graph and calculator to compute a sufficient grant and reproduce the full reference result; the page expressly says so. For multiple differing assignments it promises a differing assignment, not necessarily the least one, so I chose a unique-witness case. The examples validate the page's mathematical description only: no actual Loom evaluator, calculator, whole price, malformed/cut execution, kernel or compiler checked.
