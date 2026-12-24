# Programs that hurt without integers, each written with and without them

Author's measurements, 2026-12-24, with two builds of the reference evaluator: `a4-pair` (edition 4) and the trial profile `trial-integers` of [PAGE.md](../PAGE.md). They are evidence for a decision and accept nothing.

```sh
python3 check.py BASE4 TRIAL     # two folders with a built evaluator; about 45 seconds
```

`check.py` builds every start, runs it, tests the answer in Python (not against the other variant), and compares answer, price and size with [answers.json](answers.json). Without TRIAL it says NOT RUN for the variants with integers. Everything was run: 143 runs over 15 variants, no finding. Besides, 100 small random inputs for each program but `cert` ran on all its variants, 1300 runs, with no wrong answer; they are not kept here.

## What is here

- [starts](starts): one start document for each variant, with the first input. The other inputs are in the builders.
- [loom.py](loom.py) turns Python expressions into a start. [signs.py](signs.py) has the arithmetic on signs.
- [euclid.py](euclid.py): x, y to ⟨g,s,t⟩ with s·x + t·y = g ≥ 0. All variants carry only s, and take t = (g − s·x)/y at the end.
- [det.py](det.py): Bareiss elimination. A pivot row k places down is moved up by k swaps of neighbouring rows.
- [walks.py](walks.py): Bellman-Ford over a list of edges, points counted from 0, always n − 1 rounds and one that looks for a negative cycle.
- [cert.py](cert.py): the certificate checker of [examples/09](../../../examples/09-shortest-walk/README.md), as it is and ported.
- [bits.py](bits.py): low digits, shift and parity of a negative number.

**The sign without integers.** A number n ≥ 0 is the natural n; −m is the case `minus.0(m)`, m > 0. So a number that isn't negative costs nothing extra, and the patterns of a rule tell the signs apart for free. The other choice, a pair ⟨p,q⟩ for p − q, was measured for `walks`: it costs 1.4 to 2 times as much as the case on the four inputs below. `without` always means the case, except in `cert`, whose example uses pairs.

## Prices

Work with integers = 100 in the fifth column. Sites, definitions and bytes (of the member `program` as compact JSON) belong to the variant, not to the input.

