# Program before execution, edition four

SOURCE. A profile is a source projection. A flag is a typed expression with two or more operands counted by the effect rule. An inventory lists positions and operand summaries. A gate is a predicate on evidence. The base is the stage-three product. The subject is the four-file pre-entry change. This proposal uses the existing scan2.ml and controls2.ml unchanged.

PROPOSED. Refuse every added flag in either profile. Require separate review for changes to an inherited position, its effects or its dependencies. Use exact source, tool, staged-unit, ordered flag and whole inventory equality for this edition. Even a disappearance, a harmless shift, a stale scan or a same-count exchange requires a new reviewed edition. Never learn an exception from the run it is checking. Stop on any missing input, unsupported construction, ambiguity, timeout or reached bound. A refusal asks for review and does not diagnose a semantic bug.

SOURCE. Authenticate this edition, the toolchain, runner inputs and interfaces externally. From clean, isolated staging directories follow STAGE2.md to annotate all 18 units in each profile and run scan2.ml on every implementation, with ORDER_REGULAR=1 only for regular. Supply the resulting regular.tsv and probe.tsv under SCANS and the staged units under TYPED/regular and TYPED/probe. Use the host cap, slots and serial checks. Run with assertions enabled. ROOT is the corresponding reference/ocaml directory.

    python -B PATH/stage4.py check SUBJECT TYPED_AFTER SCANS_AFTER
    python -B PATH/stage4.py rewrite BASE TYPED_BEFORE SCANS_BEFORE FRESH_OUTPUT

SOURCE. The second command reconstructs the four product files and offsets.json. Neither command builds annotations or proves that supplied inventories came from those annotations. Fresh generation and external authentication are required. This is a separate proposal with no runner, build or guard-gate hook. Exact equality deliberately retains unresolved positions including the two decode parents, Written_case and tuple-member classification. The rule covers the scanner's vocabulary and summaries only. The older editions still describe their own snapshots.

PROPOSED. For each independent check, compile controls2.ml as controls.ml in isolation and compare all 23 annotated lines to the expected forms, 15 refusals and eight passes. Challenge the checker with drift in the runner, staged unit, inserted, replaced and dropped position, non-flag inventory and over-limit input. Each must refuse. Check the full table even if totals match. See STAGE2.md for the bit masks, compiler assumptions and bounds.
