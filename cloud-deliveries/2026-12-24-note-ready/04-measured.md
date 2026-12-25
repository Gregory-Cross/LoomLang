# Three programs with the list and without

SOURCE, measured with [bench.py](checks/bench.py) ([raw](results/bench.txt)); the starts are in [checks/starts](checks/starts). Median of three runs, taken by turns, nothing else running. The list went into a file on the disk.

| Program | Steps | With the list | Without | List | Note's lines |
|---|---:|---:|---:|---:|---:|
| 19, primes below 60,000 | 14,220 | 7.12 s | 0.025 s | 135.6 MB | 157 bytes |
| 16, a prime of 100 digits | 9,740 | 0.109 s | 0.005 s | 34.0 MB | 150 bytes |
| a loop, 2 + 3 + … + 20,000 | 199,998 | 1.79 s | 0.053 s | 637.8 MB | 159 bytes |

**Compiling takes 0.5 to 0.8 s in either form,** so for the second program the note saves nothing worth having; for the first it saves 7 s of 8.

- *Machine:* a virtual one (KVM), Intel Xeon 2.30 GHz, 4 processors, 15 GB, Linux 6.18, Ubuntu 24.04, gcc 13.3 with `-O0`, as `linux-compile.py` always does.
- The runs of a few milliseconds are rough: starting an empty program takes 0.9 ms here.
- *Not measured:* how much memory a run holds. The number that Linux gives counts the program that started it, and was the same 26 MB for both forms, so I threw it away.
- These are three programs. How much is saved depends on how long the lines of the list are; that of the first is short but dear to write (INFERENCE: long tables of digits).
- The notes of the first two were compared with the evaluator's record: `SAME END`. 6057 is the number of primes below 60,000.

## The paragraph for the page

It is `patches/3-page.patch`, a section "Many inputs, without the list of steps" in `docs/start/COMPILE.md`. It says what it is for (searching among many inputs), what it isn't (evidence, with the reason), and how to get the list (`check … --record`). Both commands on it are typed by `check_pages.py`: 741 as printed, 0 not.
