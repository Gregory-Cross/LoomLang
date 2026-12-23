# What "exactly as before" must mean

Written before the extension was opened. Read so far: the text of edition 3 on commit 93fdc265 (`Value`, `Program`, `Price`, `Run`, `Admission`, `Names/Named`, `Names/Run`, README, CHOICES, THEOREMS). All of this page is PROPOSED: it is the yardstick, not a finding.

Let O be the old text, N the new one, and T a map from everything O speaks of (programs, values, schedules, states, events, ends, names) to N.

| | Demand | A difference that would hide without it |
|---|---|---|
| A1 | **Step for step.** For every old program, schedule and *state* (not only reachable or admitted ones), the new step from T(state) is T(the old step). Free steps too | a new free step, a new order of operands, a new end |
| A2 | **Both directions.** The new run of T(P) on T(x) with allowance k ends with o' if and only if o' = T(o) for an old end o | the new run could have one more end |
| A3 | **For every** input, pair of balances, and schedule: any site, any visit, all three instants, any cause. No hypothesis (admitted, finished, no interruption) | a theorem about finished runs says nothing of refusals |
| A4 | **Refusals member by member:** site, visit, rows still possible, axis, work, lo, hi, balances before, operands. Also both deficits | the bounds lo and hi can change while the price doesn't |
| A5 | **Records:** list of events in order, each with site, visit, row, work, construction, and the balances left | the same total by other events |
| A6 | **Names:** the names of operands, of formed values, the act of each event, the state of the counter, the names inside returned values and failure arguments; for the rule of edition 3 and also for the earlier rule | the content agrees and a number is taken twice |
| A7 | **T forgets nothing:** T is injective on every sort, best with a left inverse. Numbers, texts, balances, site and visit go through T unchanged | a T that sends two rows to one makes A1 easier and hides a difference |
| A8 | **T says what it seems to say:** each constructor goes to the one of the same name. No theorem of the shape A1 can see this: if `add` and `sub` were exchanged in T and in N alike, A1 would still hold. It must be read, or pinned by examples that name both sides, or be seen in printed answers | a consistent exchange of two words |
| A9 | **Before entry:** admitted, screened, schedule allowed, value made of the choices, names in order: each has the same answer for P and T(P), as an equality and not only one direction | a program refused before that enters now, or the reverse |
| A10 | **Reader and printing:** the same bytes give the same program up to T, the same refusal, the same printed line. If this is only compared, it must be said so | the theorems start behind the reader |
| A11 | **O is the real old text:** the same bytes as `reference/lean/E3` up to a stated change of name, checked by a tool that somebody runs, and that fails when either side moves | theorems about a copy that nobody uses |
| A12 | **What is new is only new:** a program with a new operation isn't T of an old one, and what edition 3 says of a document with such an operation (a document error) is either kept or said to change | the old refusal of the word `and` is a behaviour too |

One could ask for less: A1 with A7 gives A2, A3, A4 and A5 for all runs, by going through the steps and since the step is a function. So A1, A6, A7 and A9 are the theorems to look for, A8 and A11 need eyes and a tool, A10 and A12 are easily forgotten.

Frozen (UTC): 
2026-12-23T18:52:02Z
