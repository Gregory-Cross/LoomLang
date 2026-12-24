# Every number that limits something in `reference/ocaml`

The first table was made from the source before `LIMITS.md` of dot/0560 was opened. SOURCE unless marked. *Copy* is the evaluator with small numbers. *Due* is what the page of the edition or `PROGRAM-INPUT.md` asks for.

## The evaluator

| Limit | Where | Due above it | What comes | In `LIMITS.md`? |
|---|---|---|---|---|
| 8,000,000 bytes on standard input | `driver.ml`, `input_bound` | exit 2, no line. A rule of the document in E4-a, a limit of the tool in `PROGRAM-INPUT.md` | that. Tried at the real number: 7,999,999 and 8,000,000 run, 8,000,001 is refused | yes. "Not established" there |
| 64 open containers | `json_in.ml`, `depth_bound` | exit 2. A rule of the document in E4-a, a tool limit in `PROGRAM-INPUT.md` | that, but the message says "reader tool limit" on `a4-pair` too, where it is a rule | yes |
| 100,000 entries under the offered and literal roots together | `program.ml`, `walk_bound` | exit 2, a rule (E3-d) | that | yes; its test has no literal |
| 100,000 reserved values | the same | exit 2, a rule (E3-d) | that | yes |
| 100,000 faults of reserved values | the same | exit 2, a rule (E3-d) | that. On main the message speaks of "entries" and "admitted roots", which is wrong. `three-installs`, which edition 4 stands on, mends it | yes, and it notes the word |
| the same two on the older profiles | the same, second route | a limit of the tool | exit 2 with the same words | the entries yes, **the faults no** |
| 100,000 finished pairs of place and scope, `b8-pair` | the same | refused, tool (`PROGRAM-INPUT.md`) | exit 2, "occurrence walk bound", without the number | yes |
| 100,000 contexts of argument forms, `b4-pair` | `form_bound` | refused, tool | exit 2, with the number | yes |
| 4,004 events of the least completion, reading A | `event_bound` | no refusal: the record says `CAPPED` and the bound | that, exit 0 | yes |
| 8,000,000 digits of a formed number, `a4-pair` | `digits_bound` | incomplete, neither exit 0 nor 2, named outside the record (E4-e) | that: exit 4, "limit of this build", site, visit, width | yes |
| **200,000 visits of an admission** | `admission.ml`, a bare number | a diagnostic, "no language limit" (`ADMISSION-INPUT.md`) | exit 2, "CAPPED occurrence walk", without the number | **missing** |
| **128 nodes above one of an admission** | `admission.ml`, a bare number | the same | the same words, so it doesn't say which of the two was met | **missing** |
| 2^62−1 payments, values formed, calls, visits of an analysis | `program.ml`, `max_int` and `0x3fff…` | incomplete, and named if the build can still say it (E4-e) | exit 5, the right beginning of the record, and **not a word on standard error**. Tried with 3 in place of the number ([counters.txt](evidence/counters.txt)). No run gets there | yes, without the silence |
| 2^62−1 as a position | `admission.ml` twice, `program.ml` (conditions of guarded programs), `resolved_graph.ml` | refused, tool | by reading: a diagnostic. NOT RUN | the first only |
| 63-bit integers | `core.ml`, first line | none stated | it doesn't start. NOT RUN | **missing** |
| length of the hex argument | the system: 32,767 characters on Windows for the whole line, 131,072 for one argument on Linux | tool (`PROGRAM-INPUT.md`) | the system refuses to start it. NOT RUN | only in passing |
| memory and stack | the system | incomplete | exit 4 where the record is being sent. NOT RUN | yes |

No limit, tried with 2^70: the visit in the selection and in a schedule, the count and number of a choice, the place in a `get`. A grant of 2^200 is taken too. A shift by 2^70 meets the limit of 8,000,000 digits at once, without asking for room.

## Around it, all **missing** in `LIMITS.md`

| Limit | Where |
|---|---|
| 12 s and 8,000,000 bytes for each run and stream, 8 MiB for a build log | `run.py` |
| 200,000 entries of a table of places (probe build), 200,000 marks in one source | `run.py` |
| 1 GiB of address space, files of 64,000,000 bytes, 60 s for a run, 12 s in the suites, 120 s for a compile step | `linux-quickstart.py` |

They are told as what they are ("incomplete capture", "No answer"), not as refusals.

## What `LIMITS.md` has wrong

- E4 row "Result width": nothing says that `compiler/m2/development/a4_limit.py` of the same series tests it already, with 23 cases and three planted faults.
- Its edition 4 is the series `edition-four-whole`, and only the files it had, without the commits of `three-installs`. That is why its test fails on the whole tree of `edition-four-last`.

## A limit told as a rule, or a rule as a limit

- Rule told as a limit: the 64 containers on `a4-pair` ("reader tool limit"). Small, the exit is right.
- Limit told as a rule: none found. For the older profiles, exit 2 is the tool error of `PROGRAM-INPUT.md`.
- Not told at all: the four counters above.

## Tried with the real numbers

`evidence/real_numbers.py` runs the starts of `limits.py` at the real numbers on the real evaluator of edition 4 ([real4.txt](evidence/real4.txt)): 11 of 13 limits hold just below, at and just above. NOT RUN: 100,000 contexts, since that start has more than 8,000,000 bytes, and 100,000 places on `b8-pair`, where one run takes too long. The width of 8,000,000 digits is out of reach too: 99,999 digits took 2.3 s and 999,999 more than 25 s.
