# Where the compiler's tools name a profile, or count one value for each event

SOURCE, found by search in `compiler/m2` of the tree with all patches. "Now" says what my patches do there. File names without a folder are in `integration`.

## The gate

| Place | What it knows of a profile | Now |
|---|---|---|
| `p2_resolve.py`, `VERSIONS` | which form the record of the program has | a4-pair is `P2-3`, as the compiler writes it |
| `p2_resolve.py`, `_Reader.node` | the operations of a `prim` | a table for each version; the seven only under `P2-3` |
| `p2_verify.py`, four tests for `P2-2` | binary numbers, cases and declarations | every version after the first |
| `p2_receive.py`, `ELSEWHERE` | names that edition 2's reader hands on | a4-pair added. Before, its reader took the name for an unknown one |
| `p2_receive_e3.py`, `PROFILES` | whose documents it reads | a4-pair added |
| `p2_receive_e3.py`, `_screened` | which operations may not have an analysis as an operand | the seven added |
| `p2_receive_e3.py`, `_waits` | which operations can share an operand | the seven added |
| `p2_receive_e3.py`, `_written` (two tests for a3a-pair) | the rows that a3a-pair lacks | unchanged, right for a4-pair |
| `p2_gate.py`, `_purchase` | which profiles have a row, and which may only report | a4-pair has rows; its programs that only report are withheld |
| `p2_runs.py`, `E3_SUITES`, `family`, `exception`, `silent`, `table` | the tables, the kind of a run, what is counted apart | the kind "E4" with the table `E4-A4`; `untabled` is new |

**One value for each operation:** no place in the gate assumes it. The gate sees no record of a run.

## The comparer

| Place | Now |
|---|---|
| `development/stream_compare.py`, `Ending`: `== "a3b-pair"` | a list with a4-pair |
| the same, `Names`: one name for each paid formation | a division gives three names or one, told by its price |
| `development/a1_form.py`, `misnamed`: uses `Names` for edition 3 | unchanged; `a4_compared.py` brings a rule of its own |
| `a1_compare.py`, `stop_record`: a guard's stop, made from the paid record | right where I tried it: 13 stops under the hold for `mul`, `divmod`, `shl`, `shr` and `xor`, made by it, equal the evaluator's (results/as-strict-as-before.txt) |

## Left as they are, to be opened with the table of stored starts

| Place | What will be missing |
|---|---|
| `machine/a1_emit.py`, `later` | the suite `E4-A4`. Without it a row is taken for one of edition 1 |
| `a1_compare.py`, `REFUSALS_E3`, `BUILD_REFUSALS_E3` | texts that say `a3[ab]-pair` |
| `a1_compare.py`, `RESOURCE_ERRORS` | the words `division buffer`, `quote capacity` and `account capacity` |
| `development/a1_sparse.py`, line 1111; `development/a1_e3_rows.py`, `SUITES` | the suite |
| `machine/resolution_capture.py`, `FORMS` | a4-pair. The capture is dormant and refuses the profile by name |
