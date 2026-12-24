# My programs for the twelve jobs, before I saw those of 0599

SOURCE. Written on 24 December 2026 from one file of 0599, its list `JOBS.md`, and from C's report. That list also says in half a line how its two programs work ("subtract vs remainder"), so I knew the kind of each rival, not its text or its price. I haven't opened its programs, tables, rules or page at this commit.

- `rivals/rivals.py`: 60 entries, 44 different programs (16 stand under both editions). Every program that runs on edition 3 also runs on edition 4 at the same price.
- `rivals/jobs12.py`: the data of each job, the answers, the forms of the input. `rivals/loomkit.py` is C's kit from branch `claude/cloud-2026-12-24-good-for` (9fb637d2), unchanged; it writes starts and counts records.
- `results/rivals-random.txt`: each on 60 random inputs against the mathematics; none wrong.
- `results/rivals-first-cost.txt`: work/construction and record lines at 8, 16 and 32.

**What I call plain:** right for every input of the job, not only for the measured ones; no table that would have to grow with n (a table of 16 roots or of ten digits is allowed, and used on both sides). One program breaks this on purpose and says so: sixteen states for powers of 3 modulo 17.

**Two free things in both editions** make the programs cheap: a rule takes a case apart for nothing, and `get` on a tuple of one entry asks "is x zero?" for 2 + bits(x), where a comparison costs about 25 or more.
