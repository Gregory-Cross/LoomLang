# Reachability and survivors

**INFERENCE.** The historic arm is 38 public B6 inputs plus a G39 paper copy and two observers; absent values on admission failures are not reconstructed old bytes. B16 is admission-only and has no analogous projection arm. This table uses the frozen 0190 model, not actual B6/E3 image coverage.

| Synthetic change | Demand | First new changed evidence in frozen order | Where to inspect expected output |
|---|---|---|---|
| F03 UTF-16 code-unit order instead of UTF-8, choices object | D02 | `P13` (proposed offer) | `BASELINE.jsonl` P13 / ordinary; wire-model |
| F08 Normalize allowed strings to NFC | D04 | `P04` (proposed offer) | `BASELINE.jsonl` P04 / ordinary; wire-model |
| F09 Omit quote/backslash escaping | D04 | `M05` (artificial-only) | `BASELINE.jsonl` M05 / ordinary; wire-model |
| F10 Print the value through a 32-bit width | D05 | `H01` (proposed offer) | `BASELINE.jsonl` H01 / ordinary; wire-model, public-core-or-entry |
| F11 Print the value through a 64-bit width | D05 | `H02` (proposed offer) | `BASELINE.jsonl` H02 / ordinary; wire-model, public-core-or-entry |
| F15 Give a seeded zero its pool label | D06 | `P02` (proposed offer) | `BASELINE.jsonl` P02 / ordinary; wire-model |
| F16 Drop conditional canonical-zero declaration | D06 | `P02` (proposed offer) | `BASELINE.jsonl` P02 / ordinary; wire-model |
| F17 Use pool-name case for built-in empty tuple | D06 | `H03` (proposed offer) | `BASELINE.jsonl` H03 / ordinary; wire-model |
| F18 Formed counter starts at zero | D07 | `P12` (proposed offer) | `BASELINE.jsonl` P12 / ordinary; wire-model |
| F19 Cache hit takes a new formed name | D07 | `P11` (proposed offer) | `BASELINE.jsonl` P11 / ordinary; wire-model |
| F20 Drop interned flag on hit | D07 | `H03` (proposed offer) | `BASELINE.jsonl` H03 / ordinary; wire-model |
| F21 Publish would-be value before Commit | D07 | `P07` (proposed offer) | `BASELINE.jsonl` P07 / ordinary; wire-model |
| F24 Reverse written tuple positions | D09 | `P01` (proposed offer) | `BASELINE.jsonl` P01 / ordinary; wire-model, public-core-or-entry |
| F25 Collapse repeated compound references to labels | D09 | `H04` (proposed offer) | `BASELINE.jsonl` H04 / ordinary; wire-model, public-core-or-entry |
| F29 Conflate case alternatives with case zero | D10 | `P01` (proposed offer) | `BASELINE.jsonl` P01 / ordinary; wire-model, public-core-or-entry |
| F30 Drop the choice extra on duplicate/redeclared declaration | D10 | `E08` (proposed offer) | `BASELINE.jsonl` E08 / ordinary; wire-model, public-core-or-entry |
| F31 Deduplicate private projection accesses by value identity | D11 | `H04` (proposed offer) | `BASELINE.jsonl` H04 / ordinary; wire-model |
| F33 Deduplicate ordered unmatched arguments | D12 | `P06` (proposed offer) | `BASELINE.jsonl` P06 / ordinary; wire-model, public-core-or-entry |
| F34 Private argument path index is zero-based | D12 | `P06` (proposed offer) | `BASELINE.jsonl` P06 / ordinary; wire-model |
| F35 Publish artificial held name | D12 | `P06` (proposed offer) | `BASELINE.jsonl` P06 / ordinary; wire-model, public-core-or-entry |
| F36 Omit failed definition identity | D12 | `P06` (proposed offer) | `BASELINE.jsonl` P06 / ordinary; wire-model, public-core-or-entry |
| F38 Replace scheduled physical cause | D13 | `P07` (proposed offer) | `BASELINE.jsonl` P07 / ordinary; wire-model, public-core-or-entry |
| F45 Report held reservation as spent in fallback sample | D15 | `P07` (proposed offer) | `BASELINE.jsonl` P07 / linked-exact; wire-model, public-core-or-entry |
| F48 Omit scheduled target from echoed context | D16 | `P07` (proposed offer) | `BASELINE.jsonl` P07 / ordinary; wire-model |
| F51 Omit only a3b meaning manifest | D16 | `P09` (proposed offer) | `BASELINE.jsonl` P09 / ordinary; wire-model |
| F55 Pre-entry report contains a fake sample | D17 | `E06` (proposed offer) | `BASELINE.jsonl` E06 / ordinary; wire-model, public-core-or-entry |
| F57 Discard prior paid Commit from a commit-stop terminal | D18 | `P08` (proposed offer) | `BASELINE.jsonl` P08 / ordinary; wire-model |
| F58 Hold-stop lacks exactly one release | D18 | `P07` (proposed offer) | `BASELINE.jsonl` P07 / ordinary; wire-model |
| F59 Invent quote on before-quote stop | D18 | `P09` (proposed offer) | `BASELINE.jsonl` P09 / ordinary; wire-model |
| F60 Report reversed pair ordering at stop | D18 | `P07` (proposed offer) | `BASELINE.jsonl` P07 / ordinary; wire-model |
| F61 Close subjects from outside in | D19 | `P09` (proposed offer) | `BASELINE.jsonl` P09 / ordinary; wire-model |
| F62 Post an analysis cut after a paid unmatched failure | D19 | `P06` (proposed offer) | `BASELINE.jsonl` P06 / ordinary; wire-model |
| F64 Flush exact bytes before render-complete (timing-only control) | D20 | `E06` (chronology-only) | `BASELINE.jsonl` E06 / ordinary; artificial-order |
| F65 Fake clean completion after a full-byte send failure | D20 | `M04` (artificial-only) | `BASELINE.jsonl` M04 / ordinary; exit-or-stderr |
| F68 Resend projection after delivery failure | D21 | `M01` (artificial-only) | `BASELINE.jsonl` M01 / ordinary; wire-model |
| F69 Append stderr diagnostic to stdout | D21 | `M01` (artificial-only) | `BASELINE.jsonl` M01 / ordinary; wire-model, exit-or-stderr |
| F70 Replace original storage/delivery failure status with internal status | D21 | `M01` (artificial-only) | `BASELINE.jsonl` M01 / ordinary; exit-or-stderr |
| F71 Formed high ordinal narrowed to machine width | D07 | not reached | Do not count as a detected obligation. |

