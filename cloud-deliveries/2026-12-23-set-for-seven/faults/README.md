# The planted faults

INFERENCE. NOTICED.tsv has one line for each fault: how many documents of the first small set (chosen from the list alone, before any fault was run), of the small set and of the whole set notice it, and what the fault is.

- `evaluator/mutants.json`: 822 changes of `reference/ocaml/src/program.ml` of the patched tree. `faults.py` builds and runs them. Six can't be seen by any start; NOTES.md says why.
- `compiled/mutants.json`: 207 changes of the compiler's runtime and of the C text that it emits. `cfaults.py` builds and runs them.
- `holdout/`: 80 changes of the evaluator, written by an agent that saw neither the bank nor the set, after the set was finished.

The numbers of kills in the NOTES pages speak of the pieces (2,679 and 2,766 starts), not of the set. The scripts expect a scratch folder beside them with the patched tree (`tree`), the evaluator built from it with its object files (`ref`) and `batch`, built from `checks/batch.c` of the evaluator's session. The scripts in `../choose/` are the ones that chose the set; they are kept as a record and name folders of that session.
