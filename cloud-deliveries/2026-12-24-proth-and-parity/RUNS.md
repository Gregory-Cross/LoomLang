# The runs

Evaluator: built here from the base of edition 4 (main 8ba9ad83 with the eight patches of last-lines-four) by `reference/ocaml/linux-quickstart.py`, OCaml 4.14.1, Linux; SHA-256 of the binary `9100782e…51fe6e8`. It reproduced programs 08 and 15 of the shelf (MATCH). Each run by `tools/measure.py`: the start as `run.py` makes it, grant 10^12 for both, record streamed and counted, not kept; 4 GiB memory cap. Units: **W** work and **C** construction as the edition prices them; **bytes** and **lines** of the record; **s** wall seconds of one run, with up to two other jobs on the four cores, so rough. SOURCE: [results/runs.jsonl](results/runs.jsonl).

## A beside program 08 of edition 4

"08" is `data/program-08.json` of the E4 folder, the Lucas tree certificate written for edition 4, on the **same n**. The certificates come from [tools/proth.py](tools/proth.py). "author's n" are the primes of 0595 (k = 933 and 939); "mine" have a k of a fifth of the digits.

| n | A: W / C | A: bytes, s | 08: W / C | 08: bytes, s | A/08 W, C, bytes, s |
|---|---|---|---|---|---|
| 50 digits, author's | 9,163,534 / 119,983 | 17,129,488; 1.47 | 36,254,774 / 485,756 | 90,763,666; 6.62 | 0.25, 0.25, 0.19, 0.22 |
| 50 digits, mine (k = 10^10+11) | 10,035,729 / 129,035 | 17,750,864; 1.59 | 48,920,973 / 652,513 | 149,935,251; 10.18 | 0.21, 0.20, 0.12, 0.16 |
| 100 digits, author's | 73,074,319 / 487,567 | 34,592,214; 7.60 | 289,963,966 / 1,982,280 | 170,134,712; 32.15 | 0.25, 0.25, 0.20, 0.24 |
| 100 digits, mine (k = 10^20+33) | 78,873,564 / 519,990 | 35,663,153; 7.89 | 459,854,970 / 3,161,153 | 356,393,728; 51.77 | 0.17, 0.16, 0.10, 0.15 |
| 200 digits, author's | 584,831,793 / 1,966,431 | 71,574,055; 52.86 | NOT RUN | | |

Every price of A equals the formula that Lean computes (`certificatePrice`, recomputed after removing `mul`): 9,163,534/119,983, 73,074,319/487,567, 584,831,793/1,966,431. Program 08's prices at the author's n equal those in 0595's COMPARISON.md.

**Fair?** The same n, the same evaluator and grant, and both programs only check. Two things to say with it (INFERENCE): A takes only primes of its form, 08 any prime; and 08's cost grows with the tree of k's factors, A's barely, so the ratio depends on k: 0.25 with k of three digits, 0.17 with k of 21. Twice the digits cost A about eight times the work (cube): e doubles the squarings, each costs the square.

**The 200-digit prime.** It lacked nothing but time: here it completes in 52.9 s with its formula price. 0595 stopped it at a 60 s cap that it had set itself. A user has three limits in the way, none of them in the program: `examples/run.py` refuses a grant above 10^7 (already 100 digits need 73 million), stops after 30 s and 64 MiB of record; and `linux-quickstart.py run` stops after 60 s: here the run with its record to a file took longer than 60.1 s (SOURCE, tried). What a user can do: make the start with `run.py --prepare --records DIR`, raise its grant, and run the evaluator binary by hand as `linux-quickstart.py` does (line 54), or with `tools/measure.py`. A smaller k doesn't help: the price is set by e.

## B

Inputs by [tools/gf2.py](tools/gf2.py): n = m, dense random rows, seed n, one with a solution and one with the last row replaced by a sum of others with the right side flipped; the certificate from elimination.

| n = m | kind | answer | W / C | bytes | lines | s |
|---|---|---|---|---|---|---|
| 32 | solution | `linear.0(⟨⟩)` | 77,747 / 11,499 | 16,344,567 | 6,307 | 0.63 |
| 32 | none | `linear.1(⟨⟩)` | 17,175 / 1,580 | 5,682,878 | 2,380 | 0.24 |
| 128 | solution | `linear.0(⟨⟩)` | 1,098,837 / 235,868 | 80,333,227 | 30,211 | 3.11 |
| 128 | none | `linear.1(⟨⟩)` | 155,520 / 20,468 | 22,136,124 | 9,148 | 0.88 |
| 512 | solution | `linear.0(⟨⟩)` | 18,965,589 / 4,743,005 | 392,075,868 | 141,955 | 15.54 |
| 512 | none | `linear.1(⟨⟩)` | 1,806,538 / 275,271 | 88,127,663 | 35,988 | 3.52 |

Within 2 % of 0596's TABLE.md at the same sizes (other random systems). Beyond 64 unknowns with a solution the record passes the 64 MiB of `run.py`.

**Fair?** 0596 compares with its own slower programs (rows as tuples, and packed rows with a scan). That is fair as "what folding buys over scanning", and B says so. It is not "what edition 4 buys": the session good-for measured a program for edition 3 with rows as chains of cases (SOURCE, its 03-numbers.md, not run here, other random systems): at 32, 4,784 work with a solution and 5,664 without, against B's 77,747 and 17,175. B pays 16 and 3 times more work; it wins in record lines and bytes for "none" (2,380 lines against 5,547). The page of 17 claims no gain over edition 3.

NOT RUN: Windows; the compiler; 08 at 200 digits; edition 3's programs on these inputs; `docs/start/check_pages.py`.
