# DOT-0136: Flag retention and invocation priority

**PASS for the bounded, parser-only author check.** The frozen predictions matched the separate synthetic scanner on **14/14** vectors, including **13 parser refusals and one `Ok`**. All **10/10** single-fault controls were detected, including each of the four independently observable zero fields. No Loom executable was started, and `--program -` was never used to open anything. This is not native or compiled conformance evidence.

## Premise and source

**SOURCE.** The three listed public blobs were verified at `928720a550f0a51cc93b88a417163b16562f5a94`; see `INPUT_BINDINGS.json` and `PUBLIC-PIN.log`.

| Question | Pinned source | Rule used |
|---|---|---|
| What is a token/value? | `compiler/DRIVER.md`, **Invocation**, lines 10–15; `compiler/src/driver.ml:3–11` | A value can be `-` or `-1`, but not a token beginning with `--`. Entry and numeral spellings are checked separately. `0` is a numeral; `01` and `-1` are not. The invocation prose is a proposed development contract. |
| What does the scan retain? | `compiler/src/driver.ml:13–26` | Scan begins at `argv.(1)`; it reports `i - 1` as a decimal string in `argv_index`. Unknown is decided first, duplicate next, missing value next. Only a complete recognized pair is added; the first structural error stops collection. |
| What survives a later refusal? | `compiler/src/driver.ml:27–34`; `compiler/src/run_record.ml:41–57,61–68` | Project valid entry, input, budget and valid limit overrides from the collected prefix before returning the structural outcome. A malformed but collected argument is present in the scan map; its public projection can still be absent. Both limits start from the same context default. |
| What happens once the scan ends cleanly? | `compiler/src/driver.ml:35–47`; `compiler/DRIVER.md:15` | Missing required flags in program/entry/input/fuel order; then malformed entry, input, fuel, source limit, value limit. An invalid limit does not overwrite the default, and limit priority does not depend on argv order. |
| Where does this check stop? | `compiler/src/driver.ml:116–121,149–151`; `compiler/src/run_record.ml:54–57,115–125` | The parser only returns `Error outcome` or the four raw operand strings. Opening the file is the next distinct operation; no definition has been selected at the parser boundary. The checked fields are logical values, not an encoded report or process exit. |

**INFERENCE.** The default `D = "1048576"` for each limit is a premise from `DRIVER.md:13`. The selected implementation at `run_record.ml:54–57` initializes both from `Reader.default_source_limit`; the defining dependency is outside the inputs and was not followed. The other checked values bind to the parser source above. These are host invocation spellings, not judgments about an admitted Loom sort, theory or carrier.

## Ordered predictions and measured results

**INFERENCE.** The following is the handwritten derivation; the final scanner matched every row, including exact ordered facts, field values and the collected prefix. In the tables, `A.` expands to `invoke.arguments.`, `∅` is null, and displayed decimal values denote strings. Only structural errors have an `argv_index` fact. `FLAGS.json` gives the complete literal vectors and expected fields; `ACTUAL.json` gives the separate observations.

### A: structural stops

The executable token `loom-b` is outside the index count. All four rows collect exactly `0: --entry _x`, `2: --input -1`, `4: --fuel 0`, `6: --max-source-bytes 0`. They all stop at index **8**. The retained context is `(entry, input, budget; source, value) = ("_x", ∅, "0"; "0", D)` in each row, even though input is invalid and no program was obtained.

| Case | Tail from token 8 | Exact result code | Facts in order | Stop boundary |
|---|---|---|---|---|
| A0 | `--bogus --max-value-bytes 0` | `A.unknown_flag` | `token="--bogus"`, `argv_index="8"` | The suffix limit at 9 never enters the map. |
| A1 | `--entry --bogus` | `A.duplicate_flag` | `flag="--entry"`, `argv_index="8"` | Duplicate beats a would-be missing value. Token 9 is not diagnosed. |
| A2 | `--program --bogus` | `A.missing_value` | `flag="--program"`, `argv_index="8"` | Fresh recognized flag peeks at 9; token 9 is neither collected as a value nor visited as the next flag. |
| A3 | `--entry z` | `A.duplicate_flag` | `flag="--entry"`, `argv_index="8"` | A well-spelled rival `z` still does not replace `_x`. |

### P: missing required flags

The scanner reaches end-of-argv in all four rows. Each collected prefix is a prefix of `0: --program -`, `2: --entry 9x`, `4: --input 01`, `6: --fuel -1`. All have outcome `A.missing_flag`; retained `(entry, input, budget; source, value)` is `(∅, ∅, ∅; D, D)` throughout.

| Case | Pairs collected | Entire facts list |
|---|---:|---|
| P0 | 0 | `flag="--program"` |
| P1 | 1 | `flag="--entry"` |
| P2 | 2 | `flag="--input"` |
| P3 | 3 | `flag="--fuel"` |

P1 demonstrates that a single hyphen was obtained as a program token. P2 has a present but malformed entry and still reports missing input. P3 additionally has a present but malformed input and still reports missing fuel. None of those decisions validates a Loom input.

### R: cumulative repairs

Every row collects all six pairs, at indices `0,2,4,6,8,10`, with the **value** limit at 8 and the **source** limit at 10. Each row includes the preceding repairs. R0 is the original fully supplied vector, not an additional separate case.

