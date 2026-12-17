# Stage 5 written-order checker R2: independent review

## Findings and verdict

**INFERENCE — PASS for installation as a separate, optional exact-snapshot gate on `9f422ca`.** Both current profiles reproduced; the three removals in each are accounted for by committed sequencing. The blank-filename diagnostic falls back to the containing input rather than emitting an unusable filename. The historical rewrite is unchanged and separately bound. This PASS is not approval of trace equivalence, any remaining exclusion's discharge, or any later snapshot.

1. **SOURCE — The current edition is exact and does not redefine historical rewrite.** The cloud scratch patch added only `STAGE5.md`, `baseline5.txt`, `controls5.py`, `edition5.json` and `stage5.py`; all preimages were absent and all five postimage lengths and digests matched `FILES.json` and the sealed package. All 23 current raw digests match the pinned committed tree. I independently checked the entire authenticated 66-blob archive and its checker/edition templates. R2 preserves R1's `rewrite`, replay pins and result map and retains its former `check` unchanged as `historical_check`. All four result paths actually differ on current main; to avoid conflating them, the R2 verifier compares the result map only to the historical source bytes. Historical rewrite reproduced all four files and the ledger byte for byte; current check refuses historical inputs and historical rewrite refuses current inputs. See `controls/application.json`, `baseline-scope.json` and `mode-boundary.json` in the controls directory.
2. **SOURCE — The specific card 0003 diagnostic gap is closed.** Empty and three-space filenames inserted in a valid flagged row now refuse with `blank flag filename` at `regular.tsv:41:3` or `edition5.json:14402:20` as applicable. The code rejects the changed row's blank name before using its coordinates, then diagnoses the first differing byte in the containing input. This requires the ordinary authenticated edition contract; it does not make the checker a witness of compiler provenance.
3. **SOURCE — 9 regular / 11 probe flags, no new selected position.** Using the committed runner's staging functions and OCaml 5.5.2, all 18 units in each current profile were re-annotated and all ten implementation units were passed to the pinned scanner. Every staged digest and both full inventories matched. The actual regular/probe TSVs are 1,032,861 / 1,753,691 bytes and 10,984 / 18,129 lines. The scanner controls identified 15 selected and eight unselected marks. Comparing the old and new fresh inventories by ordered position, complete expression and operand span, bytes and masks identified exactly three removed rows per profile and preserved each other flag. ACER verification was read-only; no native evaluator or production runner execution was used.
4. **INFERENCE — A reviewed check on this frozen tree, not a general ordering theorem.** The committed AG sequence is left lookup then right lookup, removing the historical request-order risk **from the inventory**, not proving the old trace had that order. The historical right-before-left request trace changed when the prior reviewer tested explicit left-before-right sequencing; the new code's explicit order alone does not certify trace equivalence. The active/retired table IDs and non-range metadata match across all 249/47 Admission and 1,535/125 Program entries; 23 of 25 Admission and 44 of 44 Program guard ranges were relocated with matching metadata. This is a table identity check, not proof of all inline instrumentation or execution. In addition, byte-stable surviving flagged expressions do not prove unchanged reaching contexts. The exact gate leaves those sites open and the separate guard-flow gate untouched.

## The three removals in each profile

**SOURCE — Locations are 1-based.** “Old regular/probe” refers to the previously reviewed subject `a985a7a`; the new raw and probe projections share these three line numbers. The matches were checked against fresh typed scans, not only counts.

| Removed site | Old regular / probe | New staged regular / probe (and raw) | Committed order |
|---|---|---|---|
| FC, `admission.ml` resolved-sort application | 322:30 / 390:55 | 502–505 / 570–573 | `slot_text id`, then `elements args`, then mapped `expression earlier`, then `family`. |
| FC, `admission.ml` indexed literal | 346:25 / 420:50 | 530–532 / 604–606 | `slot_value v`, then `resolve earlier sort`, then `literal`. This is not the separate walk-literal branch at raw 669–671. |
| AG, `program.ml` shared metered Add/Sub helper | 3788:33 / 4087:33 | 3846–3848 / 4145–4147 | Obtain the left digits and then the right digits from `naturals.digits_of`, then pass the two obtained values to `Core.view`. The pre-stage-five raw comparison had been at 3915. |

**SOURCE — Scanner scope on changed lines.** The old runtime divider was raw/probe 2691 and staged regular 2484. At `9f422ca` it is raw/probe 2719 and staged regular 2512; there is no selected Program flag from that divider to EOF. Three expressions on changed Program lines in each profile are still in the existing scanner's stdlib-only class (regular/probe 1178/1289, 3868/4167 and 3876/4175); their recorded masks are respectively `64,64`, `81,0,80`, and `64,80`. No new discount was added. The positive check pins the **whole** source roster, both staged profiles, ordered flag records and full TSVs, not just the runtime interval. The historical rewrite's selector still uses its original divider-to-EOF rule and reproduces its 141 lifts (366 bindings) and ledger. `PROGRAM-INPUT.md` is part of the AG commit but not a gate input.

## Every surviving exclusion, with reason

**SOURCE — These are the retained sites listed in the sealed CHANGES.md; the fresh inventory independently found exactly these.** The reasons remain qualifications, not newly proved discharges.

