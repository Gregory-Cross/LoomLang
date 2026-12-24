# 5. The road, corrected after step (a)

Beside [04-road.md of the delivery before](https://github.com/Gregory-Cross/LoomLang/blob/claude/cloud-2026-12-24-text-theorem/cloud-deliveries/2026-12-24-text-theorem/04-road.md), whose choice of plan 2 stands. SOURCE: what was counted or run here ([road.py](tools/road.py), [log](logs/road.txt)); sizes to come are INFERENCE.

## Sizes

Step (a) was to cost "about 400 lines". It cost 745 more lines in `Text/`: 361 of proof, 177 of layout, 114 of model, 93 the rest. Part of it is the mend and not the forms; I can't say how much. **So multiply the road's numbers by one and a half.**

| Step | the road said | now |
|---|---|---|
| (b) `case_of` | 600 | 500 to 700 |
| (c) calls, self tail calls among them | 1,000 to 1,500 | 1,800 to 2,500 |
| (d) rules | 400 | 500 |
| (e) edition 4's handed over calls | 600 | 900, and edition 4's own evaluator in Lean under it |

## What it teaches about choices

1. **The road's reason was wrong.** It says: since paths use cells again, "all cells from n on are empty" must become "no cell that is still to be filled is full". It needn't. A form *leaves* its cells empty (`Free` in `Right.lean` holds before and after), so the paths, which begin with the subject's first temporary, find them empty: the subject's value has gone when `a1_select` returns. The sentence stays, with the largest number over the paths in it.
2. **What does break:** I take a form's last temporary for its value. That is true of a `let`'s body by luck. A path writes the cell of the *choice*, which comes after the largest that any path uses (L10). So each layout function needs one more number, the cell for the value. That is the first thing to do; it touches every lemma, and the step's risk lies there.
3. **A text is no longer a list of lines.** `b=a1_select(r,&f,8); if(b<0) goto stop;` and then `if(b==0) {...} else if(b==1) {...}`. `Stmt` gets a line that holds lists of lines; `Machine.line` then leads to `path ++ rest`, and `At`, `Leads` and the proofs over them stay as they are.
4. **Two sentences more on the runtime** (`a1_enter`, `a1_select`), and a third way of `a1_select`: a subject that isn't of the choice gives the bare none by itself, without a path and without an event.
5. **What it opens alone:** at most 52 documents, 2 programs of the shelf.

## What it teaches about calls

1. **The theorem's second half would be false as it stands.** Seen: a program whose calls wait without end, with allowance 10⁵, writes 130 lines, the last one `"stop":{"cause":"stack guard"}`, **and the image ends with exit 0**. The runtime counts this stop as foreseen (`r->controlled`). So with calls "exit 0" no longer means "the record is the program's". Either the statement says "exit 0, and the last line doesn't name the stack guard", or the exit changes; that is a decision for the owner, since page and runtime both would say it. Best asked before step (c) begins.
2. **C's stack must be in the state.** Now a state has one list of lines left and one array of cells. With calls it has a list of open functions, each with its lines, its cells and what becomes of its answer. If this is made *before* the proof of (b), nothing has to be done twice: a run without calls is the case of a list of one.
3. **The induction changes its ground, as the road says.** But not all of it: `Form.beside` can stay an induction over the body if it supposes the sentence for calls with less work left. Each paid event costs at least 1 work (`plan_work` in `LoomE3.Total`), so the outer induction can go over the balance.
4. **`Machine.At` pays here most.** A supposition like `r_release` is true only of the frame that is running; "a state to which the text's own lines have led" says that without a word about frames.
5. **What it opens:** with (b) and (c) together the shelf goes from 1 to 9 of its 14 programs, by the forms that they use (the other five have rules, two of them such as the emitter doesn't take yet). In all sets at most 111 documents have more than one definition; some of them have rules too.

## The order I would take now

(b1) the cell for the value as a number of its own, no new form, about 100 lines changed. (b2) the stack of functions in `Machine.line`, still with one function. (b3) `case_of`. Then the owner's word on the stack guard. Then (c). The names with other signs (13 documents) are a small step for in between: `print` gives a sign in octal, and that three octal digits are always written keeps the next sign apart.
