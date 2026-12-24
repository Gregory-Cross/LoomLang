# The two incomplete pairs, and the report before entry

All SOURCE, run here. **Each is what 0606 says it is, and both pairs are now complete and the same.**

## The pairs

0606 ended each child after 60 s. The compiled side was ended too, although it needs under a second for the prime: in a pair it waits for the evaluator, line by line.

| Pair | 0606 had when it stopped | Here, without the cap |
|---|---|---|
| prime of 200 digits, evaluator | 46,566,439 bytes, 15,985 lines | whole: 69,944,614 bytes, 24,029 lines, 71 s in the pair |
| the same, compiled | 60,880,616 bytes, 20,920 lines | whole, **the same bytes**, 0.55 s of CPU |
| primes below 16,384, evaluator | 115,374,362 bytes, 20,410 lines | whole: 200,746,269 bytes, 35,381 lines, 94 s; answer 1900 |
| the same, compiled | 126,841,358 bytes, 22,390 lines | whole, **the same bytes**, 3.4 s of CPU |

Each of the four pieces, by 0606's own length and digest, is the beginning of the whole record ([results/prefixes.txt](results/prefixes.txt)). So nothing was wrong with the runs but the cap. The whole digests are the ones 0606 logged for its compiled-only runs: `72cfa6e4…` for the prime, `c41a494b…` for the sieve.

Its report says "All 15,985 common complete lines agree". That is right, and it rightly claims nothing about the rest.

The third, primes below 65,536, was NOT RUN as a pair by 0606. See the end of [RUNS.md](RUNS.md) for what I have of it.

## The report before entry

The start `binary-4-sat` with the observer `linked-exact` asks to observe the site `s0` of `main`. That site is a `case_of`, the root of the definition. E3-d: "A known let, analysis or non-entry definition's entry is structural", and the table gives such a selection one ground, *admission, structural-selection*, with the locus `selection(selection)`. So a report of one line and exit 0 is due, and no run.

Both sides print it, 323 bytes, the same: `"cause":"structural-selection"`, `"locus":{"kind":"selection","selection":["main","s0",1]}`. With the observer `ordinary` the selection doesn't matter ("Ordinary ignores selection faults after syntax"), and the program runs: here too.

So it isn't a fault of the compiler. It is a slip in 0606's start (`entry_selection=False` in its `generate.py`), as its erratum says. It counts it apart from the 41 normal pairs, as it should. It isn't one of the kept tests: edition 4's set has such reports already.