| Program | Input | Variant | Work | Work, with = 100 | Construction | Sites | Definitions | Bytes |
|---|---|---|---:|---:|---:|---:|---:|---:|
| euclid | 240,-46 | with | 1898 | 100.0 | 101 | 70 | 4 | 2503 |
| euclid | 240,-46 | with-compare | 2007 | 105.7 | 111 | 73 | 4 | 2348 |
| euclid | 240,-46 | without | 2368 | 124.8 | 140 | 121 | 9 | 4722 |
| euclid | 240,-46 | without-parity | 2282 | 120.2 | 131 | 131 | 8 | 4753 |
| euclid | -89,55 | with | 2631 | 100.0 | 149 | 70 | 4 | 2503 |
| euclid | -89,55 | with-compare | 2831 | 107.6 | 167 | 73 | 4 | 2348 |
| euclid | -89,55 | without | 3219 | 122.3 | 198 | 121 | 9 | 4722 |
| euclid | -89,55 | without-parity | 3056 | 116.2 | 177 | 131 | 8 | 4753 |
| euclid | 32 bits | with | 24479 | 100.0 | 1243 | 70 | 4 | 2503 |
| euclid | 32 bits | with-compare | 25441 | 103.9 | 1289 | 73 | 4 | 2348 |
| euclid | 32 bits | without | 25305 | 103.4 | 1294 | 121 | 9 | 4722 |
| euclid | 32 bits | without-parity | 24742 | 101.1 | 1249 | 131 | 8 | 4753 |
| euclid | 128 bits | with | 349810 | 100.0 | 17508 | 70 | 4 | 2503 |
| euclid | 128 bits | with-compare | 357979 | 102.3 | 17682 | 73 | 4 | 2348 |
| euclid | 128 bits | without | 362257 | 103.6 | 17721 | 121 | 9 | 4722 |
| euclid | 128 bits | without-parity | 356160 | 101.8 | 17552 | 131 | 8 | 4753 |
| det | 3x3 | with | 2538 | 100.0 | 192 | 164 | 10 | 6510 |
| det | 3x3 | without | 2733 | 107.7 | 214 | 225 | 15 | 9489 |
| det | 3x3 swaps | with | 2615 | 100.0 | 197 | 164 | 10 | 6510 |
| det | 3x3 swaps | without | 2719 | 104.0 | 212 | 225 | 15 | 9489 |
| det | 4x4 | with | 8744 | 100.0 | 595 | 164 | 10 | 6510 |
| det | 4x4 | without | 9398 | 107.5 | 663 | 225 | 15 | 9489 |
| det | 6x6 | with | 106368 | 100.0 | 4622 | 164 | 10 | 6510 |
| det | 6x6 | without | 112179 | 105.5 | 4922 | 225 | 15 | 9489 |
| det | 4x4, 64 bits | with | 1105474 | 100.0 | 8899 | 164 | 10 | 6510 |
| det | 4x4, 64 bits | without | 1109793 | 100.4 | 8959 | 225 | 15 | 9489 |
| walks | 5 points, 10 edges | with | 12033 | 100.0 | 976 | 209 | 12 | 7426 |
| walks | 5 points, 10 edges | without | 12695 | 105.5 | 1004 | 241 | 15 | 9052 |
| walks | 5 points, 10 edges | without-offset | 14566 | 121.1 | 1156 | 265 | 18 | 9899 |
| walks | 5 points, 10 edges | without-pair | 18114 | 150.5 | 1473 | 239 | 14 | 8275 |
| walks | negative cycle | with | 4002 | 100.0 | 339 | 209 | 12 | 7426 |
| walks | negative cycle | without | 4295 | 107.3 | 361 | 241 | 15 | 9052 |
| walks | negative cycle | without-offset | 4573 | 114.3 | 378 | 265 | 18 | 9899 |
| walks | negative cycle | without-pair | 5954 | 148.8 | 505 | 239 | 14 | 8275 |
| walks | 8 points, 20 edges | with | 48876 | 100.0 | 4195 | 209 | 12 | 7426 |
| walks | 8 points, 20 edges | without | 51876 | 106.1 | 4299 | 241 | 15 | 9052 |
| walks | 8 points, 20 edges | without-offset | 56674 | 116.0 | 4781 | 265 | 18 | 9899 |
| walks | 8 points, 20 edges | without-pair | 77439 | 158.4 | 7144 | 239 | 14 | 8275 |
| walks | 8 points, 64 bits | with | 111831 | 100.0 | 12127 | 209 | 12 | 7426 |
| walks | 8 points, 64 bits | without | 123565 | 110.5 | 12309 | 241 | 15 | 9052 |
| walks | 8 points, 64 bits | without-offset | 142125 | 127.1 | 13972 | 265 | 18 | 9899 |
| walks | 8 points, 64 bits | without-pair | 247707 | 221.5 | 35235 | 239 | 14 | 8275 |
| cert | input-1 of the example | with | 3010 | 100.0 | 179 | 760 | 28 | 25528 |
| cert | input-1 of the example | without | 3678 | 122.2 | 222 | 823 | 25 | 27208 |
| cert | 5 points, 10 edges | with | 14598 | 100.0 | 879 | 760 | 28 | 25528 |
| cert | 5 points, 10 edges | without | 17981 | 123.2 | 1124 | 823 | 25 | 27208 |
| cert | negative cycle | with | 3518 | 100.0 | 224 | 760 | 28 | 25528 |
| cert | negative cycle | without | 4251 | 120.8 | 275 | 823 | 25 | 27208 |
| cert | 8 points, 20 edges | with | 28302 | 100.0 | 1806 | 760 | 28 | 25528 |
| cert | 8 points, 20 edges | without | 35550 | 125.6 | 2481 | 823 | 25 | 27208 |
| cert | 8 points, 64 bits | with | 45220 | 100.0 | 3144 | 760 | 28 | 25528 |
| cert | 8 points, 64 bits | without | 61515 | 136.0 | 6742 | 823 | 25 | 27208 |
| bits | 13,2 | with | 325 | 100.0 | 20 | 24 | 1 | 709 |
| bits | 13,2 | with-digits | 199 | 61.2 | 15 | 50 | 2 | 1567 |
| bits | 13,2 | without | 174 | 53.5 | 13 | 47 | 3 | 1666 |
| bits | -13,2 | with | 351 | 100.0 | 22 | 24 | 1 | 709 |
| bits | -13,2 | with-digits | 315 | 89.7 | 25 | 50 | 2 | 1567 |
| bits | -13,2 | without | 295 | 84.0 | 25 | 47 | 3 | 1666 |
| bits | -(3^40),20 | with | 7929 | 100.0 | 152 | 24 | 1 | 709 |
| bits | -(3^40),20 | with-digits | 1494 | 18.8 | 234 | 50 | 2 | 1567 |
| bits | -(3^40),20 | without | 1398 | 17.6 | 234 | 47 | 3 | 1666 |
| bits | -(3^160),100 | with | 102068 | 100.0 | 617 | 24 | 1 | 709 |
| bits | -(3^160),100 | with-digits | 5085 | 5.0 | 969 | 50 | 2 | 1567 |
| bits | -(3^160),100 | without | 4791 | 4.7 | 969 | 47 | 3 | 1666 |

