# Goals of the two fresh readers

Written 2026-12-23T11:02:06Z, after the reviewer read the pages and before either reader began. The readers are simulated: separate AI sessions. Each gets the repository with `newcomers.patch` applied, starts at README.md, and isn't told what the reviewer thinks.

**Reader P programs, and has not heard of Loom.** Has a Linux machine without OCaml.

| | Goal | Met when |
|---|---|---|
| P1 | run something | a run shows a result that a page announced |
| P2 | write "the larger of x and 10" or a like program | it runs with the result said beforehand |
| P3 | say the price of one step beforehand | the record shows that price |
| P4 | break a file by accident or on purpose | repaired with the pages alone |
| P5 | beliefs | writes ten things believed about Loom, each marked "a page says" or "I conclude" |

**Reader Q has only heard of the project.** Five minutes, reading only, no terminal: README.md, and links that somebody curious would follow. Wants to know whether it is serious.

| | Goal | Met when |
|---|---|---|
| Q1 | say in own words what it is and isn't | agrees with MAY-BE-TOLD.md |
| Q2 | serious or not, and why | the reasons are true ones |
| Q3 | where the reading stopped, which words were not understood | listed |
| Q4 | beliefs after five minutes | each compared by the reviewer with MAY-BE-TOLD.md |

The reviewer judges the beliefs, not the readers.
