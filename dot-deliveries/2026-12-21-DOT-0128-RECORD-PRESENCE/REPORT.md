# DOT-0128: development-record presence

**PARTIAL: eight out of eight complete synthetic UTF-8 record predictions matched the separate Python field model, byte-for-byte and as typed JSON.** All six one-field changes were rejected at the changed field. Six fuel-stop predictions fix the result of `Meter.stop_code` as an explicit synthetic input because the allowed sources do not supply its literal results. The native formatter, real stop codes, and concrete Loom programs for the synthetic rows were not exercised. This is author evidence about the encoded object, not a release or runtime conformance result.

## SOURCE: pinned boundary and driver trace

Only five named public files were used, at LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`. All five raw-byte SHA-256 checks passed before technical review. Locations below refer to that pin. `DRIVER.md` calls this a **proposed development format** (§“Development record,” lines 23–43); the test does not promote it to adopted semantics or validate the provisional prices. For Loom vocabulary, the only represented value here is the natural carrier element 2 of the natural sort; the report is a development encoding, not an additional Loom sort or theory. No Loom execution model was run.

| Boundary | SOURCE at the named pin |
| --- | --- |
| Create an outcome | `run_record.ml:38–39,61–74`: `nowhere` has all three parts absent; `outcome` takes status and code, defaults to `nowhere`, no invoice, no value and empty facts. Status names and exit numbers are separate mappings. |
| Parse/invoke before evaluation | `driver.ml:26–47,116–122`: retain well-formed input, budget and named argument and valid limit overrides before returning the missing-flag refusal. On that branch no source is read and no meter is installed. Subsequent reader/checker errors also return outcomes before metered execution (`driver.ml:85–108,127–137`), but are not the selected refusal. The source length is recorded at EOF before hashing on the admitted route (`driver.ml:59–67,120–122`). |
| Admit, meter and mark entry | `driver.ml:129–139`: after successful checking, save the admitted entry index, create and install a meter and call the evaluator with `mark_entry_attempt`. `run_record.ml:54–59` initially has no meter and `entry_attempted=false`; the callback sets it true. `eval.mli:20–26` specifies the callback after input interning and before the Entry invoice. Thus “has meter” and “started” are not synonyms. |
| Project the stopped event | On an evaluator `Error stop`, the driver calls `stopped` (`driver.ml:138–139`). `run_record.ml:75–95` supplies a definition index, optional path/offset, facts, optional invoice, `Out_of_fuel`, and a code by delegating to `Meter.stop_code stop.cause`. The record retains no returned value. A successful evaluation is a different branch; “wrong-kind” in these fixtures names the **unpaid meter event**, not a claim that ordinary wrong-kind evaluation is always a stop (`DRIVER.md:3,41`). |
| Project a return | `driver.ml:140–143` calls `Graph.render` and supplies its JSON text as `outcome ... Returned "value.returned"` if render succeeds. The graph's single natural node follows `run_record.ml:136–147,159–174,182–184`. The fixture takes the successful return branch, not the distinct value-limit outcome. |
| Encode and select the exit | `driver.ml:149–158` takes the outcome from `invoke` or a tool-fault outcome, encodes it, retains the status of the encoded outcome (or recovers with a report-fault outcome), then selects `exit_code status`. `run_record.ml:70–74,97–125` binds the status strings and exit mapping; there is no exit member in the encoded object. The test ends at that object. The exit column below checks the mapping, not an observed OS status. |

**First missing premise.** `run_record.ml:95` gives the delegation; `meter.mli:30` gives its type; `DRIVER.md:41` requires the exact meter code but does not give its spellings. Two different literal strings for the same cause both satisfy the available interface and change the bytes at `code` while leaving every other field fixed. The fixture substitutes `fixture.stop.insufficient` or `fixture.stop.bound_unavailable` as the return of this delegated call. No actual code spelling or native byte result is inferred from those six rows. The selected refusal and return code spellings **are** directly stated by `driver.ml:37,142`.

## INFERENCE: fixed premises and eight predictions

**Frozen input.** `fixtures.json` specifies every fixed input. The six stopped forms and the return use an assumed completed source of 23 bytes, selected entry `demo` with admitted definition index 0, input `2`, work budget 12, effective source/value limits 64 and 128, and entry attempted. The status-independent identities are three different placeholders: 64 copies of `1` for the contract identity, `2` for the build identity and `3` for the completed source identity. They are not measured digests of a manifest, build or program. No manifest or unlisted dependency was accessed.

The earlier accounting is 12 budget, 9 used and 3 remaining. The synthetic stop's embedded accounting agrees with the meter stored on the context. `encode` actually uses `Meter.accounting` on the context meter, not the stop's embedded accounting (`run_record.ml:102–106`; `meter.mli:14–30`). A fixed failed operation debit of 0 makes the stopped action preserve this account. The synthetic invoice has distinct amounts `A=1, R=2, T=3, W=4, total=10`; its components sum to the total and the total exceeds remaining. This is a formatter input, **not** a published or inferred multiply tariff. `meter.mli:10` makes the invoice a private record on the OCaml side; the synthetic model represents its field values without asserting it constructed an OCaml invoice.

The three stop-location shapes use definition 0, with `(None,None)`, `(Some [],Some 0)` and `(Some [0;1],Some 17)` for path and offset. `eval.mli:2–6` gives the types; `DRIVER.md:37` identifies the empty path as a body root. These are direct location inputs to a source-level projection model. They are **not** six source invocations, and the given interfaces do not show that any chosen location/account/cause combination is realized. The driver's Error branch can format the stop it is given; `meter.mli:32–36` says the current B quote rows have known exact invoices, so the presence of a bound-unavailable stop variant does not show that these unavailable rows can arise from an installed quote. No concrete program stands behind R0 or the synthetic accounting. By contrast, P0 selects a concrete parse branch using the illustrative argument vector below; it was traced, not invoked.

```text
loom-b --entry demo --input 2 --fuel 12 --max-source-bytes 64 --max-value-bytes 128
```

There is no `--program` flag. Thus P0 retains the valid optional and required values supplied, but has no admitted index and no complete source. Its `execution` is the distinct no-meter case `{"started":false,"budget":"12","used":"0","remaining":"12"}`. The no-budget variant is not among the eight. The after-entry cases all have `{"started":true,"budget":"12","used":"9","remaining":"3"}`.

For I/U rows, facts always start with `"event":"wrong-kind","failed_operation_debit":"0","operation":"mul"`. U adds a reason; I omits the **member** `reason` (not a null reason). P0 has `{"flag":"--program"}`; R0 has `{}`. Every record includes the keys `at`, `invoice` and `value`.

| ID | Status / code | `at`: definition, path, offset (JSON notation) | Invoice | Value | Additional fact | Exit (separate) | Bytes |
| --- | --- | --- | --- | --- | --- | --- | ---: | ---: |
| I0 | out_of_fuel / fixture.stop.insufficient | `"0", null, null` | I | null | none | 2 | 967 |
| I1 | out_of_fuel / fixture.stop.insufficient | `"0", [], "0"` | I | null | none | 2 | 964 |
| I2 | out_of_fuel / fixture.stop.insufficient | `"0", ["0","1"], "17"` | I | null | none | 2 | 972 |
| U0 | out_of_fuel / fixture.stop.bound_unavailable | `"0", null, null` | null | null | reason | 2 | 961 |
| U1 | out_of_fuel / fixture.stop.bound_unavailable | `"0", [], "0"` | null | null | reason | 2 | 958 |
| U2 | out_of_fuel / fixture.stop.bound_unavailable | `"0", ["0","1"], "17"` | null | null | reason | 2 | 966 |
| P0 | refused / invoke.arguments.missing_flag | `null, null, null` | null | null | flag (only fact) | 3 | 818 |
| R0 | returned / value.returned | `null, null, null` | null | V | no facts | 0 | 905 |

I is `{"A":"1","R":"2","T":"3","W":"4","total":"10"}`. V is the object `{"root":"0","nodes":[{"id":"0","kind":"natural","decimal":"2"}]}`, not a JSON string containing an object. The unselected tool-error mapping is 4 (`run_record.ml:70`).

## SOURCE and INFERENCE: field, type and byte justification

| Fields | Source and resulting choice |
| --- | --- |
| `schema`, `profile`, `meter` | Fixed quoted strings in `run_record.ml:108–110`. |
| `status`, `code` | Both quoted in `run_record.ml:108–109`; status names are given at lines 71–73. Exact P0/R0 strings and the modeled delegation result for I/U are accounted for above. |
| `contract_manifest_sha256`, `build_snapshot_sha256`, `source_sha256`, `source_bytes` | First two quoted unconditionally; source identity optional; source byte count negative sentinel becomes null, otherwise decimal string (`run_record.ml:33–35,48–57,111–114`). Positive `"23"` and the completed-source identity apply only after the assumed source read. |
| `entry.name`, `entry.definition_index`, `input`, `limits` | Entry index and input use their optional renderer (`run_record.ml:115–116`), name is quoted if supplied, and both limits are quoted strings (line 119). The admitted definition index becomes `"0"` only for I/U/R; P0's entry name and decimal input survive argument refusal (`driver.ml:26–37,134`). |
| `checking`, `reporting` | `reading`, `resolving` and `checking` are each the string `"unmetered"`, as is `reporting` (`run_record.ml:117–118`). These are labels, not evidence that P0 reached those phases. |
| `execution` | `started` alone is rendered by unquoted `string_of_bool`; budget, used and remaining use decimal strings when present. No meter means string zero and remaining copies optional parsed budget (`run_record.ml:102–106,120–121`). |
| `at` | Site definition is wrapped as present on a stop; path/offset retain their options (`run_record.ml:75–78`). `optional` writes JSON null for absence; indices and offsets use `integer`; a present path is a JSON array of those quoted integers, even when empty (`run_record.ml:33–35,101,122–123`). P0/R0 use `nowhere` and emit an object with three null members. |
| `invoice` | `Insufficient` supplies the invoice; `Bound_unavailable` does not (`run_record.ml:90–93`). The order/spelling and decimal strings are `A`←`a`, `R`←`r`, `T`←`t`, `W`←`w`, `total`←`total` (`meter.mli:10`; `run_record.ml:35,98–100,124`). Unknown means the value of the member is null; it neither disappears nor becomes a zero bill. |
| `value` | `outcome` has no value by default; the encoder inserts the supplied text as already-rendered JSON, or null (`run_record.ml:63–68,124`). In R0 the single value's root and ID are `"0"` and the natural decimal is `"2"` (`run_record.ml:146–147,165–174`). |
| `facts` | Always an object of string values, `run_record.ml:32,125`. For stops: primitive mapping includes `Mul → "mul"`, wrong-kind sets event and adds operation, debit uses `Natural.to_decimal`, unavailable appends reason (`run_record.ml:79–95`). P0's flag is explicit in `driver.ml:37`; R0 gets empty facts by default. |

The decoded unavailable reason is the characters `limit "mul"` followed by a literal backslash, LF, and U+00E9 (`é`). The object contains this exact ASCII/UTF-8 sequence:

```json
"reason":"limit \"mul\"\\\né"
```

The string token's bytes, including its outer quotes, are `22 6c 69 6d 69 74 20 5c 22 6d 75 6c 5c 22 5c 5c 5c 6e c3 a9 22`. `run_record.ml:2–28` emits `5c 22` for each embedded quote, `5c 5c` for a backslash, `5c 6e` for LF and copies valid UTF-8. No literal LF appears inside the string and `é` is not serialized as a Unicode escape. Invalid UTF-8 *in an OCaml input string* is not tested; the malformed UTF-8 decoder control is about a different boundary.

`run_record.ml:30–35,97–125` gives the compact implementation order, including every nested object. The wrong-kind fact sequence is event, failed_operation_debit, operation, then reason only when unavailable (`run_record.ml:88–95`). `DRIVER.md:25–39` calls for compact UTF-8, the prescribed envelope order and the stated field shape. The source pins the implementation order for these byte tests; a generic JSON consumer does not distinguish object-member reordering, and the allowed documents do not independently specify every cause-specific order. The separate I1 reordering control preserves decoded fields but changes the bytes; this does not claim a reordered record obeys the driver format.

## Actual checks and smallest discriminator

The eight `predictions/*.json` are literal hand predictions frozen before checker authoring or execution; each starts at the opening brace and ends at the closing brace. `prediction-freeze.log` records their pre-check SHA-256 values and sizes. `check.py` constructs fields from `fixtures.json` without reading a prediction, uses standard-library compact serialization and then compares against the separately loaded hand bytes. An independent strict decoder rejects duplicate keys at any object level and decodes UTF-8 strictly; the structural comparison is exact on types, so a Boolean or decimal string does not compare equal to a number. It does not use raw equality as a shortcut for the mutation controls. `constructed/*.json` are the materialized model bytes, not formatter output. Both files for any row can be compared without running author code.

| Check | Observed |
| --- | --- |
| Byte comparison, decoded comparison, distinct exit mapping | **8/8 each**. The read-only replay also matched all materialized model objects. |
| Single-field semantic mutations | **6/6 rejected**: I0 null→array, I1 array→null, I1 quoted offset zero→number, U2 null→invented invoice, U1 mul→add and I2 true→number one. Each rejection names its target member in `check.log`. |
| Malformed decoder controls | **4/4 rejected**: duplicate nested event, NaN, raw LF in a string, invalid UTF-8. |
| Order-only control | **1/1**: decoded-equal and byte-different. |
| Bound | Largest checked base object 972 bytes; 8192 bytes per object (including attempted controls), 1 GiB process address-space ceiling, serial checks, no cap reached. |

**Smallest separating record:** hold the I1 record fixed and change only `at.expr_path` from `[]` to `null`, leaving its zero offset alone. No other field, balance or exit changes; a tolerant decoder that collapses unknown path and root path would let this one member past. The typed comparator rejected it. Holding U2 fixed and supplying I2's bill is another one-member discriminator: unchanged status/operation/debit cannot justify an invoice for an unavailable quote.

**NOT RUN:** the linked/native formatter and evaluator; actual `Meter.stop_code` results; checked concrete exercise of the six combinations; actual generated identity values; unselected statuses, causes and carrier values; publication/transport and executable exit observations. No changes to Loom compiler code, existing fixtures or configuration. The two author paths share the five pinned source readings and fixed premises, so they can agree on a mistaken reading. No independent review has been claimed.

**PROPOSED:** If the exact deployed stop-code literals are needed, bind an approved public code mapping or the implementation as an explicit input and rerun only the two cause alternatives with literal codes. Keep at least one null/empty path control with all other fields fixed, and keep the decoded check distinct from the byte-order check.

Exact commands and limits are in `COMMANDS.md`; actual timed records are in `source-check.log`, `prediction-freeze.log`, `check.log` and `replay.log`. Only the latter two logs are test execution.
