# When is compiling worth it?

Compile a stable program you'll run repeatedly, especially long
arithmetic. For tiny one-off inputs, the evaluator avoids the build.

Same complete records, isolated counting-pipe timing:

| Case | Evaluator | C |
|---|---:|---:|
| Proth, 50 digits | 2.000s | 0.244s |
| Triangular number, 1001-digit input | 0.953s | 0.017s |
| Binary equations, 64×64 | 1.150s | 0.411s |
| Primes below 1000 | 1.075s | 0.337s |

First shared-runtime build1.27s; warm case-build median0.34s.
The record stays the same size. The 200-digit compiled Proth
returned in0.858s, and compiled sieve16384 in5.069s; their
reference pairs capped, so these aren't full-record checks.
Sieve65536 capped too. These are direct Linux author runs,
not installed Windows claims. A tested public Linux recipe
and reconciled reference source markers are still needed.
