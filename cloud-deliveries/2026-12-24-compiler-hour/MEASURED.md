# What was measured

SOURCE unless marked. One machine: Linux, 4 processors, gcc 13.3, OCaml 4.14.1, Python 3.13. Tree: main at 8ba9ad83 with the eight patches of edition 4, then the packages of `after-the-freeze` and patch 1 of `many-compilers`, which bring the script that compiles on Linux and five more programs. The evaluator is the same file with and without those packages. Everything on Windows here is read, NOT RUN.

## 1. Which programs can be compiled today?

Each start was compiled, run beside the evaluator, and the two records were compared byte by byte, for both observers. Tools: [cover.py](tools/cover.py); rows: `results/cov-*.jsonl`.

| Set | Starts | Same record | Compiled, and both refuse the start | Not compiled, evaluator refuses too | Not compiled, evaluator runs it | Broken off |
|---|---:|---:|---:|---:|---:|---:|
| the shelf, 20 programs in 23 versions, two inputs each | 46 | **42** | 0 | 0 | **4** | 0 |
| edition 3's set | 434 | **191** | 71 | 160 | **12** | 0 |
| edition 4's set | 843 | **651** | 65 | 117 | **7** | **3** |

No start differed. So of the 910 starts of these sets that the evaluator answers with a record, 884 compile and give the same record.

| Kind that fails | How many | Reason in one line |
|---|---:|---|
| programs 07 and 14 of the shelf, and 15 documents | 19 starts | a definition by rules where possibly no rule fits: the translator doesn't know the ending "no rule fits". **Definitions by rules that always fit do compile** |
| four large documents of edition 4 | 4 | one function of the C text would take 4,000 bytes of stack or more, a limit made for Windows |
| three documents that shift by an enormous number | 3 | a counter of the build is full; it says so and stops, the record is right up to there |

**The first kind is already written.** `A-FINAL.patch` of the branch `second-reader` applies to this tree. With it I ran the 30 starts that matter, all of 07 and 14 and the 15 documents among them: 30 the same, both observers (`results/cov-r.jsonl`).

**Windows, from the records on main.** Counted runs exist for sums, reads, calls and `let` only (edition 1; `compiler/m2/OPEN-ITEM.md`, sections A-1a and A-1b: 376 rows; 252 healthy and 64 planted ones). For edition 3 there is **no counted run**: `FREEZE.md` of E3 says that its image and cleanup runs are still due; commit messages tell of the authors' own runs, some 450 programs by rules among them. For edition 4 and for any program of the shelf: nothing found.

**From a program to a running file:** 21 programs of the shelf, one at a time: 0.5 to 7.7 s, median 1.0 s; nearly all of it is the C compiler. One file serves for every input of the same program, if the labels of the start stay the same (compiled-again; not tried again here).

## 2. Speed

Median of five runs, in milliseconds, the start of the process included, output thrown away. Least and greatest are in `results/bench-*.txt`.

| | 08: certificate, 100,003 is prime | 12: a polynomial of degree 4 can't be split | 16: a prime of 100 digits | 18: does a network of 8 wires sort? | 19: primes below 5,000 |
|---|---:|---:|---:|---:|---:|
| record, MB | 308 | 55 | 34 | 35 | 23 |
| evaluator, with record | 4,498 | 844 | 5,988 | 561 | 921 |
| compiled, with record | 1,208 | 217 | 138 | 186 | 135 |
| *trial:* compiled, each line written once | 970 | 163 | 111 | 105 | 116 |
| *trial:* **compiled, answer and price only** | **20.7** | **6.2** | **4.8** | **5.8** | **4.4** |
| the same, compiled with `-O2` | 12.9 | 4.7 | 3.0 | 4.5 | 2.7 |
| Python, no price, no record | 22.2 | 22.7 | 21.8 | 22.8 | 21.8 |
| Python, a lean record | 33.3 | 31.0 | 24.4 | 26.0 | 38.2 |
| C, no price, no record | 1.4 | 1.4 | 1.4 | 1.5 | 1.4 |
| C, a lean record | 1.8 | 1.3 | 2.5 | 1.5 | 27.7 |

The evaluator can't run without making its record. Writing to a file in place of throwing away adds 0 to 15 % on most rows.

**Python's and C's rows are mostly the start of the process** (Python some 20 ms, C 1 ms). The computation alone, thousands of repetitions in one process, against Loom's answer-and-price run less the time of the smallest program (1.1 ms, program 01, median of 15):

