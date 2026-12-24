# Writing each line once

**Verdict: the idea is right, the one-line trial isn't. Another form of it is faster and safe: [2-format-once.patch](patches/2-format-once.patch), 42 lines more, 4 less.**

Before each payment the program prepares the line of a stop that hardly ever comes, and then writes the line of the payment, which repeats most of it.

**Why not simply drop the first line, as the trial does?**

1. Edition 3 orders it: "prepare the complete stop line after successful checks and before full hold" (E3-b). Edition 4 takes that over, with "the seven do so too".
2. It goes wrong if storage runs out. The trial then sends a line that belongs to no such place, or none, and goes on with the lines after it. By E4-e that is a *difference*, not an incomplete run. I refused each request for storage, alone and with all later ones, in eight programs (in the larger ones a sample of about 250 places): **31 wrong outputs with the trial, none with today's runtime, none with my patch.**

**What the patch does.** The stop line is prepared as before, whole and before the hold. The line of the payment *copies* the parts that are the same, letter for letter, and formats only the rest. And a text without special characters is copied in one piece, not letter by letter. Editions 3 and 4 only; images of 1 and 2 stay the same byte for byte (seen for three starts, one of edition 1 and two of edition 2. My first form of the patch did change them; I had only inferred that it did not).

**Same bytes?** 1,522 runs with a record (761 programs, both observers): bytes, exit and words on standard error all the same. The ten long programs too, both observers: 20 runs, 19.2 GB, no difference.

**A full disk, or a write that is interrupted:** I let the output take only k bytes, for some 150 values of k in each of the eight programs. In all three forms the first k bytes of the record stood there, with exit 3. A write comes after the line is whole, so this idea doesn't touch it.

**Time**, median of 5 (3 for the longer, 1 for the graph), seconds:

| | today | the trial | my patch | saved |
|---|---:|---:|---:|---:|
| sum to 600, 600 open calls | 3.25 | – | 1.78 | 45 % |
| 100,003 is prime | 0.81 | 0.66 | 0.53 | 34 % |
| least Pell solution | 3.68 | – | 2.38 | 35 % |
| polynomial of degree 4 | 0.33 | 0.24 | 0.19 | 42 % |
| prime of 100 digits | 0.20 | 0.16 | 0.14 | 33 % |
| network of 10 wires | 0.37 | 0.27 | 0.23 | 38 % |
| primes below 3,000, edition 3 | 4.87 | – | 3.10 | 36 % |
| primes below 9,000, edition 4 | 0.44 | 0.40 | 0.38 | 13 % |
| graph, too little work | 2.77 | – | 1.92 | 31 % |
| graph on 42 points | 41.8 | – | 30.2 | 28 % |

So "14 to 45 % less" is about right: 13 to 45 % here.

NOT RUN: Windows, the pinned compiler, the tests of the team that plant a failure at a certain *growth* of a line. A copied part grows a line in fewer steps, so such a test for edition 3 may need another number.
