# The two tables side by side, and the doubtful sentences

[01-table.md](01-table.md) was pushed before the second reader had finished. The second reader, a subagent with nothing but the pages, wrote [02-second-table.md](02-second-table.md). It is left as delivered.

**Inside the language the two tables name the same winner for every pair that both have, and leave no pair open** (SOURCE: both tables). The order at one event is: the operand's own end, a stop before the quote, work (certified or not), construction, a stop at `hold`, the index and the forming, the Commit, a stop at `commit`, then rules, next event or result.

**Where they differ: limits of a compiled program.**

| Meeting | My table | The second | Settled |
|---|---|---|---|
| `stack guard` with a refusal for work or an ordered stop at the same call | no order, by E4-e | the page and the contract say different things | **The second is right.** I had missed contract 114. Doubt 1 |
| `memory guard` with a stop at `commit` | no order | the guard | the second: the guard's line stands in place of the paid one, so there is no Commit |
| a price above the build's limit, at a certified `shl` | no order | the certified stop, since no price is formed | open by the letter, and small. Doubt 5 |

## The doubts, the most serious first

Every mended sentence is PROPOSED. None is in the patch: the page is not mine to change. None changes a price, an answer or a record.

### 1. `stack guard` at a call that is refused or stopped anyway: two sentences, two orders

- E4-e: "**For any other limit no order is fixed.**"
- Contract 114, which E4-a keeps "where this page says nothing else": "the stack guard fires only at a **funded** ordinary call … Order (A1 646) is WorkCheck, hold, **scheduled stop if due**, depth test, frame acquisition."
- *Smallest start:* `d(p) = ⟨d(p)⟩` in a compiled program with room for 64 open calls. Its 64th call of `d` has no work left, or a stop is planned at its `hold`.
- *Reading A* (contract): the refusal, or the ordered stop. A whole answer. *Reading B* (E4-e): the program may write `stack guard`, and the run is only incomplete.
- Our compiled programs follow A (SOURCE: `event_step` in `a1_runtime.c`; work is tested, then `prepare_stop` sees the order, then `deep` acts). The set already has three starts for it, `64-open-and-no-work-for-one-more`, `64-open-and-a-hold-at-one-more` and `64-open-and-a-stop-before-one-more`. A program that uses its freedom under B is told "incomplete" there, and never "different".
- **Mended**, before "For any other limit no order is fixed.": "The bound on open calls comes after a refusal of that call and after a stop ordered before its quote or at its `hold`, and before its Commit. `memory guard` doesn't come before a stop ordered at `hold` of the same event."
- `guard-exit` found the same gap from another side (its 05-page.md, "unclear", b). Its patch doesn't touch this sentence, so both changes fit.

### 2. A stop before the quote against a refusal: no sentence of its own

- E4-e: "If the event is refused before the chosen `hold` or `commit`, the refusal ends the run and the schedule has no effect." It names two of the three boundaries. For the third the reader must put together "no phase is reached" and "nothing has been quoted".
- *Smallest start:* `d(p) = p` with W = 0 and a stop before the quote of the entry. *Reading A:* the stop, `fragments` `[]`. *Reading B:* refused, "since w > W holds anyway". A is right.
- **Mended**, after that sentence: "A stop before the quote comes before every refusal of its event, the certified one too."

### 3. A stop at `commit` of the last event, or of a call that no rule fits

- The row `commit` in E4-e says "the whole paid event, with `stop` beside `commit`". That neither the result nor the failure is shown stands only in E3-e: "The public interrupted projection has only cause within stop, no result or failure".
- *Smallest starts:* `d(p) = p` with a stop at `commit` of the read, and `meets-ruled-call-commit-no-rule`. *Reading B* would show `result`, or `failure`, since nothing was left to stop.
- **Mended**, in the row: "The run ends here, also if this was its last event or a call that no rule fits: the projection has the cause, and neither `result` nor `failure`."

### 4. MEMBERS lists the ends of an event without the build's own stop

- "An event *commits*, is *refused* by a check (E4-b), or is *stopped* by the schedule of the start (E4-e)." The two guards are a fourth way. For `after` it says "of the schedule". With a schedule `commit` at an event that meets `memory guard`, the letter gives `commit`; E4-e's "in the form of a stop at `hold`" gives `hold`, and that is right.
- **Mended** in MEMBERS: "`after`: of the schedule; `hold` for a stop of the build."

### 5. Small ones, all settled or without effect

- *An ordered `hold` with the cause `memory guard`, at `add` or `sub`:* a program that truly lacks storage there writes the route `unreached`, and is then judged against the ordered line, which has `natural-add`: a difference. With doubt 1 mended this can't arise.
- *A line too long for a fixed buffer* fits the silent limit and `memory guard`. Both are incomplete.
- *A price limit at a certified `shl`:* "the quote forms neither 2^b nor w", so there is no price to be too high. The letter of "no order is fixed" allows the limit all the same.
- *Contributions of a tuple stopped before its quote:* contract 92 keeps them "even when no quote follows", MEMBERS never lists the event itself among the open frames. MEMBERS holds; `row-tuple-form-before` shows it.

## What disagreed with the table when it was run

Nothing: see [REPORT.md](REPORT.md), part 4.
