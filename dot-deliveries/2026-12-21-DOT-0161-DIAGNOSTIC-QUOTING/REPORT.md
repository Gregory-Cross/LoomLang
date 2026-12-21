# SEALED — diagnostic quoting preserves valid scalars, not malformed byte identity

**INFERENCE (bounded author desk evidence).** All **1,177,977** labelled strings matched an independent byte serializer and strict JSON/scalar check under each of two explicit decoder models. Their treatment of malformed inputs differs on **1,251** labels. A valid literal U+FFFD is copied as UTF-8; malformed input is quoted as the ASCII JSON escape `\ufffd` once per rejected span. Those renderings decode to the same scalar, and different malformed bytes also produce the *same serialized quote*. No native decoder was run or identified. The exact malformed-span partition in the deployed host was **NOT RUN**.

## Source: where the bytes come from and go

**SOURCE.** The four named public files were byte-verified at LoomLang `554bea9417426cbcedfb2d0117e2b274058d5a66`. `compiler/src/run_record.ml:2–28` starts and ends a JSON string with a double quote and dispatches:

| Source lines | Incoming byte or decoder status | Exact action |
|---|---|---|
| `run_record.ml:8–9` | Quote or backslash | Two-byte JSON escape for each |
| `:10–14` | BS, FF, LF, CR, TAB | `\b`, `\f`, `\n`, `\r`, `\t` respectively |
| `:15` | Other byte 00–1F | ASCII `\u` and four lower-case hexadecimal digits |
| `:16` | Remaining byte 20–7F | Byte copied, including `/` and DEL |
| `:17–22` | Other lead; decoder says valid | Copy the original byte slice of the returned decoder length |
| `:17–22` | Other lead; decoder says invalid | Append ASCII `\ufffd`, advance by the returned decoder length |

**SOURCE.** The high-byte path calls `String.get_utf_8_uchar s i`; `Uchar.utf_decode_length` and `Uchar.utf_decode_is_valid` drive the next cursor and branch. The caller does not classify invalid lead/partial sequences or choose how many bytes a failure consumes. One replacement *per failed decoder step* is source-proven; the replacement count and following-byte retention on a given malformed string depend on the host decoder result. This reading does not assign a library version. A valid U+FFFD has decoder-valid bytes EF BF BD and does not take the invalid branch.

**SOURCE.** `run_record.ml:30–35` makes `obj` quote member names and accept pre-rendered values; `strings` quotes each value before passing the pairs to `obj`. `encode` puts `strings result.facts` in `facts` at line 125. `outcome` stores the supplied facts at lines 61–68. Not all object values go through `strings`: line 124 uses supplied graph JSON or null. `compiler/DRIVER.md:23–25,39–45` documents the development record and facts contract. The following covers the named producer paths, not every exception or future source.

| Producer, pinned location | Facts carried to `strings` | What is established |
|---|---|---|
| `compiler/src/driver.ml:15–24,33–47` | First structural argv problem supplies offending `token`/`flag` and `argv_index`; a bad value can carry the raw `token`; missing known flag and invalid limit carry their named facts. | Exact incoming array string is retained where that branch is taken. An array whose first user token is `not-a-flag` leads to that token and index `"0"`; a complete valid flag structure with `--entry 7` gives malformed-entry fact `token="7"`. These are source-reachable under the stated argv premise. Delivery of a particular malformed byte sequence by a native argv boundary is not shown. |
| `driver.ml:51–74,76–84,116–128`; `reader.ml:32–50` | Source `open` or `read` `Sys_error` supplies `operation` and the exception's `system_error` string. | The runtime/I/O operation provides the payload. It is not synthesized from source text and no OS wording is guaranteed. No actual exception was triggered. |
| `reader.ml:83–107,281–288` | `Reader.read_file` also wraps `Sys_error` from its own open/read as `Source_io`. | Separate reader API route, not the driver's `Source.read_bytes` call at `driver.ml:127`. |
| `driver.ml:85–97`; `reader.ml:122–134,162–191,202–204,254–258,276–288` | `Encoding` supplies no text facts; `Character` supplies decimal `code_point`; `Noncanonical_natural` supplies the ASCII digit token; `Syntax` supplies `expected` and a lexical token or `<EOF>`. | Given an ordinary completed read and a valid earlier prefix of stages, `oops` has syntax facts `"def"` and `"oops"`, while standalone `01` can provide noncanonical token `"01"`. The actual malformed source bytes do not become facts through `Encoding`. This is facts-path inspection, not an admission census. |
| `reader.ml:57–64`; `driver.ml:76–84,99–114` | Internal-fault reason from `Printexc.to_string`; memory/stack phase; checker facts via `Checker.describe`. | The checker fact range and exception-printer internals are outside the named sources. |
| `run_record.ml:75–95`; `driver.ml:141–143` | Fixed event names, decimal debit, optional `operation`, opaque bound-unavailable `reason`; value-limit fact `evaluation_status="returned"`. | Source specifies the mapping from supplied outcome evidence, not that any particular bound-unavailable reason is generated. |
| `driver.ml:149–177` | In eligible report-error recovery, `Sys_error` text becomes `tool.report_io` facts with `operation="write"`. | The fallback static `loom-b: report unavailable` diagnostic is not a quoted JSON fact. This is source dataflow only; no report writing, channel recovery or transport was tested. |

