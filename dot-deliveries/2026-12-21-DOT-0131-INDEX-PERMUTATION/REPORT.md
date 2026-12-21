# DOT-0131: declaration-index permutation

**Verdict: SEALED, bounded author desk evidence.** All 36 selections matched their prewritten indexed predictions: 108 definition-owner slots, 288 expression rows, 108 call destinations, 108 unary argument links, 72 tuple child links and 144 local slots. All five planted differences were detected. Native Reader, Checker, evaluator and the existing fixture suite were **NOT RUN**. This is not a claim that a checker defect was found or that a compiler build passed.

## SOURCE: what is being checked

The separate public clone was at `928720a550f0a51cc93b88a417163b16562f5a94`; all five allowlisted file digests matched. See `INPUT_BINDINGS.json` and `SOURCE-VERIFY.log`. References below are to that pin.

- **Global names and binders:** `compiler/CHECKER.md` lines 3 and 9–14; `compiler/src/checker.ml` lines 100–106 and 112–148. Global indices are assigned in written order during collection, before parameter checks and body resolution. Only `def`, `add`, `sub`, `mul` and `tuple` are reserved. `row` is not an alias for `tuple`. Each declaration has one parameter, checked against reserved words and the complete global table. A parameter belongs only to its own body; there is no cross-body uniqueness check.
- **Bodies and entry:** `compiler/CHECKER.md` lines 13–16, 20, 37 and 39–45; `compiler/src/checker.ml` lines 161–189, 193–222 and 224–244. The checker resolves every body, including bodies not needed from the selected entry. It takes tuple children in order; each named call has one argument and a fixed definition index. Each bare reference to its own binder becomes local slot 0. Entry lookup happens after every body resolves, so changing an entry does not change the resolved definitions.
- **Data boundary:** `compiler/src/reader.mli` lines 1–22 and 44–55 describes the source, declaration and expression lists and spans supplied to the checker. `compiler/src/checker.ml` lines 3–15, 47–58, 168, 193–200 and 231–244 preserve the reader metadata; `compiler/src/checker.mli` lines 3–15 and 47–58 exposes the resolved forms and indexed access. The model assumes a successful read of the stated ASCII declarations and three validated entry words. The allowed reader interface does not prove actual tokenisation or precise native span endpoints. The LF and identifier spelling in the experiment are modeled from the stipulated input. No unlisted reader grammar or implementation was opened.

**SOURCE: pinned fixture inspection, not a run.** `compiler/fixtures/checker/cases.jsonl` has 82 rows. Line 20 (`accept.first-order`) covers shared `x` in two accepted bodies, a nonalphabetical definition table, a named call and a tuple, but not two distinct named call children. Line 21 (`accept.forward`) covers a forward call; line 24 covers unreachable definitions; line 26 covers ordered tuple children; lines 27–28 accept `row` as a global and a local respectively. Line 30 has three declarations without separator commas. Line 53 refuses a reference to another body's binder, and line 54 refuses unbound `row[x]`, not a built-in tuple. Lines 62–63 cover later and earlier global collisions. Lines 66–67 give body and child diagnostic order; line 77 has an LF inside an expression. No row mentions `row1` or freezes this three-declaration graph under all six written orders, both binder variants and all three entry selections. `FIXTURE-INSPECTION.log` records the text inspection.

## INFERENCE: fixed graph and indexed predictions

Let `M` be the identity of `main`, `R` of `row`, and `S` of `row1`. If `p` is a written order, `i_p` sends the declaration identity to its zero-based position there. In the checker-facing premise, every order collects the same three distinct nonreserved names. All definitions are unary; neither `x` nor `u,v,w` collides with them, and `tuple` is a constructor. Looking up any bare argument in its own body hits that body's binder; looking up a named head hits the complete global table even if the definition is later in the text. Each entry word is present after this check. The shared-spelling and identity-renamed sources consequently differ neither in admission nor in index data for a fixed written order.

The fixed identity graph has these eight expression occurrences. `[]` is a body root; each path component is a zero-based child number. A row with no destination is not a named call.

| Owner | Path | Form | Ordered child paths | Local slot | Named destination |
|---|---|---|---|---|---|
| M | `[]` | tuple | `[0]`, `[1]` | | |
| M | `[0]` | call | `[0,0]` | | R |
| M | `[0,0]` | local | | 0 | |
| M | `[1]` | call | `[1,0]` | | S |
| M | `[1,0]` | local | | 0 | |
| R | `[]` | call | `[0]` | | S |
| R | `[0]` | local | | 0 | |
| S | `[]` | local | | 0 | |

Applying `i_p` to owners, entry and call destinations gives the indexed prediction. Paths, ordered children and local slots are unchanged. This fully specifies the entries for both binder variants:

| Written order | Entry indices for `main,row,row1` | Owner/destination for `M:[0]` | Owner/destination for `M:[1]` | Owner/destination for `R:[]` |
|---|---|---|---|---|
| MRS | 0, 1, 2 | 0/1 | 0/2 | 1/2 |
| MSR | 0, 2, 1 | 0/2 | 0/1 | 2/1 |
| RMS | 1, 0, 2 | 1/0 | 1/2 | 0/2 |
| RSM | 2, 0, 1 | 2/0 | 2/1 | 0/1 |
| SMR | 1, 2, 0 | 1/2 | 1/0 | 2/0 |
| SRM | 2, 1, 0 | 2/1 | 2/0 | 1/0 |

