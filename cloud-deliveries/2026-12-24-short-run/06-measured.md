# Compared and measured

SOURCE. Linux, 4 processors, gcc 13.3 at `-O0`, OCaml 4.14.1. Edition 4 as in the base; the script that compiles on Linux and five of the programs come from `after-the-freeze` and `many-compilers`.

## All starts

| | Shelf | Edition 4's set |
|---|---:|---:|
| starts | 46 | 843 |
| the compiler takes them | 42 | 719 |
| program **with** record, before and after patch 1: the same file | 42 of 42 | 719 of 719 |
| notes that claim an ending (both observers) | 84 | 1,432 |
| … of these, refused documents | 0 | 131 |
| **the evaluator's record says the same** | **84** | **1,432** |
| notes that claim nothing: a limit of the program | 0 | 6 |

By ending: 580 answers, 332 stops for work, 94 for construction, 316 ordered stops, 63 starts with a fault, 131 refusals. So 1,516 notes hold, 1,385 of them of a start that isn't refused ([all-starts.txt](results/all-starts.txt)).

With both patches together: 51 programs again, the same records and notes that hold.

## Ten long runs

Seconds, whole process. Median of 5, of 3 for rows 1, 3, 7 and 9, one run for the graph and for every evaluator run (other jobs ran beside those).

| | Evaluator | Compiled, record | the same, with patch 2 | **Note** | Record |
|---|---:|---:|---:|---:|---:|
| 1 sum to 600 | 12.9 | 3.25 | 1.78 | **0.005** | 604 MB |
| 2 100,003 is prime | 4.0 | 0.81 | 0.53 | **0.016** | 143 MB |
| 3 least Pell solution | 22.0 | 3.68 | 2.38 | **0.068** | 695 MB |
| 4 polynomial of degree 4 | 1.1 | 0.33 | 0.19 | **0.008** | 56 MB |
| 5 prime of 100 digits | 11.6 | 0.20 | 0.14 | **0.007** | 35 MB |
| 6 network of 10 wires | 1.4 | 0.37 | 0.23 | **0.010** | 68 MB |
| 7 primes below 3,000, edition 3 | 25.4 | 4.87 | 3.10 | **0.10** | 932 MB |
| 8 primes below 9,000, edition 4 | 9.2 | 0.44 | 0.38 | **0.009** | 33 MB |
| 9 graph, too little work | 13.7 | 2.77 | 1.92 | **0.071** | 550 MB |
| 10 graph on 42 points | 149 | 41.8 | 30.2 | **0.96** | 6,461 MB |

- **30 to 50 times faster than with the record**, 650 times for deep calls, whose record grows with the square.
- **Memory: no gain.** 2 to 8 MB either way. The record is sent line by line and never held.
- **Size:** a note has about 1,200 bytes and the length of the answer.
- `check` takes as long as the evaluator: 2.5 minutes for the graph. All ten long notes hold ([long-checked.txt](results/long-checked.txt)). They were made with the first wording of the note.

## Planted faults

56 starts, both observers ([planted.txt](results/planted.txt)). `check` found the wrong price, the wrong answer, a wrong count of steps, a wrong place, a wrong missing amount and a wrong kind of stop, each in every note that the fault changes; the other notes hold because nothing in them changed (INFERENCE from the kinds of ending; I didn't go through them one by one). A wrong *name in the list* it can't find, see [02-form.md](02-form.md).

39 more cases, all as wanted ([ends.txt](results/ends.txt), [ends.py](checks/ends.py)): eleven forged lines with a new last line, a note cut at each of its bytes, another input, another program, another build, a program given another start, the program's words cut at each byte, too many open calls, killed, too slow, no storage, full disks. With each request for storage refused in turn, eight programs claimed the right thing or nothing.

**A fault of mine that this found.** In edition 3 a program at its limit on open calls said that *the start* had ordered the stop: up to that edition the runtime marks both alike. Now the note asks whether the order came from the start. The set of edition 4 had not shown it.

`checks/make.py` and the others need a scratch folder in the variable `S`, laid out as their first lines say.
