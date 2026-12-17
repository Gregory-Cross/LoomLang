# POP R2 · first piece and subject label

PROPOSED frozen data for independent review. A start pairs one program with an offer context. A site is a named expression in a definition. Its form is the first element of the expression array. A profile selects the program’s interpretation. A digest is SHA-256 over the indicated bytes. One expectation fixes the output under one observer. One row fixes its build mode as well.

## Reading a row

**SOURCE.** ADDENDUM-1.md §A1.1 items 1–4 governs the proposed revision. The complete population stays together. Read the two fields in each element of `CONTROLS.json.rows`. Indices start at zero.

- `first_piece` is the first compiled replay on the new route. For each start, visit every member of `program.definitions` and every entry of its `sites` map, including unreachable definitions, unused sites and sites never executed. Collect the distinct expressions’ head tags. Either `call` or `let` anywhere gives `A-1b`. Otherwise assign `A-1a`. Grid, profile, names, operands, execution and emitter behavior play no part. The generator stops on tags outside the checked set of `literal`, `local`, `prim`, `call` and `let`.
- `qualified_label` is a display string. Append the unchanged reference input’s `context.program` to a source prefix with a slash. Both b13 lists use `b13`, the b2 list uses `b2`, the additional M1 starts use `M1`, and the mixed files use `E1/<file stem>`. The ten shared b2 selections retain b2 as their source. See `ORIGINS.json` and `SELECTION.json` for exact provenance and M1 coverage. The label never identifies a program for comparison.

**INFERENCE.** Join programs by the pair `(subject.sha256, profile)`. Hash the exact subject file, which encodes the reference input’s program as compact sorted-key UTF-8 JSON with one trailing LF. Check against `image_binding.subject_digest` and the offer’s `subject`, and verify the profile against both contexts. Distinct starts may share this pair. Retain the offer and start identity for expectation comparisons. Look up floors by `(variant, observer, build_mode)` and confirm `source_index` under MINIMA/FORMAT.md. Preserve the full 232-row order even when selecting one piece.

| Index | Start | Qualified label | Profile | First piece |
|---:|---|---|---|---|
| 1 | G26 | b13/P01 | b13-pair | A-1a |
| 181 | M1-B3-G14 | M1/P01 | b3-pair | A-1b |

**SOURCE.** The package’s SCAN.json lists each start, provenance, program digest, profile, label, distinct forms, every (definition, site, form) triple, first piece and four indices. MIX2 has profile b3-pair and a local read only. It remains at A-1a.

## Preservation boundary

**SOURCE.** The R1 claim string, image descriptions, receipts, offers, input labels and historical checks are retained. In particular, the builder string still says “A-1a builder at replay” even for the 76 moved rows. It supplies no compiled receipt. Use `first_piece` for scheduling and require fresh mode-specific bindings at replay. The b3 entry-owner check remains open at A-1b. The 95-row legacy replay stays separate.

**INFERENCE.** The only control edits are the new label and the value of the existing first piece. MINIMA/POP.json binds that file by path, length and digest. Only its derived `source.bytes` and `source.sha256` change. The complete floor array is byte-identical. CHECKS-R2.json and PRESERVATION-R2.json in the review package record the checks and original file locations.
