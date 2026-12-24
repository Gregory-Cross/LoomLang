# The runs

SOURCE unless marked. Four processors (Xeon, 2.1 GHz), Ubuntu 24.04, GCC 13.3 with `-O0` as in the pinned recipe, OCaml 4.14.1. Both sides built here: the evaluator `9100782e…`, the C text from main with the eight patches. 0606 had GCC 14.2 and an evaluator of its own build, `72af4fbb…`, from the same 22 source files.

## 1. The same record?

**Yes, in every pair.** The two streams are compared block by block as they come, then by length, lines and SHA-256; both must end with exit 0 and say nothing on standard error, and the compiled program must have given back every block. [tools/again.py](tools/again.py).

| What | Pairs | The same |
|---|---:|---:|
| 0606's starts, each with both observers, its corrected start and its reader's too ([results/panel-0606.jsonl](results/panel-0606.jsonl), [large.jsonl](results/large.jsonl), [extra.jsonl](results/extra.jsonl)) | 80 | 80 |
| my own inputs, both observers ([results/mine.jsonl](results/mine.jsonl), [mended-200.jsonl](results/mended-200.jsonl)) | 50 | 50 |
| together, 65 starts: 60 of the eight programs, 4 of 0606's ninth (`p13`), 1 of its reader's | 130 | 130: 3,888,026,358 bytes, 1,160,119 lines |

One of the 80 is the report before entry ([INCOMPLETE.md](INCOMPLETE.md)).

0606 logged the digest of each complete stream, of both sides, with another GCC and another build of the evaluator. All of them are the digests that I got: [results/against-0606.txt](results/against-0606.txt).

**My inputs** ([tools/mine.py](tools/mine.py)): eight programs, at two sizes or more, the prime program and the binary equations in their mended form. The numbers are my own but for the primes marked "same". The answers were worked out in Python in another way: primality by Miller-Rabin, networks by trying all inputs, the count by testing each number. All answers are right, also the three that must be a no ([results/mine.md](results/mine.md)).

**Does the comparison see a fault?** Four planted ones in the C text (a lost carry, a price one too high, a length one too high, a block not given back): all four seen, the clean one passes ([results/faults.txt](results/faults.txt)).

## 2. The prime of 200 digits

| Program | Observer | Bytes, lines | SHA-256 of both streams |
|---|---|---|---|
| as delivered (0595, 0606) | ordinary | 69,944,614; 24,029 | `72cfa6e4d3f4b883e0d6e229cb0dfb1d34242aeca71d028dc07c2c74c6b5b7f2` |
| | linked-exact | 70,040,804; 24,029 | `4433ce66e8dc425693a1321d1c37d9a4f6e1c39adcff7d776d6070040292b962` |
| mended, 16-proth-prime | ordinary | 72,227,317; 24,029 | `bdf4f750f4fad888f4e6143ac12df01cc2ec83458f91710b446ba726e9310b79` |
| | linked-exact | 72,323,507; 24,029 | `c6f89452bb6863c860c9325dc7733fdac1eb2ffd53da1f2543ec1d66d783a82e` |

Both sides, whole, the same, answer 1. The first digest is also what 0606 logged for its compiled-only run. The mended program's record differs from the older one's since its names are others.

## 3. The seconds

Five runs each, one at a time on cores of its own, the record to a pipe whose reader only counts and to a file on the disk. Median (least–greatest), in seconds of wall time, the start of the program included, the build not. The machine is a virtual one and other jobs ran on its other cores, so a tenth or two of difference means nothing.

