# 4. Asking for several payments at once

**When it is right.** Take a stretch of steps whose prices are (w₁,c₁) … (wₙ,cₙ), all from 0 up, with (W,C) left before it.

> Every single payment goes through **exactly if** w₁+…+wₙ ≤ W and c₁+…+cₙ ≤ C.

If the sums are covered, so is each part of them; if one isn't, some step in the stretch is the first that isn't covered. So **asking once isn't an approximation**. No bound on the prices is needed, as `graph.c` supposed. This is proved in Lean, with the ending, place, cause and missing amount: [Pass.lean](lean/Pass.lean), `through_iff`, `run_short`, `program_right`. Four planted faults failed there.

**What must hold besides** (INFERENCE, each kept by the trial):

1. **What the stretch computes must be harmless if the run should have ended inside it.** Loom's values can't be changed and nothing goes out before the end, so it is.
2. **The stretch must end.** So one asks at least once in each pass of a loop and at each call.
3. **No single step may be enormous.** An operation whose own price isn't covered gives up before it is done: a shift by a million asks first.
4. **The sums must not run over a word.** With at most n steps of at most B: n·B < 2^64 (`sum64_right`). The trial refuses allowances from 2^50 on.
5. **No planned stop inside.** The trial hands such starts to today's program.
6. The bound C of [02](02-shares.md) counts what was *paid*. Before the sum is asked a number can be one pass further. The limit 2^63 was never within a factor of 2 for any number bounded by C; a finished form has to add that pass.

**If the sums aren't covered:** the run **begins again from its start**, paying step by step, and finds the exact stop. That is the simplest way back there is: nothing has to be handed over in the middle. It is needed only if the run does stop (`gives_up`), so an allowance that is large enough never pays for it.

## Tried

Every stop of the forms that pay at once ([03](03-trial.md)) went this way: same cause, place, visit and missing amount, in 0 of some 3,500 stops different. An allowance that is short by 1 at the very end of 20-a costs 9.4 ms in place of 5.4, the worst case.

| Milliseconds, tested numbers | 08-a | 10-a | 13-a | 16-a | 19-a | 20-42 | 20-a |
|---|---:|---:|---:|---:|---:|---:|---:|
| each step | 31 | 7.0 | 4.1 | 62 | 18 | 2.0 | 14 |
| the steps between two forks | 28 | 6.0 | 3.0 | 60 | 12 | 1.3 | 8.3 |
| one pass, forks and small definitions included | 28 | 5.7 | 2.7 | 64 | 11 | 0.86 | 5.5 |

**A factor of 1.0 to 2.5, and only once everything else is fast.** In today's programs it couldn't be seen.

## What the list needs

The list shows for each step what was left before and after it. So:

- **The sums can still be asked at once, but each step's own balances must be worked out**, and then paying one by one costs nothing extra. With the list on, this part of the gain is gone.
- Lines of a stretch may go out only after its sums were asked, or there would be lines of steps that weren't paid. They have to wait in a buffer.
- For a stop its own line must be written, with the phases reached. That is another form of line for each kind of step.
