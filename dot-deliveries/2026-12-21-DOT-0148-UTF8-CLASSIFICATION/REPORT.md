# 0148 · UTF-8 classification and positions

**Verdict: SEALED author model evidence.** Two independently implemented Python models agree on all **270,858** labelled sources (maximum 17 bytes), with **zero** classification, position, tokenization or modeled projection differences. Both agree with all **60** predetermined fixture observations. The selected controls detect **10 of 10** model changes. This is not a run or verification of the native decoder, reader, compiler or driver, and does not close a Loom issue.

## SOURCE · what the pinned code establishes

- **Entry and ordering.** The reader's file path reads binary bytes with a size check; the in-memory path checks the same limit. They then decode the entire source, scan tokens to EOF, and only then parse. The tokenizer is replayed on the immutable source during parsing. See compiler/src/reader.ml:80–107, 183–187, 194–205, 276–288; compiler/src/reader.mli:48–55. compiler/READER.md:7–18, 23–40 describes the grammar, position convention and pass order; the referenced documents were not followed.
- **Validation.** At origin 0/1/1 (original byte offset, line, column), ASCII advances by one byte/column except line breaks; CRLF advances two bytes but one line, and lone CR or LF one byte and one line. Tabs count one column. On a non-ASCII byte it calls String.get_utf_8_uchar at the current source offset. An invalid result raises Encoding at **that position**. On a valid scalar it advances the decoder's byte width and exactly one column. See compiler/src/reader.ml:109–134. This code owns the cursor and stop; it does not implement the decoder's lead/continuation ranges.
- **Tokenization.** The only skipped whitespace is space, tab, CR, LF and CRLF. Word starts are ASCII letters/underscore, maximal words can include ASCII digits, and maximal standalone digit runs are separate. A leading-zero run longer than one byte produces Noncanonical_natural with the entire token. The four punctuation tokens are [, ], comma and equals. The fallback asks the decoder for the scalar at the next token's start and emits Character with its numerical value, including U+FEFF. The decode prepass guarantees a valid scalar at this point under the stated decoder premise. See compiler/src/reader.ml:140–187 and compiler/READER.md:9, 33–40.
- **Projection.** Reader Refused contains the full position and cause; error_code maps Encoding, Character, Noncanonical_natural and Syntax to their four distinct read.* names (compiler/src/reader.mli:24–42; compiler/src/reader.ml:41–50). The driver loads original binary bytes, records the input byte count when loading reaches EOF, hashes those bytes, and sends them to Reader.read_bytes before checker or evaluation entry (compiler/src/driver.ml:51–74, 116–138). Its reader_error emits a Refused outcome with the offset only, no line/column. Encoding has no facts, Character has code_point as decimal text, Noncanonical_natural has token, and Syntax has expected and actual (EOF rendered as <EOF>) (compiler/src/driver.ml:85–97). These are semantic fields offered to its encoder, not an executed assertion about the exact serialized wire report.

**INFERENCE · delegated premise.** The assumed decoder accepts exactly well-formed UTF-8 for Unicode scalar values, including noncharacters and U+FEFF, does not silently strip BOM or substitute replacement characters on malformed input, reports valid width on a scalar, and signals invalid at the queried start of a malformed sequence. The first invalid start is the smallest cursor offset left after consuming valid scalars. The pinned code establishes its response to that decoder contract, not how any particular OCaml runtime implements the delegate. For example, in E0 20 the second byte violates the permitted range, but the caller's refusal points at E0, not at the space. E0 A0 at EOF points at E0, not at EOF.

## INFERENCE · finite experiment and result

The carrier is original byte strings, not a Loom sort or a claim about admission. The strict model uses CPython's strict UTF-8 decoder and error start, re-encodes decoded prefixes for byte offsets, folds CR and CRLF for line/column, and uses independent regexes for character and token spans. The range model scans original octets with explicit lead/second-byte constraints, reconstructs the scalar using integer shifts and masks, updates a byte cursor, and implements the character and token rules with integer predicates. Each path constructs its own refusal and projection. They share only the synthetic input stream, comparison/output representation and claimed source contract, not a decoding or position helper. A separate desk derivation checked the family sizes, shape counts, first witnesses and expected boundary outcomes.

Loop order, prefixes, byte alphabet, duplicate scalar labels, first witnesses and each family SHA-256 of canonical result rows are in UTF8.json. No source-cap or parser precedence was modeled: all sources are below the documented default source limit, and parsing is outside the result. “Allowed” below means **no forbidden scalar**, not syntactic success. Each number in the table counts both prefixes.

| Family | Labels | read.encoding | First forbidden scalar | Character-allowed | Noncanonical subset of allowed |
|---|---:|---:|---:|---:|---:|
| Every one-byte body | 512 | 256 | 114 | 142 | 0 |
| Every ordered two-byte body | 131,072 | 94,464 | 26,526 | 10,082 | 20 |
| Length-three alphabet product | 8,192 | 7,994 | 196 | 2 | 0 |
| Length-four alphabet product | 131,072 | 129,614 | 1,456 | 2 | 0 |
| Four individually encoded scalars | 8 | 0 | 8 | 0 | 0 |
| Explicit BOM | 2 | 0 | 2 | 0 | 0 |
| **Total** | **270,858** | **232,328** | **28,302** | **10,228** | **20** |

