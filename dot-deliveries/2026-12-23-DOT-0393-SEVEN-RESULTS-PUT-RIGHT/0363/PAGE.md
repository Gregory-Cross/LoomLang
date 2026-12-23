# Seven bits that can fix one wrong bit

A binary code is a set of bit strings. We use a *linear* code, where XOR of two allowed words is allowed.
Its generator rows are words you may XOR together. This one is Hamming's length-seven code:

```
1110000
1001100
0101010
1101001
```

Positions are 1 through 7 on this page (the checker indexes them 0 through 6).
The four data positions 3, 5, 6, 7 each own one pivot, giving 16 distinct words.
Distance between two strings is how many positions differ. Here the minimum distance is 3.

## Check a word by hand

Assign each position its three-bit binary number:

```
position: 1   2   3   4   5   6   7
column:  001 010 011 100 101 110 111
```

The XOR of columns at positions where a word has a 1 is its *syndrome*.
All four generator rows have syndrome zero, hence every word formed from them has syndrome zero.
Take `1110000`: 001 XOR 010 XOR 011 = 000.
No one nonzero column is zero, and XOR of any two distinct columns is nonzero.
Therefore no nonzero codeword has weight 1 or 2. The first row weighs 3. Distance is exactly 3.

Now suppose `1110000` was sent and position 5 flipped: received `1110100`.
The new syndrome is 001 XOR 010 XOR 011 XOR 101 = 101, binary 5.
Flip position 5 back: `1110000`. This corrects any one flipped bit in this code.
It does not promise recovery if two or more positions were wrong.

## Two ways Loom checks this proof

A certificate contains the generator table, proposed distance, a word and its generator coefficients,
and evidence of a lower bound. The first checker sees all 16 XOR combinations; repeated rows in other
codes can repeat words and even give zero. The stronger checker checks a parity table and distinct
syndromes for the empty set and each singleton. Neither trusts a claimed weight or dimension.

For this example `reader/hamming-plain.json` and `reader/hamming-strong.json` are exact E3 starts.
The independent reader's Linux evaluator returned `code.0` / `code.2` at W35044/C2163 and W40259/C2475.
Work and construction are exact logical meters, not seconds or memory. Here strong is slightly dearer.
At Hamming length15 the modeled full enumeration costs W6699095; strong systematic proof W177789.
Strong Hamming15 also finished physically; plain Hamming15 hit the stream cap. Not a speed claim.

## What if someone claims distance four?

The same first row is a verified smaller word, so it refutes that claim.
`reader/hamming-false-distance.json` refuses the false exact certificate (`truth.0`).
`reader/hamming-too-large.json` accepts the explicit smaller word (`code.1`).
`reader/hamming-false-syndrome.json` refuses a changed syndrome. The independent reader ran all three.
`code.3` means a one-word code, with no nonzero minimum. None of the other tags proves distance.
A stop or missing result is unknown, not proof of correctness, falsity, or distance.

See REPLAY.md for bounded Linux reproduction; Windows, other evaluators and larger raw logs are not qualified.
The checker is a finite mathematical example, not an error-correction service or general distance solver.

SOURCE: R. W. Hamming, *Error Detecting and Error Correcting Codes* (1950), Tables II and III,
https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf, read 2026-12-23.
INFERENCE: the column calculation and correction above. PROPOSED: the explicit E3 evidence format.

**Limit of stronger evidence.** `strong` is not a standalone lower bound of d without the root witness. If d is even and the code has an odd-weight word, no q=1,2,4 certificate of this strong kind exists. Mode4 cannot certify even d. The plain exhaustive method remains available for any code with nonzero words; rank/dimension is not certified by these result tags. See corrected proofs and ERRATUM.
