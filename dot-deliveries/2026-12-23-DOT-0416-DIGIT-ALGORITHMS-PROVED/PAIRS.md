# Frozen finite controls and division correction case

SOURCE source digit algorithm: 0407 nat7.c:104–125; INFERENCE expected control values with kernel witnesses in Faults.lean. All are mathematical tests, not C executions.

| Inputs | Correct output | Wrong version | First lost obligation |
|---|---|---|---|
| 0,1 (AND) | 0 | OR: 1 | Bitwise truth table at position zero |
| 3,3 (product) | 9 | Ignore carry after sum: raw low bits yield 5 | Position k=1 sum2 requires carry1 |
| s=1,d=3,next bit=1 | (take1,remainder0) | strict d<z: (take0,remainder3) | Strict remainder bound (equality must subtract) |
| dividend19,divisor3 | (6,1) | Not a mutant; exercises trial digit down-correction | See trace |
| dividend5,divisor0 | (0,5) | not Euclidean inequality | Stipulated zero row |

Binary trial quotient at most one because current remainder s<d and input bit≤1 imply z=2s+bit<2d. Starting with guess1, correct downward to0 iff z<d; otherwise1 is exact. Actual C compares before subtracting, never physically subtracts then adds back. For 19=10011₂, 3=11₂, a=5,b=2,B=3,K=4, preload prefix1. 

| k | input bit | old s | trial z | decision | new remainder |
|---|---:|---:|---:|---:|---:|
| 3 | 0 | 1 | 2 | 0 (trial 1 too large) | 2 |
| 2 | 0 | 2 | 4 | 1 | 1 |
| 1 | 1 | 1 | 3 | 1 (equality) | 0 |
| 0 | 1 | 0 | 1 | 0 (trial 1 too large) | 1 |

Digits 0110₂ give6, 19=3×6+1. Faults.lean's correction19 is checked by kernel decision. Suggested C tests also 2^32−1 / 2^31, 2^32 / 2^31, (2^64−1)/(2^32+1) to cross packed-limb boundary; C run NOT RUN in this card.

The well-known multidigit estimate/correction problem of Algorithm D is not this algorithm. For illustration only, base10 450/59 can estimate floor(45/5)=9, then decrement twice to7 since 9×59>450 and 8×59>450, 7×59≤450. That is not an input exercising a multi-digit guess in nat7.c. No Algorithm D theorem or test coverage claimed.
