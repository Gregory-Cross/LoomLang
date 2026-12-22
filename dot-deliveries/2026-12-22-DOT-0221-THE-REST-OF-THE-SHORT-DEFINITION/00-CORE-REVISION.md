# Stage 0 — 0207 corrections (PROPOSED logical model)

SOURCE: 0207 corrected definition rules 1–24 at the separately bound 0207
commit; E3 11,15,33–35,51,53,65,118,122–124; PI 30,56.

Replace rule 3/4's arity sentence with: “The entry is a plain unary definition,
and each written call supplies exactly as many positive ordered positions as
its target has parameters; admission resolves all sites and binders before entry.”
The mathematical domain is already resolved, not a parser.

Replace rules 2,7,13: entry event has no activation; only its successful Commit
opens activation 1. Subsequent paid call/test/jump invokes a fresh activation.
Activation numbers here are chosen logical ordinals, not physical frame IDs.
An entry refusal or before-quote/hold cut creates none. Commit precedes body.

Replace rule 10's variable-size sentence: natural arithmetic checks W, holds
work and measures construction; emit ConstructionCheck only on refusal.
The internal affordability decision on success still exists. PairCheck on a
known-pair event remains a logical affordability record; never conflate it
with the separate arithmetic ConstructionCheck. A successful construction-only
guard cannot be inferred from absence of that recorded row alone.
Rule 18: a funded natural tuple index has a position decision even when the
validated headers suffice (empty tuple or index width exceeds arity width).
No digit access on header shortcut, no slot access outside. Wrong kind has
no position test. No position test before funded request.

Other 0207 formulas and exact grants remain; event frames include requested
pair, earlier origins, checked affordability, hold/stage/commit, local and
cumulative debit, remaining grant, and visible result. We preserve normalized
logical rows, explicitly *not* the E3 byte grammar, physical access proof,
or receipt provenance. Entry locus alpha=None; arithmetic ConstructionCheck
only on a construction refusal; logical Get position is separately named.
Record both deficits on known quotes, work primary. Selection sample is not
the terminal availability unless selection is uncommitted.

Plan: add funded construction-only refusals (tuple, case, natural addition)
and replace two interface-only controls with actual terminal program tests:
early entry work stop and paid tuple let/body local read. New cases exercise
complete event and end records, not a helper interface.

CHOSEN: this text speaks of admitted programs with finite written trees and
finite grants; malformed text validation, full pre-entry grounds and reader
receipt remain a separate judgment. We'll implement a bounded pre-entry
screen for the listed starts and explicitly distinguish any unsupported
case. Do not take historical 0207 outputs as new ground truth.