| Start | record, MB | evaluator, pipe | compiled, pipe | evaluator, file | compiled, file | compiled, nothing kept | gain, pipe | gain, file |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 16-same-50 | 17.29 | 1.44 (1.37–1.79) | 0.172 (0.163–0.213) | 1.34 (1.14–1.93) | 0.0912 (0.0736–0.105) | 0.0848 (0.0829–0.103) | 8.4 | 14.7 |
| 16-prime-60 | 21.83 | 2.37 (2.32–2.91) | 0.195 (0.183–0.253) | 2.37 (2.22–2.53) | 0.105 (0.0954–0.127) | 0.144 (0.0968–0.147) | 12.2 | 22.6 |
| 16-same-100 | 34.92 | 8.45 (8.07–10.7) | 0.291 (0.199–0.34) | 8.38 (7.81–10.4) | 0.192 (0.154–0.214) | 0.173 (0.135–0.23) | 29.0 | 43.6 |
| 17-solution-40 | 22.94 | 0.512 (0.464–0.606) | 0.174 (0.112–0.192) | 0.47 (0.433–0.608) | 0.13 (0.102–0.147) | 0.116 (0.0929–0.157) | 2.9 | 3.6 |
| 17-solution-200 | 139.37 | 3.34 (2.97–3.55) | 1.28 (1.24–1.35) | 3.49 (2.66–3.56) | 0.738 (0.696–1.09) | 0.831 (0.732–1.25) | 2.6 | 4.7 |
| 17-none-200 | 34.68 | 0.967 (0.803–1.01) | 0.266 (0.203–0.27) | 0.787 (0.722–0.989) | 0.238 (0.17–0.255) | 0.217 (0.16–0.221) | 3.6 | 3.3 |
| sort-5 | 12.08 | 0.306 (0.295–0.364) | 0.0855 (0.0743–0.0971) | 0.298 (0.274–0.348) | 0.0801 (0.0707–0.088) | 0.0725 (0.0632–0.0764) | 3.6 | 3.7 |
| sort-9 | 56.88 | 1.61 (1.43–1.67) | 0.434 (0.324–0.64) | 1.46 (1.28–1.63) | 0.315 (0.282–0.414) | 0.356 (0.279–0.361) | 3.7 | 4.6 |
| 03-small | 0.03 | 0.0039 (0.0035–0.0045) | 0.0015 (0.0015–0.0018) | 0.0038 (0.0033–0.0039) | 0.0016 (0.0014–0.0019) | 0.0016 (0.0015–0.0017) | 2.6 | 2.4 |
| 03-wide | 0.04 | 0.0812 (0.0687–0.0825) | 0.0024 (0.0021–0.0036) | 0.0783 (0.0518–0.0802) | 0.0022 (0.002–0.0026) | 0.0019 (0.0017–0.0022) | 33.8 | 35.6 |
| 08-1009 | 10.01 | 0.282 (0.233–0.299) | 0.08 (0.0774–0.109) | 0.265 (0.231–0.325) | 0.073 (0.07–0.0876) | 0.0638 (0.0621–0.0657) | 3.5 | 3.6 |
| 08-1000000007 | 44.33 | 1.19 (1.15–1.23) | 0.287 (0.26–0.293) | 1.11 (0.986–1.34) | 0.313 (0.26–0.348) | 0.267 (0.232–0.308) | 4.1 | 3.5 |
| 10-pell-13 | 3.16 | 0.0978 (0.092–0.11) | 0.0246 (0.0231–0.0275) | 0.0978 (0.0829–0.112) | 0.0221 (0.0198–0.0254) | 0.021 (0.019–0.024) | 4.0 | 4.4 |
| 10-pell-109 | 8.30 | 0.262 (0.222–0.292) | 0.0687 (0.0598–0.0749) | 0.256 (0.221–0.275) | 0.0643 (0.056–0.0685) | 0.0569 (0.0509–0.0594) | 3.8 | 4.0 |
| 12-degree-5 | 3.48 | 0.111 (0.097–0.138) | 0.0375 (0.0274–0.0404) | 0.101 (0.0835–0.133) | 0.0266 (0.02–0.0409) | 0.0271 (0.0207–0.0367) | 3.0 | 3.8 |
| 12-degree-30 | 18.50 | 0.565 (0.432–0.582) | 0.184 (0.176–0.202) | 0.432 (0.323–0.497) | 0.137 (0.111–0.144) | 0.123 (0.104–0.128) | 3.1 | 3.2 |
| sieve-500 | 20.73 | 0.583 (0.56–0.695) | 0.158 (0.123–0.21) | 0.497 (0.445–0.563) | 0.153 (0.12–0.158) | 0.136 (0.11–0.153) | 3.7 | 3.2 |
| sieve-5000 | 85.99 | 5.49 (5.31–6.31) | 0.805 (0.731–0.86) | 5.7 (5.22–6.07) | 0.784 (0.67–0.811) | 0.636 (0.599–0.73) | 6.8 | 7.3 |
| p03-1001digit | 0.07 | 0.878 (0.792–0.898) | 0.0038 (0.0032–0.0041) | 0.895 (0.835–0.914) | 0.0035 (0.003–0.0038) | 0.0033 (0.0028–0.0036) | 231.2 | 255.7 |
| 16-same-200 | 72.23 | 79.8 (65.6–95.2) | 0.465 (0.413–0.719) | 78.1 (76–79.6) | 0.378 (0.341–0.709) | 0.401 (0.316–0.7) | 171.5 | 206.4 |

**Making the program** comes before that: 0.03 s for the C text and 0.9 s for GCC (medians of 24 builds). One build does for many inputs ([results/reuse.txt](results/reuse.txt)). So a single small run is slower compiled than not.

