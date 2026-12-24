# 6. Calls: what the next session can start from

PROPOSED throughout; on paper, nothing here is proved. SOURCE for the C: the emitter's text for a definition with a waiting call and a self tail call ([call.py](tools/call.py)), `a1_runtime.c`, LAYOUT.md.

## The statement, by the evaluator's steps

`LoomE3` has the place where a call is paid and its body not yet begun: `.transfer f vs`. Put the sentence there.

> **Call f, W.** For every waiting frame list k, every balance with at most W work, every trace: let the machine stand at the first line of `definition_f` behind `a1_close` (the label `body:`), in a new frame whose first cells hold vs and whose others are empty, with any open functions S below it. Then one of three things holds.
> 1. The machine comes to the line behind this call in the caller. A value v lies in the cell of the call, S is otherwise as before, and `run ⟨.transfer f vs, k, bal, tr⟩ = run ⟨.ret v, k, bal', tr'⟩` with `bal'.W ≤ bal.W`.
> 2. The machine comes to the lines behind `stop:` of `root`, after a limit or after the line that says the end of this run.
> 3. The run is `malformed`.

There is no fourth case for a program that calls itself without end: each round pays, so the allowance ends it (`plan_work`: every event costs at least 1 work).

**The induction.** Outside over W, strongly; inside over the form as now. `Form.beside` gets one hypothesis more, "Call g, W' for all g and all W' < W". A call pays 1 before its body, so the body has less. `Did` must say in addition that work doesn't grow, or the second operand has no hypothesis. `pay_go` gives it.

## The two invariants

1. **The frames below are left alone.** While a function runs, the cells of all open functions below it stay as they are, except: the argument cells of the waiting call are empty (they went into `pass`), and its own cell is empty until `a1_return` fills it. On paper: `Free` and `Holds` speak of the top frame; for the rest one sentence, "S is the same list". The induction needs it to read the caller's earlier operands after the call.
2. **What a function owes.** At each line of `definition_f`, the lines that are left, run to the end of the function, give what `run` gives from the control beside them. For a form not in last place this is `Did` as now. **For one in last place it is not:** after a jump the machine never comes to the lines behind the form. So a second conclusion is needed, "the function returns with v", and a second lemma, `Form.last`, for the root, the bodies of its lets, its paths, and jumps. A jump uses *Call f, W'* with the **same** frame, now holding the new arguments.

## C's part

- **The state** gets a list of open functions: lines left, cells, row of the call. `Machine.line` gets five lines: the block that calls (`{ cell pass[..]={..}; ..; if(!definition_F(r,&f,i,pass)) goto stop; }`), `a1_receive`, `return true`, `return false`, `goto body`. With one open function it is today's definition. I didn't do this in advance ("b2"): `At` over one list was enough for choices, and the pairs of cells and lines move together later.
- **To be supposed of C:** a function may be open several times, each time with its own `frame`, all zero at the start (6.2.4, 6.7.9); `pass` is a copy, so emptying the frame's cells doesn't empty it; `return false` leads the caller to its `stop:`. Too little stack stays a `limit`.
- `pass` has one cell more than arguments if the function has a choice (L12), and that empty cell empties the others. Read it as "the argument cells are emptied", but prove it from the row's numbers, not from the look of the line.

## The runtime's part

| New sentence | Beware |
|---|---|
| `a1_step` on a row CALL: pays `callQuote`, forms nothing; or a limit | At the depth limit it writes a stop and sets no limit's exit: `guard` |
| `a1_open`, `a1_close`, `a1_abandon` | Argument sets aren't looked at in `Memory`. `At` is enough: no sentence needs to name them |
| `a1_receive`, `a1_return` | They change **two** frames: the only ones that do |
| `a1_tail`, `a1_jump` | No depth test. The old parameters must be empty before `a1_jump` |

- **`r_guard` goes**, and "guard implies limit" comes in its place. `Right` and `Whole` can stay as they are; the second half stays true, since a guard is a limit.
- **The depth isn't in the text.** L15 sizes the tables for D frames, and the runtime tests against `A1_DEPTH`, which the build puts before the text. If the two differ, a full table is a *fault* (exit 2, "ticket table"), no limit. So: `accepts` gets D as an argument and checks the sizes, and one supposition says that the build has this D.
- The counter `level` begins at 1 in `root`.

## The layout

L1 (order of definitions), L6 (the entry once more as `definition_0`, if something calls it; then two functions have the same rows), L14 and L15 (four maxima over chains of calls), L17 (order of the functions in the text). Only sizes and names depend on L15 and L17: the proof needs `print = text` and the bound "tables large enough", nothing of how the maximum is found. Let the reader guess the order of the functions, and compare. The row of a call has `callee`, `formals` and its own arity; the names of parameters are in it.

## Where edition 4 needs something else

In edition 4 a call of another definition in last place is **handed over**: the function empties its frame, notes the call in `r->handed`, moves the arguments out and *returns*; a driver `group_N` calls the next one in a loop.

1. *Call f, W* is wrong there for `definition_f`: it can return without a value. State it for the **driver**: "`group_N` with the arguments vs of way i gives what `.transfer f vs` gives". Its loop is one more induction over W, since each round has paid.
2. The second conclusion of `Form.last` then has a third outcome: "returned, with the call g and the arguments ws noted". A jump could be told in the same way. **So write `Form.last` from the start with an outcome type of its own,** value or next call; then edition 4 adds a case, not a lemma.
3. Invariant 1 stays. The depth doesn't grow at such a call, so a loop over two definitions has no guard.
4. `Memory` must see `r->handed`, since a line of the text tests it.
5. `root` hands nothing over (L6), so with the entry in a group its two prints differ in code, not only in name.
6. The evaluator below it is edition 4's own in Lean (`reference/lean/E4` in the series), with new operations and prices.

## The order I would take, and what it opens

| Step | What | INFERENCE, lines |
|---|---|---|
| (c0) | List of open functions, with one in it; `Did` with "work doesn't grow"; `Call` as a hypothesis that nobody uses | 300 |
| (c1) | Several definitions, waiting calls only, recursion among them; in last place too, if the callee is another | 1,500 to 2,000 |
| (c2) | `Form.last` and the self tail call | 700 |

Choices cost 1,065 lines where the road said 500 to 700 (352 of them proof, 208 example machines), so I took its numbers for calls half as large again. (c1) and (c2) open at most 53 of the 75 programs with a run that aren't covered, in 80 documents, and by their forms six more of the shelf (9 of its 14). (c1) without (c2) is whole in itself: `accepts` refuses a text with `a1_jump`.