| Case | Adjacent repair | Exact result code or tuple | Facts in order | Entry / input / budget | Source / value limits |
|---|---|---|---|---|---|
| R0 | none | `A.malformed_entry` | `token="9x"` | `∅ / ∅ / ∅` | `D / D` |
| R1 | entry `f` | `invoke.bad_input` | `token="01"` | `f / ∅ / ∅` | `D / D` |
| R2 | input `0` | `invoke.bad_fuel` | `token="-1"` | `f / 0 / ∅` | `D / D` |
| R3 | fuel `2` | `A.bad_tool_limit` | `flag="--max-source-bytes"`, `token="-1"` | `f / 0 / 2` | `D / D` |
| R4 | source limit `0` | `A.bad_tool_limit` | `flag="--max-value-bytes"`, `token="01"` | `f / 0 / 2` | `0 / D` |
| R5 | value limit `0` | `Ok ("-", "f", "0", "2")` | no parser outcome facts | `f / 0 / 2` | `0 / 0` |

R3 is the first case where two bad optional values compete after all earlier validation passes. Checking flags in supplied order leaves the error code unchanged but changes **both** facts. R4 shows the accepted zero override persists despite a different refusal. R5 is parser success only: the file token `-` stays a literal string, with no read, entry attempt, evaluation or report encoding.

## Negative controls and first witnesses

**INFERENCE / measured in the synthetic model.** Controls are applied one at a time to the scanner, not to repository code. The Rows column counts changed comparisons out of all 14. First witnesses are in fixture order. Several controls preserve the refusal code, so a code-only check would miss them.

| Deliberate change | First witness | Expected → changed | Rows |
|---|---|---|---:|
| Count complete pairs as indices | A0 | `argv_index="8"` → `"4"` | 4 |
| Swallow a following flag as a value | A2 | `A.missing_value`, `flag="--program"`, index 8 → `invoke.bad_input`, `token="-1"`; `--program --bogus` is wrongly collected | 1 |
| Keep the last duplicate value but preserve duplicate refusal | A3 | retained entry `"_x"` → `"z"` | 1 |
| Continue collecting after the first error while preserving it | A0 | value limit `D` → `"0"`; suffix pair at index 9 is wrongly collected | 1 |
| Check optional limits in supplied order | R3 | facts `(--max-source-bytes, -1)` → `(--max-value-bytes, 01)` | 1 |
| Treat zero budget as absent | A0 | budget `"0"` → null | 4 |
| Treat zero input as absent | R2 | input `"0"` → null; bad fuel `-1` → bad input `0` | 4 |
| Treat zero source override as absent | A0 | source limit `"0"` → `D` | 6 |
| Treat zero value override as absent | R5 | value limit `"0"` → `D` | 1 |
| Check missing value before duplicate | A1 | `A.duplicate_flag` → `A.missing_value` with the same flag and index | 1 |

The A1 versus A2 pair changes only the flag at the failure site and separates duplicate from missing value. A3 tests retention without a malformed lookahead. A0 separates first-error selection from stopping collection: a model may keep the same first error while leaking a later limit. These distinctions require the small tails and retained fields, not a native run.

## Commands, evidence, limits

- `PUBLIC-PIN.log` records the exact commit assertion and three byte-for-byte SHA-256 matches. The public clone command was `git clone --filter=blob:none --no-checkout --single-branch https://github.com/Gregory-Cross/LoomLang.git public`. Only selected blobs were read. Git 2.56.1 and GNU `sha256sum` 9.7 were used. No checkout or repository source changes were needed.
- `PREDICTIONS.log` seals `FLAGS.json` by SHA-256 before the checker was written or run. `check_flags.py` derives outcomes from a token walk and independent ASCII patterns; it does not use the expected row to choose a branch. It compares exact kind, cause, ordered string facts (and thus the index when present), all retained fields, the parser tuple and the transcript of collected pairs.
- Replay from this delivery directory with Python 3.12.16: `ulimit -v 1048576`; `awk '/  FLAGS.json$/ {print}' PREDICTIONS.log | sha256sum -c -`; `python3 -I -B check_flags.py > ACTUAL.json`. The checker also enforces an address-space ceiling of 1,073,741,824 bytes itself. It reads only the adjacent synthetic fixture; no program token is used as a path. UTC timestamps and exact invocations are in `RUN.log`. A first run was repeated after making the baseline scanner's lookahead lazy; the result bytes were identical.
- Final run: **14/14** corpus layouts and **14/14** baseline projections, **125** tokens after executable tokens (maximum **12** per row), **62** baseline flag-head inspections and **58** accepted scan pairs. **140** control comparisons over the same 14 rows, **154** serial model scans total in the final run. Bounds were 14 selected rows, 12 post-executable tokens/scan iterations per row, 64 ASCII bytes/token, 32 KiB for the fixture and 1 GiB for address space. No check was capped or missing within the selected scope.
- **NOT RUN:** the actual CLI, source path access, report formatting or output, native compile/run, other input families or external independent review. No acceptance, installation, closure or release claim. The internal cross-check confirmed the source priority and retention reasoning; it is not an independent review of compiler execution.

**PROPOSED.** Keep A0, A3, R3 and R5 as a compact regression group if a parser-only gate is later authorized. Replay all 14 when the goal includes missing-required precedence or each cumulative repair. A separate reviewer should reconstruct all prefixes and facts from the pinned source before comparing bytes, without importing this scanner. No source or contract change is recommended on this bounded result.
