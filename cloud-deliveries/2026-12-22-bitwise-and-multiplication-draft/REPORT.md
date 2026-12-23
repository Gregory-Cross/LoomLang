# Draft for multiplication, division and bitwise operations in compiled programs

**Verdict: PROPOSED, ready for a review, not ready to build.** The prices, results and endings on the five pages are complete enough for an edition, and the functions meet them. Before any code goes into the compiler, the owner has to settle the form of the digit lists and the name of zero (points 1 and 2 of [OPEN-POINTS.md](OPEN-POINTS.md)). The price of division (point 6) should be settled before the freeze.

**Still open**
- The pages contradict each other on a computed zero divisor. Read literally, 7 divided by (5−5) would be sent to the row for positive divisors.
- With one record entry for each digit, as E3 has, a product of two numbers of more than 167 binary digits would exceed the 4,000,000 bytes of a record.
- The price of a division of two equally long numbers is far above its work. A lower price with its reason is in point 6.
- Writing a long result in decimal takes time that no price covers. Sums have this today, and `shl` makes it easy to meet (point 14).
- **NOT RUN:** any image of a compiled program (the runtime needs Windows); any of the seven operations but `divmod` in the reference (it has no others); the pinned compilers; any review by someone who is not the author.

## The parts

| Part | File |
|---|---|
| One page for the owner | [OWNER-PAGE.md](OWNER-PAGE.md) |
| Text of the edition, and the rows it adds | [EDITION-DRAFT.md](EDITION-DRAFT.md), [descriptor-rows.json](descriptor-rows.json) |
| 14 open points, each with a proposal and at least two other answers | [OPEN-POINTS.md](OPEN-POINTS.md) |
| The functions, with proofs in comments | [runtime/a4_nat.c](runtime/a4_nat.c), [runtime/a4_nat.h](runtime/a4_nat.h) |
| 245 starts with expected answers | `cases/starts/`, `cases/checks.json`, made by `cases/make_cases.py` from `cases/pages.py` |
| Checks and their results | `check/`, `RESULTS-*.txt` |
| Measurements | `measure/` |
| The order of building | [BUILD-ORDER.md](BUILD-ORDER.md) |

## What was checked

All of this was run here, on Linux, with gcc 13.3 and clang 18.1. It is the author's evidence.

| Claim | Judge | Result |
|---|---|---|
| `cases/pages.py` reads the pages rightly | 43 rows and numbers printed on the case pages | agree |
| | 173 plain starts of E3's frozen `checks.json` | agree |
| | the project's reference evaluator, on 49 starts of batch 8 and 244 random ones. 269 reach a division, compared down to each digit read | agree |
| The expected answers of the 245 starts | a second reader (another agent) with only the pages and the bare starts | agree on every outcome, payment, sample, result, request, deficit, S and D |
| The functions | Python on 898,540 inputs, in five builds: gcc and clang with address and undefined-behaviour sanitizers, both with -O3, and gcc with a `size_t` of 32 bits | agree |
| | the 245 starts, with the functions in the place of the runtime's | agree |
| The tests notice faults | 37 planted faults | 37 noticed |

- **Reference.** It was built in a scratch folder with OCaml 4.14.1, not the pinned 5.5.2. Three missing library functions were added in front of the source. So its answers are evidence about the pages and not a conformance run.
- **Starts for each operation:** `mul` 36, `divmod` 37, `shl` 35, `shr` 35, `and` 29, `or` 28, `xor` 28, whole programs 17.
- **Frozen first.** `checks.json` was committed before the first function was written. One change came later: seven starts that stop before the quote showed the event before as their last one. No amount, result or ending changed.
- **Faults of mine that the checks found.** The size pass of OR and XOR loaded a word that the page forbids. The refusal of a wrong destination read past the shorter operand. `pages.py` formed 2^(b−1) where the page forbids it. All three are repaired.
- **A planted fault that nothing noticed** showed that the usual loop in the division's estimate is not needed. One correction is enough, because the addition after the subtraction does the rest. The proof is in the comment of `divide`.

## Is the price fair?

Measured · Units paid for each nanosecond of number work, gcc -O2, both passes and the allocation included. The digit list and the record are not. All sizes, and clang, are in `measure/`.

| Operation | 1 word | 100 words | 10,000 words |
|---|---:|---:|---:|
| `add`, as it is today | 1.0 | 1.0 | 1.1 |
| `and`, equal lengths | 6.7 | 146 | 144 |
| `shl` by 1 | 3.7 | 44 | 71 |
| `shr` by 1 | 4.0 | 58 | 83 |
| `mul`, equal lengths | 64 | 1,647 | 1,345 |
| `divmod`, 2k words by k | 289 | 6,421 | 5,426 |
| `divmod`, equal lengths | 155 | 103,915 | 13,799,692 |

- The lowest value anywhere is 1.35 (`shr` by all but one digit, one word, clang). So the price covers the number work.
- The machine was shared and the values vary by up to about a factor of 2 between runs.
- `add` stands at 1 because its size pass goes digit by digit. With word steps it would stand near `and`.
- The writing of the result in decimal is not covered: 4,224 words take 0.54 s for 524,406 units (`measure/RESULTS-record.txt`).

## What I took from the outside proposals, and what I changed

I also compiled the three texts. They agree with Python on values and lengths (`check/RESULTS-outside.txt`). Their own reports call them paper candidates, and they claim no sizing for `mul` and `divmod`.

| Branch | Taken | Changed |
|---|---|---|
| dot/0246, multiplication | the invariant of the partial products; the case of a zero factor | Its rows need the whole product as storage, also for sizing. Here the product goes column by column, as MUL.md describes, with a fixed number of variables for both passes. The destination has the exact size, so nothing is trimmed. One number may be both operands. |
| dot/0247, division | the normalized estimate with its second-word test; the family of inputs that need the added-back divisor | It copies both operands, moved up, M+N+1 words. Here one remainder of N words is enough, which fits the page's scratch of b+1 digits. Sizing stores no quotient. One correction in place of a loop. |
| dot/0248, shifts and bitwise | the plan of a shift (width, amount, zero), kept from the size pass to the emission; the zero that reads no operand | Size passes go by words, not digits. The failure cases of the amount are gone: a quoted price proves that the amount fits. Double words remove the special case of a shift by 0. |

## How to run it again

```
cd cases && python3 -B make_cases.py --check && python3 -B check_pages.py [EVALUATOR] && python3 -B second-reader/compare.py
cd check && python3 -B compare_with_python.py FOLDER [--quick] && python3 -B replay_cases.py FOLDER
python3 -B plants.py FOLDER && python3 -B look_inside.py FOLDER && python3 -B check_claims.py
cd measure && python3 -B measure.py FOLDER gcc && python3 -B record.py FOLDER
```

FOLDER is a new folder outside the repository. EVALUATOR is a build of `reference/ocaml`. The full comparison takes about 50 seconds, all others a few seconds.

Lessons: a planted fault that no test notices is a question to the code and not only to the test. Here it removed a loop (`check/plants.py`, `divide` in `runtime/a4_nat.c`).

New ideas: (1) word-wise size passes and digit ranges for `add` and `sub` in E4, about 100 times less work for long numbers (runtime); (2) a faster `m1_nat_decimal`, which speeds up every run with long numbers without changing a byte (runtime); (3) `least` and `count` of a set as operations, since a loop over the members now costs about 5n for each step (language); (4) a blind second reader for each new set of frozen answers, who gets the bare starts only (method).