Prices of all inputs, among them 0, singular matrices, unreachable points and cycles of negative cost, are in answers.json.

## Where the difference comes from

- **Length.** Without integers there are 73 % more sites in `euclid`, 37 % in `det`, 15 % in `walks`, and 8 % in `cert`, which is long. That is the arithmetic on signs: a definition with four rules for each of sum, product, quotient and comparison, and `diff`, which compares before it subtracts. It is the same few definitions each time, so a longer program would feel them less.
- **Work.** The gain is small: without integers `det` and `walks` cost 0 to 11 % more, and a determinant with 64-bit entries 0.4 % more, since products and divisions cost the same in both and outgrow the rest. What is saved is mostly the comparison before a subtraction. `walks` with 64-bit costs gains most (11 %), because there sums and comparisons are nearly all of the arithmetic.
- **Euclid.** Without integers it costs 16 to 44 % more on small numbers, 3 to 4 % on long ones. A good part isn't owed to integers: `idivmod` by 0 gives `undefined.0`, which a rule recognises for free, so the loop needs no test for 0. `with-compare` does without this trick and costs 2 to 12 % more than `with`.
- **The trick with parity.** The numbers s alternate in sign, so two loops that call each other need no signs at all (`without-parity`). On long numbers it costs 1 to 2 % more than `with`, and less than `with-compare`. It is a fair program, but you have to know the theorem, and the ends still need signs.
- **The trick with an offset.** In `walks` one can add a constant to all distances so that none goes below 0. It didn't pay: the constant is longer than the distances, and finding it and taking it off again costs more than the signs.
- **The checker of example 09.** The port was little work: six of 25 definitions change and three of a few sites come in. The version with pairs costs 20 to 36 % more work. But this compares integers with pairs, not with the cheaper case. How much a checker with `minus.0(m)` would cost was NOT RUN. The unported program gives exactly the prices of the example, 3678 / 222 and 3015 / 181. Its bytes here are fewer than in the example only because sites have shorter names.
- These are the cheapest programs that were found, not proved cheapest. The parts for lists, counters and tuples are the same in each pair of variants, and make the ratios look smaller than those of the arithmetic alone.

## Bits of a negative number

A negative z stands for the endless row of digits of two's complement. `and`, `or`, `xor`, `shr` don't take negatives, and there are two ways round it.

1. **By division**, `with`. `idivmod(z, 2^k)` gives ⟨q,r⟩ with 0 ≤ r < 2^k. So r is z mod 2^k, the low k digits, and q is z shifted right by k with floor: −13 with k = 2 gives r = 3 and q = −4, since −13 = 4·(−4) + 3. Parity is the remainder by 2. One line, no case for the sign. But a division pays for quotient length times divisor length: 102068 work for 254 digits and k = 100.
2. **By the complement**, `with-digits`. If z < 0, then u = −1 − z is a natural, and its digits are those of z turned round. So the low digits are `ones xor (u and ones)` with ones = 2^k − 1, and the shift is −1 − (u shr k). That costs 5085 for the same input. `and`, `or`, `xor` of two negatives go the same way, for example z and w = −1 − (u or v); this last one was NOT RUN.

So the operations aren't missed for what they can do. For long numbers the second way is needed, and here the program without integers is even a little cheaper: its rules see the sign for free, while `icompare` with 0 has a price.

## Planted faults

Each variant is also built with one fault, and `check.py` fails unless a wrong answer comes out. answers.json names the first input that shows it.

| Program | Fault | First seen at |
|---|---|---|
| euclid | g + s·x in place of g − s·x at the end | 240,-46 |
| euclid, without-parity | wrong sign of s after an even number of steps | -12,0 |
| det | a row swap doesn't flip the sign | 3x3 swaps |
| walks | one round too few | 5 points, 10 edges |
| bits | low digits not complemented; `with`: the quotient in place of the remainder | -13,2 |
| cert | the inequality along an edge is read from v to u | 5 points, 10 edges |

The first fault tried for `without-parity`, g added in place of taken off, was not seen by any input: the rounding of the last division hides it. It was replaced by the one in the table, and the input 3,−5 came in, which ends after an even number of steps.
