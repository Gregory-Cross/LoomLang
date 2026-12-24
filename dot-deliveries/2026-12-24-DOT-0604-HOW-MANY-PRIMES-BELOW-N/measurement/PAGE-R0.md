# How many primes are strictly below N? E4 shelf programme

The input is a natural N. A complete natural answer is the count of primes **strictly below** N. It is not a list of primes, a proof that an arbitrary large number supplied separately is prime, or an assertion that the host ran at a given speed.

## Run it
Keep this measurement folder together, with program.json, trial.json, start.py, measure.py and run-own.py. Use the exact regular Linux E4 reference evaluator at the public base plus last-lines-four series patch1; see COMMANDS.md/SOURCE-MATCH.log. Supply the actual evaluator path and an existing shared build lock path (same lock as other workers):

    python -B run-own.py 30 /path/to/evaluator /path/to/shared.lock

You should see complete:true and result:"10". The ordinary observer's stream is hashed and discarded, with selected accounting checked, actual debit/record bytes/seconds and public projection reported. 4GiB evaluator VM,60s time plus2s kill,2GiB stream,8MiB line. A timeout or other incomplete run does not answer the question. Change 30 to a natural of your choice. Add --trial to use a separate, honest trial division programme on the same evaluator and grants. Default grant 10^15 on both coordinates; --grant W C overrides. 
   
## By hand: do the N=30 case without a machine
Number bits from zero. Initialise a bit for every number 2 through29, with 0 and 1 clear. For p=2,3,4,5 (since their squares are <30) strike all multiples 2p,3p,... below30. You may cross out an already-crossed number again. At p=6, 36>=30 so stop. Write the remaining numbers and count them. Explain why none of the remaining numbers is composite and why no prime was crossed out; in particular, p itself is never struck by its own mask. Try N=2, where strict below gives zero.

The programme represents the set in a natural number rather than a host list. To make a multiples mask for p, start bit0=1 with span p. Doubling by OR with a copy shifted by span doubles the coverage until it includes N positions. Shift by 2p (not p) to leave p itself alone, then AND with an all-N-ones mask to discard positions outside the set. XOR with all-N-ones flips only those N bits; AND with current survivors clears the selected multiples. Checking all integers up to √(N−1), including redundant composite divisors, is simpler than maintaining a second prime set. Any composite k<N has a divisor 2<=p<=√k, and is a multiple at least 2p. Every strike is composite; the survivors are precisely the primes, including 2.

Popcount: combine adjacent 1-bit fields into counts in 2-bit fields; combine adjacent 2-bit counts into 4-bit fields and so forth. The low-half field mask repeats h ones followed by h zeroes; AND the value with it, and AND the value shifted right by h with it. Add to combine both halves. Doubling h until h>=N leaves one total count. No carry crosses field boundaries, since each combined count <=2h and fits in 2h bits for h>=1. Zero-padding beyond N is harmless. See the mathematical proof and exact programme theorem for standing.

## Price, evidence, and limit
The hand table compares three mask generation methods (geometric-series division; repeated doubling; one shift per included multiple). None uses a host oracle in its execution. Doubling wins at scale in logical work, not necessarily record bytes or actual wall time. Exact numeric subtotal forecast is not a complete interpreter invoice. Sufficient typed-N allowance formula is in ALLOWANCE.md (hand bound), and physical limits remain separate. Known table values for composite decimal powers are π(100)=25, π(1000)=168, π(10000)=1229, π(100000)=9592, π(1000000)=78498 (Oliveira e Silva 2006, Table IV, https://sweet.ua.pt/tos/bib/5.4.pdf#page=8, accessed 2026-12-24). Since the argument is composite, ≤N and <N counts coincide. Independent oracle and actual complete records are reported separately; don't quote a timed out case as successful.

Other exact set computations can be packed similarly: intersection, union, complement within a finite universe, periodic masks and inclusion/exclusion. The gain depends on actual bit-width tariffs, representation sizes, and record emission, not merely number of arithmetic expressions.
