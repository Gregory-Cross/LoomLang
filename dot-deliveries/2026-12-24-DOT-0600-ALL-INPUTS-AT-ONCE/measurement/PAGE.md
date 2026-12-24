# Does this sorting network sort every input? An edition-4 shelf programme

There are n wires, numbered 0 through n−1. A comparator [i,j] with i<j puts the minimum on wire i and the maximum on wire j. The input names the wires and comparators only: the programme creates every binary input itself, packed as the columns of n long binary numbers. It is not a certificate supplied by the caller.

## Try it
Keep this complete measurement folder together, including program.json, start.py, measure.py, networks.py and run-own.py. Use a regular Linux reference evaluator built from the public base and last-lines-four series patch1 (see COMMANDS.md and SOURCE-MATCH.log for exact build/source identity). This page does not install an evaluator or assert a compiled/installed result. From this folder write example.json as:

    [4, [[0,1], [2,3], [0,2], [1,3], [1,2]]]

Replace the two placeholders with the real paths of the evaluator and an existing shared build lock, which serialises heavy runs with every other user on the same computer.

    python -B run-own.py example.json /path/to/evaluator /path/to/shared.lock

This uses ordinary observer, a4-pair profile, uninterrupted schedule, 4GiB virtual memory on evaluator, 60s wall cap plus2s kill, a 2GiB stream cap and 8MiB line cap. Records are streamed and hashed, not saved. The summary reports paid pair, exact byte length/hash, actual printed result and whether the accounting and terminal projection are complete. An incomplete run gives no yes or no. This command does not claim to check all private record fields. Standard library only. The finite measured Batcher panel and controls are separate evidence.

- sorting.0(⟨⟩) with complete=true is YES: every binary and therefore every natural-valued input is sorted.
- sorting.1(j) with complete=true is NO: j is a binary counterexample. Read wire i's input as (j>>i)&1, i=0,...,n−1. Simulate the written comparators; a 1 before a 0 is an inversion.
- truth.0(⟨⟩) is INVALID, not an answer about sorting: e.g. an endpoint appears twice, lies outside the wires, or the comparator is malformed. We require i<j, so reversed pair notation is invalid too. An empty valid comparator list is legitimate, and for n≥2 is not a sorter.

Delete the first comparator in the example and try again: expected no, j=1, i.e. [1,0,0,0]. Check by hand. Now write your own four-wire sorter (not just this exact list) and a second network that fails. Record both results and interpret them.

## Why both answers mean something

For natural input x and any threshold t, indicator [x≥t] commutes with min and max. If a natural output has a strict inversion u>v, choose t=u; the thresholded binary input has inversion 1 before 0 at the same output. Conversely naturals include 0 and 1. Thus checking every one of the 2^n binary assignments is necessary and sufficient. Comparators preserve multiset automatically. For place j of the packed numbers the initial column is the jth input's bit on that wire. AND and OR act independently in every place, exactly min and max of bits. Inductively after every comparator every packed point represents its scalar run. The OR of adjacent bad masks a AND (ALL XOR b) is zero exactly when no adjacent violation remains. In a nonzero mask, binary search finds a set bit j; that bit is a counterexample, not a guess or a statistical test. ALL has exactly 2^n ones. See the separate mathematics and program proof for its precise formal standing and limitations.

## Price and scale

For N=2^n and s comparators, each full-width packed comparator's AND/OR quote totals W=8N+8(n+3)+2, C=2N; compared with 42N W and 2N C when using scalar binary operations separately. This is primitive subtotal; generation, validation and checking add real costs. For valid typed networks a conservative hand allowance (not kernel certified, not native runtime promise) is E=34500(n+1)^2(s+1)+1, D=N+n+bits(s)+8, W=E[20D+32bits(8D+8)+64], C=E(2D+4), with bits(0)=1. Actual program helper depths, supported operand widths and event tariff bounds justify this envelope in ALLOWANCE-HAND.md. For arbitrary malformed huge endpoint values no n,s-only allowance suffices: the comparison price depends on operand width. The command uses default 10^12 W and 10^10 C; override with --grant W C when needed. Fuel is not time, record size or physical memory. Finite complete runs and caps are reported separately.

A circuit equivalence checker can similarly pack all binary assignments into numbers, evaluate both circuits' bit-level gates, and test XOR of their outputs for zero. Any set bit witnesses a disagreement; no certificate is needed for equality but exponential bit width remains, so this doesn't replace symbolic methods at large input arity.
