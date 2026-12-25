# A Fibonacci-style sequence with no primes
Start at term 1 (index 0):
`a = 2807240916209230752435001593404885846406342607522448611849`
`b = 2831964428971149661297894538336282237278444248121500742506`
Each later term is the sum of the last two. The starts are coprime. They both exceed every divisor below, and the terms increase from there.
For index n, use a row whose rest r satisfies n mod s = r. Every one of the 720 remainders is covered.
| Prime divisor p | Rest r | Step s |
|---:|---:|---:|
| 2 | 1 | 3 |
| 3 | 1 | 4 |
| 5 | 2 | 5 |
| 7 | 0 | 8 |
| 11 | 6 | 10 |
| 17 | 2 | 9 |
| 19 | 17 | 18 |
| 23 | 3 | 24 |
| 31 | 18 | 30 |
| 41 | 4 | 20 |
| 47 | 15 | 16 |
| 61 | 14 | 15 |
| 107 | 8 | 36 |
| 181 | 5 | 90 |
| 241 | 30 | 120 |
| 541 | 41 | 90 |
| 1103 | 39 | 48 |
| 1601 | 10 | 80 |
| 2161 | 20 | 40 |
| 2521 | 54 | 60 |
| 3041 | 50 | 80 |
| 8641 | 98 | 360 |
| 20641 | 110 | 120 |
| 103681 | 62 | 72 |
| 109441 | 23 | 45 |
For each row, the recurrence modulo p has zero at index r. Advancing another s places preserves a zero first coordinate: the same advancement sends (0,1) to a pair with first coordinate divisible by p. Linearity makes this true for any multiple of (0,1), and for an initial first coordinate divisible by p.
Thus a row's divisor divides every term in its rest class. No term equals that divisor: both starts are larger than all listed divisors.
This is a finite certificate for infinitely many composite numbers, not a requirement to generate the whole sequence.
Try term 10 yourself: its index is 9. Find its row, then use the first two terms modulo that small prime.
