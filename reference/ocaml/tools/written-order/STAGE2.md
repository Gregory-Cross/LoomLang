# Stage two usage

SOURCE. A profile is a source projection. A position is an expression with sibling inputs. A flag is an inventory row selected by the effect predicate. A gate is a predicate on evidence. The original DESIGN.md describes the Admission edition. Its files remain separate.

PROPOSED. Reject any newly competing position in either profile. Reject changes to an inherited position, dependency, projection, controlling context or effect summary until reviewed. A fresh inventory must cover every implementation in both profiles. Missing, capped, unrecognized or ambiguous evidence requires review. The exact edition check deliberately refuses even benign source drift. A new edition may narrow this by demonstrating one-to-one unchanged dependencies and contexts. Never approve by counts.

SOURCE. Generate fresh annotations for the 18 runner-staged files in each of regular and probe, using the pinned compiler and interfaces in dependency order. Use the shared slots and host cap. In each annotated directory use this argument order and a fresh destination named regular.tsv or probe.tsv.

    ocaml -noinit -noprompt -I +compiler-libs ocamlcommon.cma PATH/scan2.ml OUT.tsv nat json json_in probe_switch core resolved_graph arithmetic program admission driver

SOURCE. Under the cap with Python assertions on, use the corresponding reference/ocaml root, parent of those two typed directories, and directory containing the two inventories.

    python -B PATH/stage2.py rewrite BASE TYPED SCANS FRESH_OUT
    python -B PATH/stage2.py check SUBJECT TYPED_AFTER SCANS_AFTER

SOURCE. Rewrite emits the six product files and offsets.json outside the tree. Check verifies this exact product edition. The tool, scan, control, source, location, effect and staged bindings are in edition2.json. Check the package binding independently before use. The checker consumes supplied inventories and cannot attest how they were generated. Generate them anew. This is a proposed separate check with no runner or source-gate hook.

SOURCE. scan2.ml records applications including the function, tuples, match inputs, constructors, cons, records, arrays, assignment fields, simultaneous and recursive bindings, loop endpoints and structure groups. It omits direct primitive short circuits. A discount on a named external requires a persistent root and equality of the typed declaration UID with the value resolved in the initial interface environment. Local definitions are followed by UID. Qualified export lookup also requires the persistent unit check. The scanner still relies on these exact staged interfaces, library summaries, export layout and compiler. It is not a general proof for arbitrary rebinding, abstract callbacks, new syntax or stale annotations.

SOURCE. Masks use union. Raise 1, output 2, mutation 4 and diagnostics 8 count directly. Read 16 counts beside mutation. Unknown calls carry conservative effects. Bit 64 marks a discharged library operation. Bit 128 marks a named diagnostic route. Two counted operands flag a row. Positions in the inherited inventory stay open pending their separate dispositions. Bounds are 250000 expressions or inventory lines, 48 alias levels and 256 effect rounds. Exceeding a bound fails.

SOURCE. Compile controls2.ml as controls.ml in isolation with annotations, scan stem controls, and match each marked refuse line to its single named form and each pass line to none. Include the two shadow declarations. The constructor transformation is checked separately by evaluating the lifted Pair fixture. Retain both staged profiles and their source digests whenever reissuing the check.