| Computation alone, microseconds | 08 | 12 | 16 | 18 | 19 |
|---|---:|---:|---:|---:|---:|
| Loom, answer and price only (INFERENCE: a difference) | 19,600 | 5,100 | 3,700 | 4,700 | 3,300 |
| Python | 274 | 30 | 146 | 29 | 41 |
| C | 5.5 | 0.43 | 99 | 1.4 | 15 |

The twins (`twins/`) follow Loom's program step by step: the same sums, products and comparisons on the same numbers in the same order, checked on 115 inputs; ten planted faults, all noticed. **So the bare computing is still some 25 to 170 times slower than Python**, and 40 to 12,000 times slower than C. Much of it is the account of who holds which value, and names compared letter by letter at each step. On a long run that is what remains to be gained once the record is off.

The twins are somewhat favoured: they neither count a price nor pay for reading a name. A subagent wrote them, I read parts and timed them from outside.

### One large run

`examples/20-ramsey-graph/graph-42.start.json`: a graph on 42 points without five points all joined or all apart, price 23,089,655 and 2,194,134.

| | Time | Record |
|---|---:|---:|
| evaluator | 166 s (one run, other jobs beside; the page says about 150) | 6,460,543,317 bytes, 2,617,678 lines |
| compiled, with record, sent to a reader that counts | 47 s (one run, other jobs beside; the page says 35) | 6,460,543,317 bytes |
| *trial:* compiled, answer and price only | **0.91 and 0.94 s** (two runs) | one line |

Answer and price are the same in all three. That the two long records are equal byte by byte stands on the program's page; here only their lengths were compared.

**Packed, the record is small.** `gzip -1` makes 55.5 MB into 4.4 (program 12, 0.23 s), 308 into 26, 34 into 3.3, 35 into 3.0; `xz -1` makes the 55.5 into 1.2 in 0.75 s. So disk alone is no reason to give up the record; time is.

### Where does the time go?

| Share of the compiled run with record | 08 | 12 | 16 | 18 | 19 |
|---|---:|---:|---:|---:|---:|
| the record | 98 % | 97 % | 97 % | 97 % | 97 % |
| of that, a second copy of each line, made in advance for a stop that hardly ever comes | 20 % | 26 % | 21 % | 45 % (this row varied much) | 14 % |
| all the rest: answer, price, allowance, memory | 2 % | 3 % | 3 % | 3 % | 3 % |

So the record costs **30 to 60 times** as much as everything else together. An optimization of the arithmetic can't be seen while the record is on.

**The two trials.** [trial-no-record.patch](patches/trial-no-record.patch), about ten lines in the runtime, writes only the last line and the price. Its answer and price are the evaluator's in all 842 starts of the two editions' sets that the recorded build gets through too, and in 21 programs of the shelf ([log](results/no-record-check.txt); the seven starts named there with "File exists" met a leftover folder of mine: four were run again and agree, three don't compile in either form). With a wrong price planted the check notices 2 of 2 starts, with a wrong sum 1 of 2 (the other one adds nothing). [trial-each-line-once.patch](patches/trial-each-line-once.patch), one line, writes the same bytes as before in 21 of 21 programs. Both are trials, not proposals to install: the second gives up a line that is wanted if memory runs out just then.

### What a user who wants only the answer and the price gives up

- **Nothing of the answer or the price.** Both are still computed step by step, and the run still stops when the allowance is spent.
- **The list of steps.** Nobody can look up where the price came from, and nobody can compare the run with the evaluator's step by step, only its end.
- **Not for good.** The record follows from the program and its input alone. Whoever doubts an answer runs it again with the record on.

## 3. Calls that wait for each other

Program 03 adds 1 + 2 + … + n by calling itself n times before the first sum. Every line of the record names all the calls that wait, so the record grows with the **square** of the depth:

| Depth | Record |
|---:|---:|
| 200 | 70 MB |
| 400 | 272 MB |
| 800 | 1,066 MB |
| 2,600, the bound of this program today | about 11,000 MB (INFERENCE, by the square) |

**So with a record the bound hardly matters: the disk is full first.** Without one it does. The bound comes from one number, 2 MB for the stack, called provisional where it stands (`a1_bundle.py`). With 256 MB in its place (two lines, [trial-more-stack.patch](patches/trial-more-stack.patch)) and no record, 600,000 waiting calls ran in 2.3 s with the right sum; before, 2,700 stopped with "stack guard". Prices agree with the evaluator's at depths 400 and 800; deeper ones have no comparison. Making that program took 7 to 10 s instead of 1, since a table is computed step by step.
