# Independent blind reader

Method: invoked the supplied diagnostic separately on each pair, then checked the named member against the written start, operand/subject producers in the matching prefix, and E3 Edition rules. The first reported member is the tool's first structured difference, not necessarily the causal defect. No later-record correctness claim follows. Raw records and actual private event values are not reproduced.

| Blind pair | Line | First member | Category | Governing E3 rule and judgment |
|---|---:|---|---|---|
| 00 | 6 | attempted_debit.1 | Arithmetic result size / debit discrepancy | E3-b `add.natural`: exact sum determines construction by its binary width. E3-h paid attempted_debit equals the paid pair. Applying the operand rule supports the reference member, not the other. |
| 01 | 4 | deficits.1 | Measured construction deficit discrepancy | E3-b `sub.natural` and funded sizing: construction is width of truncated difference; on construction refusal the deficit is measured width minus available construction. E3-e measured-request and deficit rule. Supports reference, not other. |
| 02 | 4 | subject_header.alternative | Subject constructor header discrepancy | E3-c analysis selects the actual subject tag; E3-e analysis-select includes subject_header; E3-h header gives actual case alternative. The subject reference resolves to the outer constructor, not its payload. Supports reference, not other. |
| 03 | 9 | private_projection_accesses.1.position | Projection slot position discrepancy | E3-e projection visits construction slots in field order; E3-h projection construction-slot positions count from one. The first slot access must be for the first field. Supports reference, not other. |
| 04 | 49 | fragments.3.in_range | Tuple index boundary discrepancy | E3-b `get.inside` requires i<j; `get.outside` applies i>=j. E3-h PositionCheck records in_range. The obtained index lies at the exclusive upper boundary. Supports reference, not other. |
| 05 | 60 | fragments.3.arity | Tuple length discrepancy | E3-b `length.tuple` counts actual field positions including aliases, E3-h Stage records arity. Count of the obtained tuple's positions supports reference, not other. |
| 06 | 3 | fragments.3.result_source | Wrong-kind result-source discrepancy | E3-b `length.wrong-kind` retains admitted none; E3-h Stage for wrong-kind get or length records admitted-none result_source with reference. Supports reference, not other. |
| 07 | 13 | event_debit.0 | Paid arithmetic work discrepancy | E3-b `sub.natural` charges work computed from operand widths regardless of equal operands. E3-h event_debit is the pair for a paid event, rather than a free shortcut. Supports reference, not other. |
| 08 | 6 | event_debit.0 | Paid comparison work discrepancy | E3-b `compare.same-width` charges its full width-based work even when operands are equal. E3-h event_debit is the pair for a paid event. Supports reference, not other. |
| 09 | 8 | event_debit.0 | Paid field selection work discrepancy | E3-b `get.inside` charges positive work for funded field selection despite zero construction. E3-h event_debit is the paid pair. Supports reference, not other. |

Scope: ten first-difference judgments, no fault-catalog consultation. All ten are structured-field divergences; no transport, encoding, missing-line or extra-line diagnosis arises on these ten pairs. These conclusions are limited to the inspected fields and governing rules, not global equivalence or origin of the changes.
