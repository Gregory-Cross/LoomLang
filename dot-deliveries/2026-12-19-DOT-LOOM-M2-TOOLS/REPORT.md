# Card 0049 | M2 Python functional review

**Verdict: 1 bug, 1 issue, 0 nits.** Duplicate frame measurements are silently overwritten, and a changed-call test can accept an unrelated refusal as expected evidence. No pinned-workflow line-ending defect was established. These are author review findings, not independent release acceptance.

**Subject:** public Gregory-Cross/LoomLang, commit `e143fc797797942edcf5c70a49d58b83851fb318` (verified by `git rev-parse HEAD`). Review of selected compiler/m2 Python development tools only. No native build, child launch, external evidence execution, repository source changes, or production acceptance claim. Findings below used AST-selected source functions and local stand-ins; untouched source is available in the scratch checkout. This is not an exhaustive audit.

## 1. Bug — duplicate frame measurements are silently overwritten at the CLI

**SOURCE:** `compiler/m2/machine/a1_bundle.py:75–77,85–95`. The CLI asks for `--frame FUNCTION=BYTES` “once for each generated function”. Repeated options collect pairs, then `dict(args.frame)` discards all but the last value for a name. The finished-bundle path receives only that collapsed map. Its function-coverage and measurement checks (`a1_bundle.py:60–68`) cannot recover input multiplicity.

**Distinguishing control / attempted falsification:** Execute the exact AST-selected `measured` and `main` with standard argparse, stand-ins for file outputs and bundle finishing, and explicit `--fill-frame 0` (so this is the finished-bundle branch). A single `root=32` and the duplicate sequence `root=16, root=32` both deliver `{root: 32}`; reversing the duplicate delivers `{root: 16}`. This rules out first-wins, rejection, and a sizing-only explanation. No finished image or acceptance of an incorrect frame was tested.

**INFERENCE:** A transcription mistake can be resolved invisibly by CLI order. Independent image comparison remains separate. **PROPOSED:** Refuse a repeated name before converting the option list to a map in both sizing and final modes. Preserve one-entry behavior and test duplicated equal values as well as conflicting values in both orders.

## 2. Issue — changed-call regression treats an unrelated refusal as evidence

**SOURCE:** `compiler/m2/development/a1_frames.py:50–58,240–264`. The `changed` check unpacks either a dictionary check or ValueError text. Every nonempty diagnostic other than `planned calls` avoids the failure condition; only `planned calls` is checked for a caller name. The (60,25) aggregate counts total arms and those labelled `planned calls`, so it cannot distinguish unrelated refusal from any expected non-`planned calls` refusal. In comparison, the narrower `compare` section at lines 197–223 asserts exact records. The image checker compares B before checking individual ordered call lists (`compiler/m2/machine/check_image.py:75–92`).

**Distinguishing control / attempted falsification:** On a tiny synthetic function graph, the unchanged edge matches; both changed arms return `ValueError("unrelated diagnostic from mock dependency")`. The actual `changed` function reports its per-program row as passing with `wrong=[]`. The toy naturally fails the fixed 60/25 aggregate because it is not the full fixture. On the full fixture, replacing any individual non-`planned calls` refusal with unrelated nonempty text leaves both aggregate counts unchanged (source-level consequence, not an installed run). Some replacements form cycles, so demanding `planned stack bound` uniformly would be wrong.

**INFERENCE:** This limits what the development suite establishes about the responsible detector. It does not show that the actual checker gave an incorrect result, nor undo the independent measurements recorded in the B4b exit note. **PROPOSED:** Derive expected outcomes independently from each synthetic graph: cycle refusal; changed B with root and expected/actual B; or equal B with the exact caller and ordered calls. Keep these separate from generic infrastructure failure and keep the aggregate as a supplemental check.

## Line-ending assessment — no pinned-workflow defect established

`compiler/m2/development/twins.py:104–108,128–157` decodes source bytes without newline normalization, uses complete ordered lines as anchors and compares exact reconstruction. An ordinary scratch example confirms a two-line LF string cannot serve as an exact anchor in CRLF text. However `.gitattributes:1` explicitly disables Git line-ending conversion, archive bytes are pinned, and exact reconstruction is a stated contract. Mixed newline copies outside that contract are not evidence of a pinned-workflow bug; do not normalize sealed inputs.

## Prior-art and scope check

Consulted `compiler/m2/OPEN-ITEM.md` (including A-1b stack and tracked F4/F5/F6/open limits), `compiler/m2/CONFORMANCE.md`, `docs/spec/evaluator/UNMATCHED.md`, `docs/design/DECISIONS.md`, and relevant Python module docstrings. Neither reported finding appeared in these tracked entries; no claim about off-repo reviews. Unmatched-call semantics, the B4b stack margin, and reference/compiled equivalence are not re-adjudicated.
