# 2. The outside pieces, read

SOURCE unless marked. All 38 Lean modules of 0652, 0656, 0661 and 0666 were compiled here from nothing with Lean 4.34.0, on the base with 0652's patch: exit 0 for each, 121 theorems, no `sorry`, no `native_decide`; the 104 printed audits name Lean's three axioms at most ([results/pieces.txt](results/pieces.txt)). `leanchecker` was NOT RUN on them.

**Do the statements say what the reports say? Yes, and the reports don't hide what is missing.** Each says PARTIAL, and each list of what is open is right. Three things a hurried reader would miss:

| Theorem | About | What it is worth |
|---|---|---|
| `exact_bound`, `read_exact`, `adequate` (0656) | the parser itself, as 0652 rewrote it | the bound is enough, for every text. Part C has the same for all nine functions |
| `full_tree_iff666`, `full_defs_iff666` (0666), `actual_patterns_iff661` | **the reader itself**, not a copy: the unchanged `exprFuel` and `Decode.definition` | each successful reading has a certificate and the other way round. **But the certificate is the reader's own walk written as a relation**: with its fuel, its list of sites seen, its grounds. For a case analysis one premise is even "the computation `analysisPrefix666` gave this". So "exactly if" is true and tells a user little: what stands in the file isn't said in other words |
| `file_cert_conditional666` | a file | **says nothing new.** Its premises are that the file is admitted, that it was read to this tree, that *a second reader* (`sourceFragment661`, made for the tests) agrees, and that program, input and allowance are equal. The conclusion lists the premises again and adds the certificate |
| `source_cert666` | **a copy**: that second reader | nothing about files |
| `file_run_iff`, `admitted_unique` (0656) | the reader itself | right and useful, small: a run of a file is a run of its start. My `run_of_file` is the same idea |

The eight examples were compared by running compiled Lean and comparing printed programs. The reports say so.

**What nobody had seen, neither the delivery nor part C.** The reader compares trees with `==`, and Lean makes this comparison itself (`deriving BEq`). For a type that contains lists of itself Lean hides the result from its kernel: not even `null == null` can be shown to be true ([checks/opaque.lean](checks/opaque.lean)). The reader uses it at `export`, `scope`, the descriptors, at a missing `else` and at the two operands of an operation. So:

- no evaluation in the kernel could ever have finished, for any file, however small;
- nothing could be proved about what the reader makes of `add(s, s)` or of a missing `else`, beyond "if the hidden comparison says yes". 0666's certificate has two rules for this, `prim` and `primTwice`, which differ only in what the hidden comparison said.
