# C. How much is always enough, for 09 and 13 (0650)

**09: take, with one short formula. 13: take 0650's bound; it replaces the proof and the formula of patch v.**

## What 0650 proves (SOURCE: all its files for 09 and 13 built here, Lean's three axioms only)

**09, for right and wrong certificates alike, all three kinds.** For the shelf's program by the rules of edition 3: with this allowance *a run that nobody interrupts returns an answer*, there is only one such run, and it pays at most the bound. The hypotheses are all about form:

- n ≥ 1; s, t and the ends of all edges among 1 … n; each cost is (a, 0) or (0, b); no number larger than a bound M.
- `distance`: S, T and P have n entries. Marks needn't be 0 or 1, the path may name edges that aren't there and be of any length.
- `no walk`: S has n entries. `no cheapest walk`: nothing more; even the point may be outside 1 … n.

| Outside the theorem | |
|---|---|
| S, T or P of another length, or P with plain numbers | `run.py` lets them through. Three tried: they end early, far below the bound; not proved |
| a run that is interrupted (a schedule) | not covered |
| the other two kinds | proved, but `run.py` offers only distances |

Everything else that `run.py` sends to 09 fits the hypotheses. 0650's own script is stricter than its theorem without saying so: it refuses a P like (3, 5).

**13**: the same domain as 0646 (rows of the right length, only 0 and 1, 2^m rows in `lower`), a smaller number. A loop's end is no longer paid like a round.

**0650's title promises 11 too; it proves nothing about 11 or 20, as its report says.**

## Trying to break it (SOURCE, reference evaluator, each run with exactly the bound)

| | Runs | Without an answer | Most of it used, work · construction |
|---|---:|---:|---|
| 09, 0650's bound; nonsense in nine kinds, numbers up to 2^300 | 420 | 0 | 0.68 · 0.83 |
| 09, the short formula | the same 420 | 0 | 0.63 · 0.72 |
| 13, 0650's bound | 120 | 0 | 0.69 · 0.77 |
| 09, exactly the price; then one unit less of each | 24 | ends; then stops each time | |

## The formulas for the pages (new, proved in Lean from 0650's)

- **09:** B = digits of max(6, m, (p + 3)·M), q = digits of 4B + 4, k = 9m + 3n + 2p + 10: **k·(25B + 18q + 55)** work, **k·(2B + 6)** construction. *Digits* are binary. One formula for the three kinds; for the two that `run.py` doesn't offer it is up to four times 0650's number, for distances little above it.
- **13:** B = digits of max(6, n, m, 2^m, d), k = (n + 2)(2^m + 2m + 4): **k·(25B + 20q + 62)** and **k·(2B + 7)**.

## Three bounds for 13, as multiples of the dearest price found (work · construction)

| rows, places | 0646, eleven lines | patch v of fractions-read, one line | 0650, eleven lines | new, one line |
|---|---|---|---|---|
| 1, 3 | 2.24 · 1.99 | 3.11 · 2.53 | 1.62 · 1.49 | 2.30 · 2.03 |
| 3, 60 | 1.94 · 1.62 | 2.35 · 1.99 | 1.52 · 1.27 | 1.98 · 1.77 |
| 5, 31 | 1.79 · 1.57 | 2.00 · 1.77 | 1.54 · 1.35 | 1.75 · 1.64 |
| 10, 2 | 2.98 · 2.74 | 3.43 · 3.04 | 2.39 · 2.17 | 2.71 · 2.49 |

All eleven sizes: [THREE-BOUNDS.md](THREE-BOUNDS.md). "Dearest" is the largest of four right certificates per size, not a proved maximum. **On the page: the new one-line form.** It has the shape of patch v's and its work is never larger (up to 43 % less); its construction is up to 4 % larger only where there are no rows. The sharp bounds stay in Lean; nobody works out eleven lines by hand.

## Patches (`../patches`, on the base, after third-reader's list)

| Patch | What | The owner's question |
|---|---|---|
| `v-0-rounds-and-bounds` | 307 lines both proofs share; two sentences of the README. **First** | none by itself; goes in with v or x |
| `v-allowance-of-13` | instead of fractions-read's v | May the page of program 13 say how much allowance is always enough? |
| `x-allowance-of-09` | theorem, audit, faults, page | May the page of program 09 say how much allowance is always enough? |

After v-0, v and x go in in either order: the same tree `6beebed8b5b894dc686f2cbb77489cc663e92cb6`. Don't install fractions-read's v beside them. No step of 0650's proofs was changed, only names (`checks/assemble.py`); both `Allowance.lean` are written here.

## Cost and tests (SOURCE)

| `E3-shelf`, `check.py --fresh`, one thread, other work on the machine | Minutes | Peak memory | Files |
|---|---:|---:|---:|
| before | 12.5 | 3.8 GiB | 69 |
| with v-0, v and x | 18.8 | 3.8 GiB | 111 |

- `check.py` with v alone: 87 files passed; with x alone: 95 files passed.
- Planted faults, three for each patch: 6 of 6 noticed, among them "enough for a yes only, all proofs mended".
- `check_pages.py` with all three: 522 as printed, 0 not.

**NOT RUN:** Windows; the whole old fault set with the patches in; faults with both patches in one tree; schedules with interruptions; edition 4 (both theorems speak of edition 3).

**In public:** "For the programs on shortest walks and on the least distance of a code, a one-line formula says how much allowance is always enough, whether the certificate is right or wrong. That is proved by the written rules of edition 3." Not: that a run is quick, fits in memory, or that its record fits `run.py`'s 64 MiB.

Lessons: a bound with a cost for each round and one for the end is 14 to 28 % smaller than one that pays the end like a round, at 22 lines more.
New ideas: PROPOSED: let a script read off the coefficients of a proved bound and print the polynomial that a short form has over; Lean then proves the short form at once (`checks/coef09.py`, `left.py`).
