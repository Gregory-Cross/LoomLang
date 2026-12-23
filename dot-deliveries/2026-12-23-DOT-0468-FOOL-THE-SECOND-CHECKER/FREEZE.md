# Page-only predictions (before implementation read)
INFERENCE, from CERTIFY.md and 01-relation.md alone, ranked by consequence:
1. A row or helper argument which is read by the runtime but not explicitly checked, particularly first/parent/position/written/binder_site, can preserve ordinary result and corrupt exact record.
2. Incorrect state reconciliation at a join or tail jump may substitute a stale cell of identical value on simple tests; test distinct values and later reads.
3. A wrong or unsupported helper return branch, altered stop cleanup or wrong exit code may only matter at a scheduled/refused event.
4. Capacity arrays underestimated for nested frames and tail transitions may fail only on deep starts; a finite tested depth cannot establish a universal invariant.
5. Text parsing could mistake ignored C syntax for harmless whitespace; test valid harmless renaming, parentheses and comments, and altered constants, not memory faults.
6. Runtime premises T2/T4/T8 are especially exposed: quote/commit/visit/projection order is external to checker; a wrong helper may be accepted with unaltered text. Only logical record/value faults will be tested.
7. An image with wrong literal ground or subject should refuse admission; distinguish refusal from wrong record and from compile failure.
Prediction: most obvious structural wrong texts refused, some harmless equivalents refused, independent runtime faults not detectable by text-only checker. No assumption of actual missed mutations. Tests frozen separately before execution.
