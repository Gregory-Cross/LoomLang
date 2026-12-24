# 5 · What whole programs gain

SOURCE: runs on the draft's evaluator. For every event of the seven, [checks/programs_core.py](checks/programs_core.py) works out the price again and first checks that the draft's formula gives what was paid. A change of price alters no answer and no path, so the sums are exact as long as the allowance is large enough. "1" is our count. The reader's own count gains 0 to 8 points less; it is in [results/programs.md](results/programs.md).

**Work saved in percent of the whole program**

| Program | Work, draft | 1 | 2 | 1 and 2 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| modular power, 8 digits, exponent by divmod | 29,145 | 29.6 | 26.5 | **41.3** | 0.1 | 0.0 |
| modular power, 32 digits, exponent by divmod | 1,272,338 | 45.7 | 44.1 | **67.0** | 0.0 | 0.0 |
| modular power, 128 digits, exponent by divmod | 28,652,119 | 49.1 | 48.7 | **73.2** | 0.0 | 0.0 |
| modular power, 256 digits, exponent by divmod | 113,271,909 | 49.6 | 49.4 | **74.2** | 0.0 | 0.0 |
| trial division, primes near 10^4 and 10^5 | 388,995 | 40.7 | 30.2 | **50.5** | 0.0 | 0.0 |
| gcd, 16 digits | 11,485 | 28.6 | 23.7 | **38.0** | 0.0 | 0.0 |
| fraction in lowest terms, 16 digits | 13,395 | 35.3 | 28.3 | **46.0** | 0.0 | 0.0 |
| gcd, 64 digits | 132,218 | 38.2 | 31.9 | **51.0** | 0.0 | 0.0 |
| fraction in lowest terms, 64 digits | 148,930 | 47.9 | 38.0 | **61.9** | 0.0 | 0.0 |
| gcd, 256 digits | 2,114,984 | 40.4 | 34.2 | **54.4** | 0.0 | 0.0 |
| fraction in lowest terms, 256 digits | 2,244,534 | 50.7 | 40.4 | **65.7** | 0.0 | 0.0 |
| cutting planes: at most one of 4 (clique) | 13,082 | 2.0 | 1.2 | **2.2** | 0.1 | 0.0 |
| cutting planes: at most one of 5 (clique) | 58,123 | 1.6 | 0.9 | **1.7** | 0.1 | 0.0 |
| cutting planes: odd cycle of 15 | 27,796 | 0.8 | -0.2 | **0.2** | 0.0 | 0.0 |
| cutting planes: coefficients of 16 digits, drawn | 249,262 | 15.5 | 28.7 | **36.4** | 0.0 | 0.0 |
| cutting planes: coefficients of 64 digits, drawn | 2,547,640 | 19.6 | 43.4 | **53.2** | 0.0 | 0.0 |
| ones of a number of 64 digits, by and, shr | 18,965 | 0.0 | 0.0 | **0.0** | 10.6 | 0.0 |
| ones of a number of 512 digits, by and, shr | 748,525 | 0.0 | 0.0 | **0.0** | 17.5 | 0.0 |
| 32 bytes packed into one number, half of them 0, by shl, or | 30,490 | 0.0 | 0.0 | **0.0** | 0.0 | 19.4 |

- **Where numbers are long, 1 and 2 together save half to three quarters.** In the limit 1 takes two thirds from a division, 2 half from a product and a division, both five sixths from a division.
- **Where numbers have a few digits, they save almost nothing.** Reading, calling and comparing cost more there. The certificates of cliques and of an odd cycle, with coefficients 0, 1 and 2, gain 0 to 2 percent.
- 1 helps division and nothing else. 2 is the only change that helps a product.
- A certificate by cutting planes is checked by a program that forms each new row as ⌊(sum of multiples of earlier rows) / c⌋, over the naturals. The first three are real proofs: at most one vertex of a clique, at most 7 of an odd cycle of 15. The last two have drawn coefficients and prove nothing; they show the price.

**The shelf.** Its 13 programs belong to edition 3 and have no product and no division. As they stand no change touches them. Three multiply by hand (programs 08, 10, 12). With `mul` and `divmod` put in for their helper definitions, the answers are the same:

| Program | Work as it stands | With mul, divmod | 1 | 2 | 1 and 2 |
|---|---:|---:|---:|---:|---:|
| 08-prime-proof-tree-input-1 | 8,626 | 5,487 | 3.4 | 2.8 | 4.4 |
| 08-prime-proof-tree-input-2 | 1,124 | 819 | 0.0 | 0.0 | 0.0 |
| 10-pell-least-solution-input-1 | 5,445 | 2,343 | 0.0 | -0.5 | -0.5 |
| 10-pell-least-solution-input-2 | 5,401 | 2,299 | 0.0 | -0.5 | -0.5 |
| 12-irreducible-polynomial-input-1 | 2,897 | 2,533 | 0.0 | 0.0 | 0.0 |
| 12-irreducible-polynomial-input-2 | 54,074 | 50,857 | 0.0 | -0.0 | -0.0 |

So the operations themselves help the shelf (up to 57 percent), and the changes hardly do: its numbers are small.

**What it doesn't show.** The programs are mine, chosen for the list of the card. Other programs have other shares.
