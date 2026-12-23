# Review of Dot 0418, PREPARE-DIAGNOSTICS.patch: PASS WITH NITS (PROPOSED); harmless, but not worth taking in alone

Scope: targeted, `prepare` of `compiler/m2/machine/a1_emit.py` at f2d9b048, old tree against patched tree, with the repository's own edition files. The author's scripts and logs were not used.
Linux, Python 3.13.18, fixed hash seed, at most two processes. Scripts beside this file; each says its arguments in its first line.

## A. Verdicts and bytes
SOURCE (`gen.py`, `run.py`, `cmp.py`): 2,422 distinct starts out of 1,340 JSON and JSONL files of the tree, and 13,058 seeded mutants (seed 418) of 36 bases over 12 profiles: every place at least once, about 15 % with two faults.
Lanes: prepare for both observers and mixed; emit, bundle and finish in both modes; generated, jumping, call_sites. finish got made-up frame sizes.

| prepare, cells old -> new | starts | mutants |
|---|---:|---:|
| accepted -> accepted, equal digest | 6,194 | 13,382 |
| ValueError -> ValueError, same words | 1,069 | 16,673 |
| bare -> ValueError with new words | 3 | 7,238 |
| bare -> the same bare error | 0 | 1,881 |
| accepted <-> refused, or a digest changed | 0 | 0 |

Emit, bundle, finish and the three listings: 0 differences on both sets.
SOURCE: no old ValueError changes its words. Without a fixed hash seed six cells did, because `closure` in a2_subject.py walks a set: with two missing entries it names either. That is old, not of this patch.

SOURCE (`truth.py`, `ref.py`): `_outer_problem` was asked about EVERY document, also where prepare never asks it, and its sentence was checked against the document.
Mutants: 6,032 sentences, all true (missing means absent, the kind found is the kind there). 7,026 silent. It stays silent on all 568 mutants and all 2,177 starts that the evaluator takes in, so it never blames a right document. No document that the evaluator takes in gets a bare error from prepare, before or after.
One fault planted: 4,732 of 4,733 sentences name that place; the last is nit 1.
Against the evaluator, over the 2,432 mutants with new words: it refuses all of them; 1,890 at the same place, 541 at another, 1 inside. The others looked at are a renamed member (the evaluator names the new name, the patch the absent one), a second fault, or a profile of a wrong kind, where the evaluator goes on to `/fixture_key` or a site.

SOURCE (`edge.py`): RecursionError, MemoryError, the 8,000,000-byte cap and naturals of 100,000 digits behave as before; the deepest list taken is equal (9,997). An edition file without its digest still gives its KeyError for a right start. The failing path decodes twice: 0.5 s for 8 MB.

SOURCE: nothing in the repository matches on the old texts. `build_refusal` in a1_compare.py and `emitter` in a1_offer.py catch only ValueError and KeyError, so a TypeError that escaped them is now caught.
SOURCE: a1_emit.py has no digest pin in the tree (searched by its SHA-256 and by name). check_pins.py prints the same before and after; it ends INCOMPLETE, exit 2, on both here (its scanner's tool list is for Windows), so it is no pass.
SOURCE: the repository's own checks, same results old and new: the 143 rows of `a1_offer.emitter()` (`own.py`), a2_record, call_shapes, arm_shapes, export_shapes, rule_shapes, choice_shapes, test_a1_recording pass. test_a1_import, profile_names and a1_e3_rows stop on both for want of `_winapi`; strict_labels, e3_offer and twins_anchors stop on both for want of arguments.

## Nits, corrected in `fix.patch` (on top of the author's patch)
1. A definition by rules whose `rules` is missing or misspelt is told only `/program/definitions/d1/root: missing member; expected string`. The absence is true, the advice wrong. Smallest: `{"parameters":["p"],"rule":[],"sites":{}}` under a3b-pair. The fix adds "or rules in its place if the profile has them".
2. A definition's name goes into the text raw: a line feed splits the line, and `"\ud800"` gives a text that can't be written as UTF-8. The fix escapes what isn't printable.
3. `from None` hides the first error, so a fault of the writer on a document that also has an outer fault leaves no trace (example: a broken edition file and a start without `grant`). The fix chains it.
SOURCE: with the fix the comparison gives the same counts and 0 faults, truth 0 false, and the 143 rows pass. The one "another place" row stays, since the pointer is still `/root`.

## B. What is left, and whether to take it
SOURCE: old prepare gave bare errors on 3,059 mutants, 45 source lines. New: 627 (20 %), 20 lines. Top: `a1_emit.py` `require(site[0]!="literal" ...)` 222; a2_subject.py `kind = item[0]` 166, `require(kind in ...)` 114, `require(what in at` 42, `rule["patterns"]` 14, `reversed(below)` 12. Nearly all are the shape of a site.
SOURCE, trial not proposed as text: one row for each form of a site, asked in the same place, takes 627 to 34. My first table lacked the form `for` of b13, and so its check named a fault in 56 starts and 27 mutants that the evaluator takes in: such a table must be made from the evaluator's own list.

**The finding that counts** (SOURCE, `reach.py`): the patch sits behind the wrong door. `a1_bundle.main` calls emit first and prepare last, and emit isn't wrapped. Of the 2,432 mutants with new words, emit stops 1,344 earlier with a bare error and 756 with words of its own; 332 (14 %) reach the new text there.
Smallest example: a start without `context`; `a1_bundle.py` still ends in `KeyError: 'context'`. The launcher and a1_compare.py call prepare only for a start that already has an image.
SOURCE: asked about the 1,640 mutants on which emit gives a bare error, the same `_outer_problem` names a true fault in 1,544 (94 %).
PROPOSED: wait. When it is taken, put one wrapper around both emit and prepare, asked only after a bare error, so the skeletons that development scripts give to emit still pass. NOT RUN as a patch.
INFERENCE: a table of a right document (0422) used in that same place would replace `_outer_problem` whole and cover the sites; the wrapper would stay. 0422's own report advises a table for tests only, and its table wrongly refuses 18 cells, so it can't stand BEFORE prepare as a gate. Only after a failure is it harmless.
Cost of waiting: none found; no verdict or byte depends on it. Trigger: the 0422 decision, or the first outside user of `a1_bundle.py`.

## C. Planted faults (`plant.sh`, first 4,000 mutants)
SOURCE: nothing planted: exit 0. Each of the seven others: exit 1. Wrapper returns instead of raising: 486 changed verdicts. A right start refused: 9,351 cells. One byte of the offer: 756. One byte of the C: 3,732. A wrong member in the text: 1,633 false sentences. A wrong kind: 410. A member that may be missing demanded: 163 documents that the evaluator takes in.

## NOT RUN
Windows builds, images, the offers in an image; the author's panel; plants of a1_emit (`plant=`) old against new; other Python versions; an adoption or freeze check.
