# Program intake, edition three

SOURCE. A profile is a projection of the source. An inventory lists expressions and operand effects. A flag denotes at least two competing operands according to the scanner. A gate is a predicate on that evidence. This edition covers the beginning of program.ml through decode, including definitions it uses that occur before it. See STAGE2.md for the scanner, effect bits, limits, controls and annotation recipe. Use scan2.ml and controls2.ml unchanged.

PROPOSED. Refuse an additional flag in either profile. Require a fresh review for disappearance, substitution, location or effect drift and for any change to the source, runner, staged units, summaries or dependencies. Reject incomplete, stale, ambiguous or capped analysis. Compare inventories exactly even when totals agree. This edition intentionally refuses harmless drift too. A reviewed replacement edition can retire flags. No automatic baseline update.

SOURCE. Authenticate the edition and tools externally. From the corresponding reference/ocaml root stage each profile, freshly compile the 18 units and interfaces with annotations, and generate regular.tsv and probe.tsv as in STAGE2.md. Use isolated copies, the pinned compiler and library, the shared slots and the host cap. With assertions enabled under the cap, run the following commands on the indicated editions. PATH denotes the folder holding these tools.

    python -B PATH/stage3.py rewrite BASE TYPED_BEFORE SCANS_BEFORE FRESH_OUT
    python -B PATH/stage3.py check SUBJECT TYPED_AFTER SCANS_AFTER

SOURCE. BASE includes the stage-two postimage. Each TYPED directory contains regular and probe subdirectories. Rewrite emits four product files and offsets.json. The last file records half-open byte ranges, plans, retained cases and relocation runs [old start, old end, new start]. Check compares the subject with edition3.json. It has no runner or source-gate hook. Supplied inventories alone cannot establish freshness or toolchain identity.

INFERENCE. Treat every inherited flag as an open obligation until separately disposed of. The check only compares this edition under the scanner's assumptions. It does not establish effect completeness or preservation of outcomes on arbitrary inputs.