`FIXTURES.json` contains the 12 exact sources after JSON decoding: shared `x` first, then `u,v,w` fixed to `M,R,S`, with one LF after each declaration and no top-level commas. `PREDICTIONS.json` was written and hashed before the comparing run; it contains all 36 full indexed tables, not just entries. The direct model parses those bytes, collects the name-to-index table, checks unary binders, resolves every body in written preorder, then selects the entry. `EDGES.json` contains the resulting 36 tables. In addition to comparing raw indices, it checks the fixed graph by applying the inverse index array to owners, call destinations and entry. This inverse is for comparison only; no evaluation or evaluator lookup by spelling was implemented or run.

`SOURCE-SPANS.json` holds the separate coordinate evidence. The desk convention is half-open absolute byte intervals, also carrying one-based line and column. Declaration spans end before LF. Moving a declaration can change its byte offset and line even when the identity and occurrence path do not change. For example, `R`'s root starts at byte 45 in MRS and byte 11 in RMS. Equal-length binder renaming does not move it. These are model coordinates, not claims equal to an unobserved native capture.

## INFERENCE: planted controls and their first differences

The comparison order is admission, entry, the owner array, then expression rows in written preorder and field order. The first entry witness is recorded separately where it is not the first difference overall. These are deliberate Python changes, not changes to Loom or evidence of faults in it.

| Planted change | Detections | First observed difference |
|---|---:|---|
| Sort global definitions and index the sorted table | 30/36 | Shared MSR, entry `main`: index 1 should own S but owns R. Entry `row` under the same order should be 2 but becomes 1. |
| Keep MRS indices after moving definitions | 30/36 | Shared MSR, entry `main`: owner 0, path `[0]`, written head `row` at byte 18. Destination should be 2 but is 1, which now names S. Entry `row` should be 2 but is 1. |
| Treat `row` as reserved | 36/36 | Shared MRS, entry `main`: global collection falsely refuses `row` at definition 1, bytes `[38,41)` (line 2 column 5 at start), before any body. |
| Reject reuse of a binder across bodies | 18/36 | Shared MRS, entry `main`: second `x` falsely refuses at definition 1, bytes `[42,43)` (line 2 column 9 at start), before any body. All 18 renamed controls stay admitted. |
| Reverse tuple children | 36/36 | Shared MRS, entry `main`: owner 0 path `[0]` has call destination 2 instead of 1. The head moves from `row` at `[18,21)` to `row1` at `[25,29)`. |

The six original MRS selections are controls for each index mutant. Sorting is a coherent reindexing, so an equality check only after inverse relabelling can forget that the numeric table has the wrong order. Keeping stale indices is incoherent with the written carrier and changes the identity of the destination. Reversed children can preserve tuple arity, local-slot counts and the unordered set of targets while changing the first ordered edge. These are reasons to check the full indexed table rather than an unordered edge set or just the selected entry.

**PROPOSED: minimal paper cases if isolating a later discrepancy.** One unary `row` definition suffices for reservation. Two unary definitions reusing `x` suffice for false cross-body uniqueness. Two definitions in nonlexical order with an entry on a moved definition suffice for both index faults; make one call to the other if isolating the in-body destination. One tuple with two different child forms, such as `tuple[x,tuple[]]`, suffices for reversal. No smaller number of declarations or children can exhibit the corresponding duplication or permutation. These reduced cases were not run.

## Reproduction, counts and limits

The recorded sequence is `SOURCE-VERIFY.log`, `PREDICTION.log`, `CHECK.log` and `CROSS-CHECK.log` (all UTC from the shell; see also `FIXTURE-INSPECTION.log`). In a fresh cloud directory containing the three delivered scripts, replay serially:

```sh
export LC_ALL=C PYTHONHASHSEED=0
ulimit -Sv 1048576
ulimit -Hv 1048576
python3 -B predict.py
sha256sum FIXTURES.json PREDICTIONS.json
timeout 20s python3 -B check.py
timeout 20s python3 -B audit_bytes.py
```

Python 3.12.16, Git 2.56.1, Linux x86-64 and GNU coreutils 9.7 were recorded. The address-space ceiling is 1 GiB. Each model made eight expression visits on each of 36 selections, against a limit of 16. The desk parser visited eight expressions once per source (96 visits), reusing each parse for its three selections; even allocating a full parse to a single selection costs 8 parse plus 8 resolver visits. The 180 mutation comparisons performed 1,008 resolver visits, never more than eight per mutant/selection, with 150 detected differences and 30 expected unchanged results. A separate literal-offset and inverse-written-order author check recovered 36 entries, 288 indexed rows and 300 separate spans. No requested model selection was CAPPED or NOT RUN.

**OPEN:** Native parser, resolver or evaluator agreement; actual reader span endpoints; any input outside these 12 byte strings and 36 selections; production integration, installation, owner acceptance and independent review. No source was changed and no whole suite, compiler import, or native command was used.