**PROPOSED · What to run first.** 1. H04/H05: full content vs shared or conflated choice references; H04 also exposes private read dedup with unchanged content. 2. P06: repeated ordered failure arguments, one-based paths and a wide decimal natural in one start. 3. P07/P08: one boundary change distinguishes release from committed sample; compare actual output status separately. 4. P09: two live subjects are necessary for the inside-out reversal fault. 5. E03/E06/E07 and H01/H02: exact admission lines and separate decimal widths. P04/P13 address Unicode spelling and order, not an asserted implementation maximum.

**INFERENCE · Surviving under complete received-byte comparison.** F64 only changes artificial transport chronology; equal final bytes and status do not identify chronology. A minimum positive control needs one record with one obtained value and separately tagged prepare/send boundaries on the real producer, paired with the same record cut before normal delivery. The complete healthy scalar is given by H01's projection; a physical receive prefix has no exact length without selecting a fixed cut. M01 and M04 illustrate short-prefix and full-byte incomplete outcomes but are not external witnesses. E3 55, 128; PROGRAM-INPUT.md 212–222.

**UNSURE · Unreached control.** F71 needs a reached formed ordinal at least 2^64 in the assumed width comparison. No delivered start reaches that bound and no host counter representation was authorized; exact source-dependent bound/diagnostic needs an independently specified installation. For the hypothetical printer-only stimulus the differing decimal spelling is 18446744073709551616 versus 0 in the formed identifier, not a claim that any E3 offer can produce it. E3 59; PROGRAM-INPUT.md 84.

**INFERENCE · Ranking limit.** Among candidate offers that changed received evidence, report the smallest in document bytes (ties by ID, ordinary first). Only where none changes received evidence show an artificial-only or chronology-only witness; these are not reproduced by a legal offer alone. No claim of global minimum. Where full qualified E3 bytes require missing REF passages, replay bytes in the baseline are declared model outputs.
