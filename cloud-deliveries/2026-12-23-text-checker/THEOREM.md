# 6. The theorem and its proof

**Theorem.** Let P be a start of edition 3 that the evaluator's reader accepts, and let `textcheck.py` answer ACCEPT for P and the text X. Let X be compiled with the runtime of RUNTIME.md. Then for every offer of P's program (every input, budget, observer, selection and scheduled stop) for which the run enters, the compiled program writes the evaluator's record byte for byte and ends with exit 0, unless
(a) the run reaches a call that would make a 65th activation: then the record is the evaluator's up to that event, and the stop is `stack guard`; or
(b) the machine stops it (LIMITS.md).
The assumption is K1 to K21 of [RUNTIME.md](RUNTIME.md).

"Every offer of P's program" means every offer with P's subject digest. The digest binds the program, the declarations, the literals' values, the build, and which handle admits which label. It doesn't bind the value of an input, unless a literal has the same label. So one accept holds for every input value under the admitted labels. With another list of admissions only the digest in the text changes, and it must be checked again.

**Labels.** Step 4 is proved in Lean ([lean/](lean/), SOURCE: built, three axioms of Lean, no `sorry`). All other steps are INFERENCE: proofs on paper.

## The proof

**1. An accepted text has one reading.** The checker goes through the text line by line. Every line is compared with a line made from the program, or matches a form whose only freedom is a number. Every definition has one body, and exactly the functions with a body are declared. So X is: the head line; the tables; one row for each node; the image; the two fixed helpers; prototypes; one body for each function number; `a1_root`; four functions that only answer strings. There is no macro, no other declaration, no other statement. By the grammar of C11 each line of a body is one statement with one call, except `pass`, `goto body` and the paths of `b`. A text that the C compiler refuses makes no run, so nothing is claimed of it.

**2. The image says what the program says.** Rows are compared in the order of the tree, children first, with the numbers counted by the checker. Hence: child before parent, the last child is the row before, the root is the last row of its definition. With the checks of cells, choices, `written`, `first` and the subject, all conditions of `valid` (a1_runtime.c 1750 ff.) hold, so the image isn't refused as a shape. This gives K1's *before*.

**3. At the first line of `root` R holds, with nothing done yet.** K1 and K2.

**4. The walk keeps the relation.** *Lemma (value).* Let node n be next in the evaluator, let R hold, and let F be the full cells of the frame. If `value(n)` accepts its lines, then running them does what the evaluator does from "evaluate n" to "n has its value", event by event. Afterwards `dest(n)` holds the value, the full cells are F and `dest(n)`, and all else in this frame is as before. If n is in last place, the lines may instead end at `body:` with the next activation's parameters in cells 0 … k−1 and nothing else full.
Proof by induction on the evaluator's steps, not on n, since a loop comes back to the same n:
- *read, literal*: K3. The binder's cell is full with this binder's value: it was filled when the binder came into scope, a step writes only an empty cell (`put`), and it is released only when the scope ends.
- *operation*: the operands arrive one after the other, each in a cell that was empty, so all are there at the step (K4). They are what the record lists as obtained. Then they go, the last first (K13).
- *let, analysis*: K10 to K12. The paths of an analysis start from one state and, if they come back, end in one state: F and `dest`.
- *a call that waits*: K7, the arguments, K5. The text copies the cells and empties them, the callee takes them (K8, K9) and has R with level + 1. Its body is walked with the same lemma. Its end is K14, and it holds nothing.
- *a call of itself in last place*: K7, K6. The checker has asked that only the arguments stay, so K15 applies. R holds with the parameters of the next activation at `body:`, where the walk of this same body began. That is why one check covers every number of turns.

In Lean: `met` (each step of the evaluator is met by steps of the text that lead back into the relation), `text_runs` (the theorem for whole runs, for every input, budget and scheduled stop, with D frames), `text_no_fault`, `TEnds.unique`. `A.ok` are the conditions of `value`, `A.lines` its lines, `R` the parts 1, 2, 6 and 8 of the relation. `tstep` is K2 to K16 as far as they speak of cells, values, balances and events.

**5. Suppliers, names, sets, counters** (R parts 3, 4, 5, 7) move with the same steps and don't depend on each other. For each row of RUNTIME.md compare its *after* with EDITION.md E3-c: a formation takes the number m + 1; a value handed on keeps its name; a call's result has the call's payment; a branch's variable has the subject's supplier. The only facts used of the text are the row number in each helper call and `first`, both fixed by 2 and 4.

**6. The bytes.** Each step writes one line or none, in the order of the steps. By K19 the line is a function of the row, the offer and R. Equal states give equal lines, so the bytes are equal after each step.

**7. Stops.** Every helper that can say no is tested by the text, and the no goes to `stop`. If the evaluator stops there, R_stop holds. The text then writes nothing until `a1_project`: at `stop:` it sweeps all cells of the frame (K18), and answers false, and the caller's line for this call goes to its own `stop`. `root` calls `a1_project` once. So the last line is written once, also from the depth of 63 waiting calls. No body goes on after a no.

**8. Room.** `tables` takes, for each body, the largest number of full cells, open sets, places and subjects at any line, counting a value that comes before the one that goes. For a chain of frames it adds what is held at each call. The maximum over chains of at most 64 frames is at most the size of each table. So K7, K11, K12 and `preflight` find room.

**9. The run ends.** The evaluator's run ends (Lean, `run_exactly_one`). Between two of its events the text makes finitely many steps. So the text ends too, with the evaluator's last line. After it R_end holds: exit 0 (K20). ∎

## The weakest step

**6, that is K19.** "The printer uses nothing but the row, the offer and R" was found by reading about 1,000 lines of `a1_records.c`. No proof and no tool holds it. If one member came from a cell number, two accepted texts could differ in their record. Two tests speak for it. The 1,000 drawn programs ran equal 2,000 times. And 250 of them had their cells, rows and functions renumbered at random and their tables enlarged (`tools/free.py`): all 250 were accepted and all wrote the evaluator's record. A test is no proof.

Next after it:
- **1.** The Lean text and the Python checker are two texts. That `ok` and `lines` are what `value` does was compared by reading. The Lean core has no shared operands' visits, no tables and no rows. In Lean lines may follow a jump, which no run reaches; the real text has none.
- **(a) at 64.** Where a scheduled stop after the commit and the 65th activation meet at one call, the runtime gives `stack guard`. The Lean text says the same only in one of its two answers. Both fall under (a).
