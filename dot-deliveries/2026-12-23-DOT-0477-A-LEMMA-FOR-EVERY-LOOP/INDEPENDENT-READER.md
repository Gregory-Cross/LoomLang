# Independent words-only reader · 0477

Read only `q0477/delivery/WORDS.md`. This is an invented example, not a claim about a Loom evaluator or a particular existing tariff.

## Unseen test loop

Imagine `sum_to_four(i,s)`: if i=4, return s; otherwise tail-call `sum_to_four(i+1,s+i)`. Admit the initial state (1,0). No suspended body remains after the call. The invariant is

- 1 ≤ i ≤ 4;
- s=i(i−1)/2;
- remaining turns n=4−i.

The test `i=4` is exactly the test n=0. If n>0, the next index lies within the domain and
s+i=i(i+1)/2, which is the invariant for i+1. The new remaining count is 4−(i+1)=n−1. At n=0, s=6. The sequence is (1,0) → (2,1) → (3,3) → (4,6). Three positive turns, four tests.

For a concrete application of the *conditional* pricing claim, take these illustrative specifications of independently established exact child prices. They are not prices given by WORDS.md.

- Top entry with already admitted initial state: [1,0]; no extra initial computations.
- Test event T: [2,0] at each visit.
- Index argument event I: [4,bits(i+1)], with bits the ordinary positive binary width.
- Accumulator argument event A: [5,bits(s+i)] for these positive arguments.
- Tail call event K: [1,0], once per positive visit. I precedes A precedes K; neither argument has another paid event under these illustrative hypotheses.
- Returning event R: [1,0], only at n=0; it returns the obtained accumulator without fresh construction.

Assume all these prices are actually proved at their event granularity and the run has no scheduled stop.

| Visit of test | State | n | T | I | A | K or R | Turn total |
|---|---|---:|---|---|---|---|---|
| 1 | (1,0) | 3 | [2,0] | [4,2] | [5,1] | [1,0] K | [12,3] |
| 2 | (2,1) | 2 | [2,0] | [4,2] | [5,2] | [1,0] K | [12,4] |
| 3 | (3,3) | 1 | [2,0] | [4,3] | [5,3] | [1,0] K | [12,6] |
| 4 | (4,6) | 0 | [2,0] | — | — | [1,0] R | [3,0] |

Loop price [39,13], with entry [40,13]. Both axes cover the full execution at precisely [40,13]; prediction returns 6. The sum counts call fees exactly three times, not at body entry in addition. If the same example is entered by another caller rather than supplied directly, add its actual independently proved argument and call costs instead of silently using the top-entry assumption.

### First unpaid stops

1. Grant [17,13]. Entry and first turn pay [13,3]. Second test pays [2,0], leaving [2,10]. Next is I at visit 2 (cost [4,2]); work fails. The funded trace has exactly the same next event I#2. No second accumulator or call event occurs. C is sufficient even though the example need not expose its exact size before the failed work check.
2. Grant [40,5]. Entry and first turn pay [13,3]. Second test and index argument pay [6,2], giving cumulative [19,5] and remaining [21,0]. A#2 needs [5,2]; work covers it but construction cannot. The first unpaid event is A#2, exactly the next fully funded event. No second call or test of the successor is reached. The lemma alone does not tell me how an intermediate work reservation is recorded or released, or which exact phase labels are emitted.

## What I would need clarified to actually use this

- Is the entry premise a guarantee of actual admission and the supplied starting state, or does it separately owe an admission proof? The text only says the entry supplies the invariant.
- Are test/argument/return price results exact totals over potentially several paid events or exact event traces? Summed totals establish affordability of a completed path, but cannot by themselves locate a first unpaid inner event. For example, an argument summarized as [5,2] could split into [2,0] then [3,2] or [4,1] then [1,1]. These split traces yield different first unpaid sites at a small allowance.
- For a first-unpaid-site theorem, the actual evaluation order, occurrence-to-site mapping, visit-count convention and any dependency of quotes on available allowance must be fixed; the funded path's next site/visit must remain the next site/visit under insufficient allowances. The word formulation doesn't give the exact counter/trace machinery.
- The statement's clause that “construction can still be an interval before a look” makes first unpaid *site/visit* plausible without exact unpaid construction deficit. It does not tell us which exact interval, whether it encloses or equals attainable widths, or which observations record it.
- The countdown proof cannot be manufactured by assuming the desired number of calls. In this example an erroneous i'=i with unchanged state violates n'=n−1 since n=4−i. An erroneous price for A similarly violates an independent price premise. More generally, a constant index alone is not evidence of nontermination if a different state component really supplies a strictly decreasing measure; the final sentence about a non-growing index should be read relative to the selected invariant/measure, not as a universal exclusion of all tail loops with constant indices.
- Without the precise tariff/semantics page, my numerical example is an abstract conditional application, not execution evidence. It yields a checkable invariant, exact summed illustrative prices, and discriminating first-stop predictions when events really have the assumed granularity.