| File and regular / probe position | Reason retained |
|---|---|
| Nat 35:22 / 35:22 | Equal-length and nonnegative loop-index conditions protect both indexed limbs. |
| Nat 36:27 / 36:27 | The final indexed comparison follows the negative-index exit. |
| Nat 49:13 / 49:13 | Both limb calls use zero extension for absent high limbs. |
| Nat 63:15 / 63:15 | The left index is bounded and the right limb zero-extended. |
| Nat 90:15 / 90:15 | Limb reads precede the next carry update. |
| Nat 107:15 / 107:15 | The bounded left read and right limb precede the borrow update. |
| Nat 169:3 / 169:3 | Completed-quotient normalization and the private remainder require the independence argument. |
| Program 445:7 / 537:7 | Parent tag versus recursive subpattern can change fresh-token insertion order. |
| Program 825:3 / 924:3 | `none_tag` and definitions can exchange fresh tag assignments. |
| Program probe only 1227:218 | Decimal observations could move before a failed payload. |
| Program probe only 2611:11 | An index observation could move before a failed nested expression. |

**PROPOSED — Use as stage four was used:** externally authenticate the optional gate and its inputs, generate fresh annotations and both inventories in one isolated serial workflow, and keep the resulting receipt. Exact supplied staged files and rows can pass even if the annotation files are removed; that is an intentional boundary, not a freshness attestation. Any CAPPED result remains a refusal. Do not repin an unreviewed tree in place or treat this report as installing the tool.

## Negative controls and independent cross-check

**SOURCE — 55 main control invocations:** 54 negative cases exited 1 with empty stdout and one predicted JSON diagnostic, and the exact-no-annotations positive accepted. The scripts reuse our card 0002/0003 tests, reanchored to the current checked code. In particular, the former runtime cons is gone, so the line, Boolean and numeric controls now target a surviving pattern-constructor row. The ten companion controls returned eight predicted refusals and two intended acceptances. All thirteen sealed permanent controls reproduced the exact before/after mutation digests, offsets, paths and complete typed diagnostics; all six sealed extra controls matched the mutation digest and diagnosis. No author harness was run. Full sites and typed values are in `controls/challenges_r2.json`.

| Control | First differing site actually reported |
|---|---|
| Restore nested B8 price call | Raw `src/program.ml:2911:17` |
| Swap the two reads of the shared `!commits` cell | Raw `src/program.ml:3610:54` |
| Add an unlisted nested runtime call | Raw `src/program.ml:5321:1`; isolated freshly scanned flags at regular 5017:22, probe 5321:22 |
| Edit retained flag line or Boolean → integer | Probe `program.ml:537:7` |
| Edit retained integer column → real or change its value | Regular `program.ml:445:7` |
| Delete, duplicate, swap or replace an ordered flag | `nat.ml:35:22` for these controls |
| Present runner with one extra LF | `run.py:1302:1` |
| Remove or blank filename | Containing file: the two TSV blank variants use `regular.tsv:41:3`; the two edition blank variants use `edition5.json:14402:20` (missing key 14402:12). Probe whitespace/replacement and historical/rewrite variants also refuse. |
| Change historical result digest | `edition5.json:15735:24`, in check and rewrite |
| New FC admission negative | Undo the `literal` sequencing at raw 604–606: `src/admission.ml:604:14`. |
| New AG Add-only negative | Swap left/right reads inside `sum_scan` (not the shared Add/Sub helper): `src/program.ml:3092:11`. |
| Additional AG negative | Reintroduce the shared `digits_of` competition: `src/program.ml:4145:9`. |

**SOURCE — Resource and mode boundaries.** 250,001 lines refuse as CAPPED; exactly 250,000 altered lines refuse as ordinary byte drift. Other prior controls cover wrong root, tool/staged-byte changes, raw Nat or reader changes, typed flag and inactive history changes, and omitted runner binding. Locked source bytes and inventories, not merely counts, determine acceptance.

**SOURCE — Second private reviewer.** Independently validated all 66 archive objects, prior R1 and fresh R2 data, the entire historical replay, and all 20 surviving rows across profiles including unchanged-line mapping, full span/operand bytes and per-operand ghost bits and masks. Among scanner position spans touching edited lines, regular had 547 and probe 551; none was selected. Its 22 extra controls each gave a full typed refusal and empty stdout, including other FC/AG mutations, blank names at the tail with different whitespace, stale scans, historical type/filename drift and cross-mode result rebinding. It independently verified all 13 main author receipts against our control outputs and agrees with PASS at the stated scope. See `controls/cross_r2.json`.

**SOURCE — Typed counterfactuals.** In eight further isolated trials we reannotated the changed staged module and rescanned all ten, then gave the checker pristine raw and staged source inputs with only the substituted TSV. Each adds exactly one selected row and refuses at that row. Reintroducing the FC apply, FC literal and AG shared digits competitions gives regular/probe sites 502:17 / 570:42, 530:13 / 604:38, and 3846:33 / 4145:33. The Add-only parallel-binding counterfactual gives 2820:7 / 3092:7. These are mutated scanner inputs, not results of running the evaluator. See `controls/typed_rollbacks.json`.
