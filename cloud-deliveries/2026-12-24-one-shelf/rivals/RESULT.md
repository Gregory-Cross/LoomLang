# Honest rivals, edition 3 (a3b-pair): primes below N and Pell

All measured with S/loom-linux/evaluator through loomkit.run (ordinary observer). Written blind: no count-flow-shelf, examples/18, edition-3/4 program folders or primes3.py opened.

## Rival A: primes below N (a.py -> a.json; a-table.json)

a.json (algorithm, no table except answers for N < 10): sieve of the odd numbers on a chain of cells c.0 struck / c.1 candidate / c.2 end.
N -> binary digits -> chain of N//2 candidate cells by doubling. For each prime p = 2i+1 (found by walking the chain), one tail pass copies the chain onto an
accumulator (reversed), steps with a unary counter of p cells, skips the first i-1 multiples and strikes from p*p on; a second walk turns it back and finds the next prime.
A pass that reaches the end before p*p counts the candidates (+1 for 2). Matching is free, so all control is in rule heads; the only arithmetic is the binary digits of N and the final count.

| input N | work | construction | record lines | record bytes |
|---|---|---|---|---|
| 300 | 23,315 | 5,177 | 16,923 | 58,169,111 |
| 1000 | 105,254 | 24,846 | 83,430 | 288,947,689 |
| 4000 | 637,765 | 154,385 | 529,895 | 1,850,054,321 |

a-table.json: the same program behind a literal tuple of answers for N < 4096 (`get` on a literal costs 2 + bits(N)): N = 300 / 1000 / 4000 cost 15 / 16 / 18 work, 0 construction, 8 lines, ~17 KB.
CAVEAT: on edition 3 a table literal costs 1 work whatever its size, so any price claim for a bounded test range is beaten by a table; compare edition 4 programs with a.json (the algorithm), and treat a-table.json as the degenerate floor.

Tests: a.json and a-table.json each against Python for every N 0..200 and N = 300, 1000, 4000: 204 runs each, 0 wrong.

## Rival B: Pell (b.py -> b.json)

b.json is the shelf program with two changes. (1) mul replaced: the smaller factor y drives; powers of two up to y are listed, then from the top the sum is doubled and x added where y has the digit
(the original's ladder doubles both factors and returns tuples). Every mul call in the original gets two naturals (isnat checks or values built from them), so any exact product gives identical answers.
(2) in finish, add(mul(p,p), mul(p,p)) and add(mul(p,q), mul(p,q)) compute each product once: twice(mul(p,p)). No check removed, so it accepts/rejects exactly as the original.

| input | program | work | construction | record lines | record bytes |
|---|---|---|---|---|---|
| input-1 (d=2) | original | 5,445 | 433 | 1,151 | 3,083,579 |
| input-1 | b.json | 4,453 | 303 | 1,073 | 2,948,414 |
| input-2 (rejected) | original | 5,401 | 429 | 1,141 | 3,060,937 |
| input-2 | b.json | 4,409 | 299 | 1,063 | 2,925,676 |
| d=109 large | original | 145,305 | 15,316 | 15,471 | 44,424,031 |
| d=109 large | b.json | 104,658 | 9,926 | 15,541 | 46,351,143 |

So b.json beats the original by 28% work / 35% construction on the large input, but only modestly; record lines are about equal and bytes 4% higher there.

Tests: input-1, input-2, large: same answers. Random/mutated agreement (tb.py, d from 2 to 120, non-squares; correct certificates and mutations: x or y off, a period entry +-1, a row dropped or doubled, a0 +-1, the second solution): see the counts below.

## What I tried that was worse or unfinished
- A: a first sieve copying the chain by non-tail recursion: correct to 300, but the record grew (113 MB at N=300, too slow at 4000); the tail version with turn-back walks has fewer bytes per run time.
- A: a wheel-30 design with 8-bit masks per block and unary block counters (more code, not finished in the time box); likely several times cheaper than a.json, not delivered.
- B: mul replacement alone: large input 131,663 work (13,334 construction, 17,099 lines); adding the finish de-duplication gives 104,658.
- B not tried: product by chains of digits, dropping redundant isnat/length checks, sharing products between rows.

### Random/mutated agreement counts (final b.json vs original, seeds 11 and 12, `python3 tb.py b.json SEED 150`)
300 inputs, 0 disagreements. By the original's answer: 46 accepted (pell.0: 45 correct certificates, 1 'mutation' of y that the clamp to y >= 1 left unchanged), 254 rejected (truth.0):
x off 35, y off 41, period entry +-1 43, row dropped/doubled 30, period doubled 39, a0 +-1 32, second solution 34. The program-level failure kinds (No rule fits, stops) did not occur in these inputs.
(An earlier run against the mul-only variant was stopped before its counts; not counted.)