### Where the time goes

**On the compiled side nearly all of it is the record** ([results/shares.txt](results/shares.txt), a sampler on 20 runs each; [tools/shares.py](tools/shares.py)):

| | prime, 50 digits | prime, 200 digits | equations, 40 unknowns | primes below 5,000 | primes below 16,384 |
|---|---:|---:|---:|---:|---:|
| arithmetic | under 1 % | 1 % | under 1 % | 1 % | under 1 % |
| making the text of the record, with copying in the C library | 82 % | 80 % | 84 % | 70 % | 34 % |
| turning long numbers into decimal digits for the record (`m1_nat_decimal`) | 1 % | 5 % | under 1 % | 19 % | **61 %** |
| handing the text to the system | 8 % | 8 % | 10 % | 5 % | 2 % |
| accounts, holders, calls | 7 % | 6 % | 6 % | 6 % | 2 % |

The start is 2 ms, about 1 % of the run at 50 digits and less at 200 ([results/starting.txt](results/starting.txt); the evaluator's is 4 ms). So the arithmetic of the certificate takes some milliseconds of the half second. INFERENCE: whoever wants it faster has to look at how a line is written, not at the products.

**One place grows faster than the rest.** `m1_nat_decimal` divides the whole number once for each nine digits, so twice the digits cost four times. The sieve holds numbers of as many binary digits as its limit, and there it takes over: 0.8 s for 5,000, 3 s for 16,384, 65 s for 65,536 (775 MB of record, answer 6542, compiled side alone). It gives right digits; it is only slow. 0606's cap of 60 s missed the end of that run by five seconds.

**On the evaluator's side it depends on the numbers.** Its time follows a sum of two parts well enough (a fit to 19 starts, [results/model.txt](results/model.txt)): about 0.027 s for each MB of record, and about 0.09 s for each million units of work. For the 200-digit prime that is 2 s for the record and all the rest, a minute and more, for the 585 million units of work. INFERENCE: it goes through each binary digit of each operation, which is what makes it the reference; the compiled program takes 32 digits at a time. For the compiled side the same fit gives 0.008 s for each MB, and nothing that can be measured for the work. Both formulas fail where numbers have thousands of digits and are printed often, as in the sieve above 5,000: there both sides need several times as long.

### So how does the gain change?

- **With the size of the numbers: strongly.** The same prime program: 8 times at 50 digits, 29 at 100, about 170 at 200. The evaluator's time grows with the cube of the digits, the compiled one's with the record, whose length only doubles. The sum up to 10^1000, one product of long numbers and 11 lines of record: 230 times.
- **With the number of steps: hardly.** Both sides grow alike. Binary equations with 40 and 200 unknowns, 8,691 and 51,331 lines: 2.9 and 2.6 times. Pell, the prime tree, sorting, polynomials, all with small numbers: 3 to 4 times.
- **To a file it is a little more than to the pipe**, as the pipe's reader has its own cost: 14.7 for 8.4 at 50 digits.

**For comparison, not a race:** Python's `pow` does the same power for 200 digits in 1 ms. What takes half a second here is the 72 MB record that says what each step cost.

### One honest sentence

> A program that checks a certificate for a 200-digit prime takes about half a second when compiled and more than a minute in the reference evaluator, and both write the same 70-megabyte record, byte for byte; with small numbers the gain is only three- to fourfold, and making the compiled program takes a second first.

Its limits: Linux, one machine, a trial build with ordinary GCC, edition 4 not frozen, eight programs and 60 starts of theirs, and nothing proved about the compiler. It *checks* a certificate; finding one isn't in the time.

## 4. Not a fault, but met

The evaluator needs 63 to 95 s for the 200-digit prime here. `linux-quickstart.py run` ends a run after 60 s, `examples/run.py` after 30 s and refuses the allowance. So a visitor who wants to see the comparison can't do it with our own commands (RUNS.md on the branch `claude/cloud-2026-12-24-proth-and-parity` says the same).

## 5. Primes below 65,536

0606 had no pair here, only a compiled run that its cap cut. **The compiled program alone, whole** ([results/sieve-65536-alone.json](results/sieve-65536-alone.json)): answer 6542, which is right; 775,041,997 bytes, 75,228 lines, SHA-256 `eaaa12e59425dd6153702644e455ba6fc5e6656051dbd52dbe564d327d21d644`, 65 s, all blocks given back.

**The pair isn't complete, and so it is no agreement.** I ended the evaluator after 13 minutes, when it had written 253,092,632 bytes, 26,690 whole lines; all of them are the compiled program's. INFERENCE: it would have needed some 40 minutes. It isn't among the 130 pairs.