**INFERENCE.** The fixtures are direct byte strings for a desk model of `quote`. They cover inputs which no inspected driver producer is shown to furnish. A source route for `system_error` does not prove a concrete message. The reader's handling of malformed source is not a guarantee about arbitrary strings obtained from the host.

## Two conditional decoders and independent observations

**SOURCE (new author evidence).** `check_quoting.py` uses a byte-dispatch implementation with UTF-8 lead/continuation ranges, including E0/ED/F0/F4 boundaries. On failure **one_byte** advances one byte. **maximal_subpart** advances the longest incomplete prefix of a legal scalar, or one byte if no such prefix begins there. Separately, Python's UTF-8 decoder locates errors; an independent handler advances to `error.start + 1` or `error.end`. A sentinel outside the Unicode scalar domain marks inserted replacements on the independent side, so its JSON codec can encode only those segments with the fixed escape and preserve literal U+FFFD. The agreement of these implementations is not evidence that OCaml uses either handler. For valid strings the independent Python serializer chooses ordinary unescaped Unicode.

**SOURCE (new author evidence).** Each quote was decoded as strict UTF-8 and parsed with full consumption as exactly one JSON string. The recovered scalar sequence matched the independent decoder's sequence. Neither model ever emitted a raw CR or LF byte inside the quote. U+0085, U+2028 and U+2029 remain literal valid multibyte data; that is not a promise about visual line display or line-splitting conventions.

| Label family | Labels | Valid | Invalid | Raw policy differences | Scalar policy differences |
|---|---:|---:|---:|---:|---:|
| Every byte string of length 0–2 | 65,793 | 18,433 | 47,360 | 1,216 | 1,216 |
| Every Unicode scalar's UTF-8 spelling | 1,112,064 | 1,112,064 | 0 | 0 | 0 |
| All focused prefix/suffix labels | 120 | 25 | 95 | 35 | 35 |
| **Total** | **1,177,977** | **1,130,522** | **47,455** | **1,251** | **1,251** |

**SOURCE (new author evidence).** There were 2,355,954 byte comparisons and the same number of strict parsing/scalar observations; the policies agree on 1,176,726 labels. There were 62,009 malformed replacements under one-byte advancement and 60,748 under maximal-subpart advancement, counting labels independently. The maximum input was 6 bytes (cap 16), maximum quote 28 bytes (cap 128), no search cap. The iteration retains only bounded traces, counters, per-family digests and first witnesses, not the population. `QUOTING.json` gives the family orders, digest framing, six policy output digests, three input digests and witness bytes. Read-only replay compared the whole packet byte-for-byte; `audit_census.py` derives the family sizes and divergences independently and checks witness observations.

**INFERENCE.** The first short-family divergence is E0 A0. The first focused divergence is the empty extension at seed 0, prefix length 2 (the same bytes). Under one-byte recovery it serializes as `"\ufffd\ufffd"` and under maximal-subpart recovery as `"\ufffd"`: a legal two-byte prefix needs a third byte. With E0 A0 22, both conditional models retain the following quote as data while disagreeing on the replacement count. ED A0 80 does not form even a legal two-byte prefix and both models replace all three bytes. For lengths at most two the only differences are legal length-two prefixes of longer scalars; 960 three-byte and 256 four-byte prefixes explain 1,216. In the focused panel seven legal incomplete prefixes of length at least two survive enumeration and none can be completed by the five suffixes, yielding 35 disagreements.

**INFERENCE.** The present byte format distinguishes literal U+FFFD (`22efbfbd22`) from the replacement escape (`225c756666666422`), but their recovered scalar is identical. The distinct invalid inputs 80 and 81 already collide byte-for-byte under both modeled policies. Conversely, valid JSON can represent the same character with differing bytes, as with solidus `"/"` and `"\/"`. After decoding, the original JSON spelling, and here the origin of a replacement character, are not recoverable from characters alone.

## Altered behaviours

**SOURCE (new author evidence).** Nine isolated changes each ran on a minimal direct string under both policies (18 labels). No production file was edited. Parsed scalar checks alone miss the byte-only differences.

| Changed branch | Witness input hex | Detected class |
|---|---|---|
| Bare physical LF (separator not escaped) | `0a` | Parse / raw separator |
| Leave quote unescaped | `22` | Parse |
| Leave backslash unescaped | `5c` | Parse |
| Uppercase low-control hexadecimal | `0b` | Byte-only |
| Unnecessarily escape solidus | `2f` | Byte-only |
| Escape the LF escape again | `0a` | Semantic, now two ordinary characters |
| Consume following ASCII with malformed span | `c241` | Semantic, the `A` disappears |
| Apply malformed-byte escape to valid literal U+FFFD | `efbfbd` | Byte-only |
| Change only origin tag on literal U+FFFD, retain its bytes | `efbfbd` | Observationally indistinguishable |

**PROPOSED.** Keep byte equality and decoded scalar equality as distinct checks. To distinguish a silent internal origin-tag error, record the decoder outcome and consumed slice rather than relying on JSON output. If exact byte recovery is ever required for non-UTF-8 diagnostic input, specify a separate reversible byte field; the present scalar format does not implement one. No report transport, installed compiler, native host policy or source admission claim is made.