This leaves **10,208** tokenization-allowed rows, with syntax unevaluated. Each of 135,429 prefix pairs agreed with the predicted coordinate transformation. Four scalar controls duplicate product bodies but not labels; BOM is not in the product. The pre-run counts and fixture expectations were fixed and hashed before the check (PREDICTIONS.md, SYNTHETIC_FIXTURES.json, PREREGISTRATION.log). No disagreement or cap was reached. A disagreement would have retained the least witness by (source length, original bytes, label) within the tested domain.

### Boundary witnesses

Positions below are **byte offset / line / column**; the driver projects only the first coordinate.

| Body hex | Empty prefix | Prefix with CRLF and tab | Finding |
|---|---|---|---|
| 80 | 0/1/1 | 13/2/2 | Encoding: lone continuation |
| 00 80 | 1/1/2 | 14/2/3 | Encoding outranks earlier valid-but-forbidden NUL |
| E0 A0 80 FF | 3/1/2 | 16/2/3 | Encoding outranks earlier valid U+0800; earlier scalar counts one column |
| E0 20 or E0 A0 | 0/1/1 | 13/2/2 | Bad continuation / truncation: start, not second byte or EOF |
| 0A 80 or 0D 80 | 1/2/1 | 14/3/1 | Lone LF or CR moves to the next line |
| 0D 0A | end 2/2/1 | end 15/3/1 | CRLF one displayed break; character and token checks both allow |
| 09 80 | 1/1/2 | 14/2/3 | Tab advances one column, not to a tab stop |
| C0 80; E0 9F BF; F0 8F BF BF | 0/1/1 | 13/2/2 | Overlong in two, three and four bytes |
| E0 A0 80 | 0/1/1 | 13/2/2 | Character, code_point 2048 (U+0800) |
| ED 9F BF / ED A0 80 / ED BF BF | 0/1/1 | 13/2/2 | Character 55295 / Encoding at first surrogate / Encoding at last surrogate |
| F0 90 80 80 | 0/1/1 | 13/2/2 | Character, code_point 65536 (U+10000) |
| EF BF BF / F4 8F BF BF / F4 90 80 80 | 0/1/1 | 13/2/2 | Character 65535 / Character 1114111 / Encoding beyond U+10FFFF |
| EF BB BF | 0/1/1 | 13/2/2 | Character, code_point 65279 (BOM); not whitespace in either position |
| 30 30 | 0/1/1 | 13/2/2 | Character allowed; separate token refusal with token 00 |

EE 80 80 (U+E000, the first scalar after the surrogate interval) is allowed by the strict byte rules and would reach character refusal. This specific row is **NOT RUN** because EE is outside the requested product and it is not one of the explicit controls. The supplied domain is exhaustive only for lengths one and two, and for the specified products and additional labels thereafter.

### Distinguishing changes

These were changes to test models only. Each listed label was checked with both prefixes, using an exact expected mutant result.

| Changed rule | Body hex | Observed separating effect |
|---|---|---|
| Accept surrogate range | ED A0 80 | Encoding becomes unsupported scalar 55296 |
| Accept overlong forms | C0 80 | Encoding becomes unsupported scalar 0 |
| Drop F4 upper bound | F4 90 80 80 | Encoding becomes unsupported scalar 1114112 |
| Use bad continuation byte | E0 20 | Offset 0 becomes 1 without prefix; 13 becomes 14 with prefix |
| Count bytes as columns | E0 A0 80 FF | Columns 2/3 become 4/5; byte offsets unchanged |
| Lex before completing decode | 00 80 | Encoding at the continuation becomes Character at NUL |
| Treat BOM as whitespace | EF BB BF | Character becomes allowed at both stages |
| Project Character as Encoding | E0 A0 80 | Same internal Character result projects read.encoding without code_point |
| Count CRLF as two breaks | FF | Prefixed line 2 becomes 3; unprefixed control unchanged |
| Count tab as eight columns | 09 80 | Columns 2/3 become 9/17 |

Nineteen of 20 trials differ; the unchanged CRLF unprefixed trial contains no CRLF and was predicted to agree. Models, mutation labels and target expectations can be audited without any repository code execution.

## SOURCE · fixture descriptor coverage, not runs

The pinned compiler/fixtures/reader/cases.jsonl has **93** descriptors and lists **10** read.encoding, **19** read.character, **3** read.noncanonical_natural and **24** read.syntax expectations. Rows 19–24 cover LF/CRLF/CR offsets/spans, 25 baseline malformed first byte, 27 an initial BOM, 31–36 selected overlong/surrogate/above-max/truncation/continuation/malformed-tail shapes, 37–39 decode-before-character, scalar column, and decode-before-zero, and 40–44 valid non-ASCII/other forbidden scalars. Rows 51–54 cover token/character and token/syntax order examples. Inert inspection found no occurrence of the four explicit scalar boundary byte sequences in descriptor payloads and only the existing initial BOM occurrence. The described entries were not executed; no referenced file or capture was opened.

## PROPOSED · separate confirmation

If runtime confirmation is later in scope, use an independently owned native reader check on a small paired set that observes the reader's full position **and** the driver's narrower offset/fact projection. Prioritize E0 20, E0 A0 80 FF and both BOM placements. The independent reviewer can regenerate the family counts and selected edge positions directly from the public pin without using CHECK.py. No reviewer was contacted, no owner adoption or installation is implied, and native decoder/reader/driver and compiler paths remain **NOT RUN**.
