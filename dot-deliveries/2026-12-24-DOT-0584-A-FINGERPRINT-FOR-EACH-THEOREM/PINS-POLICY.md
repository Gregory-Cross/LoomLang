PROPOSED: keep the baseline pins in the reviewed source tree. CI rebuilds from
exact sources and audits kernel axioms; runs the fingerprint extractor and
comparison, checking both pipeline exits. Any moved/deleted/new pin is a review
item, not a reason to auto-update. A deliberate theorem/definition change:
show the old/new root list, declaration-level diff (rerun extractor retaining
only changed canonical declaration hashes), restate meaning, prove needed
properties and have independent review approve new pins. Tool/version/format
changes require rebaseline with explicit dual-run and review.

SOURCE: final E3/checks/pins.py pins EDITION.md and descriptor.json and verifies
descriptor digest named by the edition. These are external normative bytes,
not elaborated term dependencies: KEEP. E3/checks/quotes.py, compare.py,
faults.py and proof kernel/axiom checks are not replaced. Shelf/checks/Audit.lean
names the primary theorems, writes out statement examples, and unfolds Good/
GoodRows and selected encoding/math clauses. Keep these human-readable design
anchors initially; after approving baseline, repetitive type/definition shape
guards on precisely covered declarations can be retired as change detection,
not as independent semantic proof. Keep whole shelf JSON-to-kernel program
identity comparisons, runtime/compiled image equality tests, and checks on
attributes such as implemented_by (a code-generator redirect not necessarily
part of kernel declaration bytes). Never treat a pin match as validation of
an unreviewed baseline, proof nonvacuity, source/reader correspondence, or a
compiled program. Attribute-based reducibility, notation, simp metadata and
instance-table changes can change later elaboration; current fully elaborated
term dependencies capture selection, but not the whole elaborator environment.
