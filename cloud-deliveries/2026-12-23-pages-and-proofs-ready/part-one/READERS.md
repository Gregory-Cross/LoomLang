# Two readers who know nothing

SOURCE: two AI sessions, started for this and given only the front page, `docs/start/` and `linux-quickstart.py`. They read the version before the repairs below. A real person has not tried the pages, and nobody has re-read the repaired sentences.

## Reader 1: "in three minutes, what is this good for?"

It understood: an experimental language in JSON, where every step has a fixed price, a run stops when the budget is gone, and an itemised receipt stays. "Good for looking at an idea, not for real work, and it says so." It would open the playground, wouldn't build the Linux version, and would then leave. The frankness made it trust the page more.

| Where it stopped or doubted | What was done |
|---|---|
| Why price every step at all? | **Repaired:** three sentences after the first paragraph of the front page. |
| "36 units of work": why 36? | **Repaired:** 33 for the addition, by the number of digits, and 3 single steps. |
| "`truth.0(⟨⟩)`: rejected" reads backwards | **Repaired:** "which means *false*". |
| Why have a record, if the best check is to run again? | **Open.** It needs the program that checks a record. |
| "Five separate views", "SkeinLab", "the two main theorems": just words | Left. They describe the design, stand low on the page, and have links. |
| Long cells in the table "What works today" | Left. |

## Reader 2: "I want to write a program"

It wrote two programs by hand, each with its price said beforehand. I then ran them on the evaluator of today's main ([programs, prediction, runs](checks/readers/runs.txt)):

| Program | Said beforehand | The evaluator |
|---|---|---|
| the larger of x and 10, for 7 | 10, for 35 work and 2 construction | the same |
| quotient and remainder by 3, for 11 | ⟨3,2⟩, for 337 work and 25 construction | the same |

So the pages are enough to write a loop with two values and to foretell its price to the unit. It was never fully stuck, and found no contradiction. Where it had to guess:

| Guess | What was done |
|---|---|
| Is entering a called definition charged again? | **Repaired** on the sheet: no. |
| May a `case_of` be an argument of a call, or a part of a tuple? | **Repaired** on page 2: yes. Run for a call, a tuple and a case. |
| May two sites name the same pool entry? | **Repaired** on page 2: yes. |
| How do I give back two values, or carry one through a loop? | **Repaired** on page 2. |
| What are `export` and `scope`? | **Repaired** on the sheet: leave them. |
| How is the price of a tuple put together? | **Repaired** on the sheet: one worked example. |
| "Profile", "offered", "analysis" are never defined | Left: the sheet says what to write there. |
