# Pre-run predictions

**INFERENCE** · All 13 direct fixtures should match the handwritten table, covering 12 distinct constructors. The role split should have one `Need_local` and one `Need_callable`. Five declaration/binder cases should have no path, three body cases should have the present root path `[]`, three should have present nested paths, and the two entry cases should have no location fields present. All 11 source positions should use the offset rather than their line or column. There should be 29 fact pairs in the 13 rows, at most three in a row, and no duplicate fact keys. The maximum exercised path length should be four. No bound should cap a check.

**PROPOSED** · These controls each change one modeled outcome (only the two swaps change two fact values). They must reach the stated comparison branch, rather than merely cause a nonzero exit.

| Control | Row | Predicted exact difference labels |
| --- | --- | --- |
| `swap_duplicate_indices` | DG | `facts.value.first_index`, `facts.value.second_index` |
| `drop_global_index` | BGC | `facts.missing.global_index` |
| `swap_roles_local_requirement` | WRL | `facts.value.actual_role`, `facts.value.required_role` |
| `swap_roles_callable_requirement` | WRC | `facts.value.actual_role`, `facts.value.required_role` |
| `collapse_arity_code` | NA | `code` |
| `collapse_arity_expected` | NA | `facts.value.expected` |
| `reverse_path` | UC | `at.path` |
| `assign_entry_location` | EM | `at.offset` |
| `offset_from_line` | RG | `at.offset` |
| `offset_from_column` | DG | `at.offset` |
| `erase_root_path` | UV | `at.path` |
| `invent_binder_path` | RB | `at.path` |
| `duplicate_fact` | NA | `facts.duplicate.name` |
| `numeric_fact_as_integer` | UDA | `facts.type.actual` |
| `wrong_status` | RG | `status` |
| `wrong_definition` | BGC | `at.definition` |
| `reverse_fact_order` (positive control) | BGC | None; same contract record, changed pair order. |

Predicted headline: 13/13 base matches, 16/16 negative controls caught at exactly the intended fields, one reordered positive control accepted, no runtime parser or compiler result.
