# Seventeen rows for infinitely many composite terms
Start (index 0, 1): a=106276436867, b=35256392432. Each next term is the sum of the last two.
SOURCE: M. Vsemirnov, *A New Fibonacci-like Sequence of Composite Numbers*, Journal of Integer Sequences 7 (2004), Article 04.3.7, theorem 1 and table p.2. [Paper](https://cs.uwaterloo.ca/journals/JIS/VOL7/Vsemirnov/vsem5.pdf), source checked 2026-12-25 by the independent reader on the bound 0693 packet. The 17 rediscovered triples match its table exactly.
The starts are coprime. All row divisors exceed 1 and are smaller than both starts. Use index n mod step = rest; every one of the 720 residues is covered.
| Divisor | Rest | Step |
|---:|---:|---:|
| 2 | 1 | 3 |
| 3 | 3 | 4 |
| 5 | 4 | 5 |
| 7 | 5 | 8 |
| 11 | 6 | 10 |
| 17 | 2 | 9 |
| 19 | 14 | 18 |
| 23 | 17 | 24 |
| 31 | 0 | 30 |
| 41 | 18 | 20 |
| 47 | 9 | 16 |
| 61 | 12 | 15 |
| 107 | 8 | 36 |
| 181 | 80 | 90 |
| 541 | 62 | 90 |
| 1103 | 33 | 48 |
| 2521 | 48 | 60 |
Each row's two residue checks use the recurrence modulo its divisor: the first coordinate is zero at its rest, and advancing the pair (0,1) by its step also gives first coordinate zero. By linearity, that zero persists at every later index of the row. Since all indices are covered, every term has a divisor strictly between 1 and itself.
**Remember:** a finite table proves infinitely many terms are composite—each is a product of two natural numbers greater than one, though the table need not give their full prime factorization.
**Not shown:** the easiest way to find this covering table, the full prime factorization of every term, or a physical time/memory bound. A no from the checker is failure of evidence, not evidence that some term is prime; an interrupted evaluation proves neither.
