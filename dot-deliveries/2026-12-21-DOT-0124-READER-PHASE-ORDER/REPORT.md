# 0124 · Reader phase order

**Verdict: PASS for the bounded author model. The native reader was NOT RUN.** All 107 predeclared outcomes matched. The 58 located results passed a separate position computation and a strict UTF-8 cross-check. All 49 over-limit inputs produced a tool fault with no source position. Each of the four deliberately wrong models was distinguished. No mismatch was found within the modeled scope.

Public pin: `928720a550f0a51cc93b88a417163b16562f5a94`. All four permitted blobs matched their listed SHA-256 digests in a separate public no-checkout clone. All 93 fixture descriptors were read as data; none was materialized or executed.

## SOURCE · Which condition wins

The observable order is **full byte limit → whole-input UTF-8 validation → whole-input token validation → parse**. Here “whole-input” means through the original end if that pass succeeds; it stops on its first refusal. A lower byte offset does not outrank an earlier pass.

| Step | Pinned location | Rule and observable result |
|---|---|---|
| Size, not truncation | `reader.ml` 74–81, 284–288; `READER.md` 42–46 | `read_bytes` compares the original `String.length` to the limit; equality passes. A larger input raises `Tool_error (Source_limit …)` with `limit` and `observed_at_least = limit + 1`, not necessarily the true size. There is no source position and no decode, token or parse result. `host_limit` only narrows the exact limit for comparison; the fault records retain the requested natural. |
| Decode before tokenize | `reader.ml` 109–134, 276–279 | `validate_encoding` walks from offset 0, line 1, column 1. A bad sequence is `Refused (at, Encoding)` at its start byte. A complete scalar can pass UTF-8 even when it has no token spelling. `newline` consumes a CRLF pair together. |
| Tokenize before parse | `reader.ml` 136–187, 276–279 | `next_token` skips spaces, tabs and line breaks. It takes the maximal run of word characters after a word start, or the maximal run of digits after a digit start. A multi-digit leading-zero run refuses with its entire token; an unsupported scalar refuses with its code point. `validate_tokens` applies this cursor through EOF before the parser is entered. |
| Parse | `reader.ml` 189–270, 276–279 | `parse` replays tokens from the immutable bytes. A syntax refusal names the expected spelling/class and the actual lookahead, `Token spelling` or `End_of_source`, at its start. Success covers every definition through EOF; a valid prefix does not rescue a malformed tail. |
| Outcome and scope | `reader.mli` 1–2, 18–39, 44–55; `reader.ml` 41–64; `READER.md` 23–44, 52–56 | `Refused` carries a source position; `Tool_error` does not. The file entry loads bytes before calling `read_source` (86–107, 281–282); it was not tested. Source reading is outside execution fuel. Binding, sort and other later checks are outside this reader model. |

The location convention is a zero-based offset in the original bytes and one-based line/column. CR, LF and CRLF each start one next line, but CRLF advances the byte offset by two. TAB adds one column. A complete multibyte scalar adds one column during decode. Successful spans, although not compared by this checker, are half-open. At syntax EOF, the cursor is after all original bytes, including trailing whitespace; `Token "EOF"` would instead denote literal word spelling.

## SOURCE and INFERENCE · What the existing descriptors distinguish

`FIXTURE-CENSUS.json` lists all 93 descriptors by file line and ID, with their declared expectation and input/entry/view shape. The declared outcomes total 27 success, 10 encoding, 19 character, 3 noncanonical natural, 24 syntax, 6 source limit, 1 source I/O and 3 host/internal faults. These are descriptor counts, not observed reader outcomes.

| Existing descriptor lines | Already distinguished by the stated data and pinned order |
|---|---|
| 18–24, 31–36 | The LF/CR/CRLF pairs distinguish same displayed location from different original offsets, including TAB and EOF. The six malformed UTF-8 forms begin at `4/2/2` after space, CRLF and TAB. |
| 37–39 | A later encoding error outranks earlier unsupported ASCII/Unicode scalars (37) or a leading-zero run (39). Line 38 requires two completed scalars to count as two columns across six bytes, then reports malformed input at `6/1/3`. |
| 25–30, 40–51 | Simple source-refusal categories, full-width/astral code points, BOM rejection, unsupported ASCII/Unicode, and the full zero-prefixed digit run stopping before a word. |
| 52–54 | Reversing the lexical fault order reverses the winner (52–53), despite an earlier token the parser would reject. Line 54 has a later unsupported scalar after CRLF; it wins over an earlier invalid declaration name consisting of a lexically admitted digit token. |
| 55–77 | Syntax token spelling versus EOF (57 against 61/64/69/71/73); lookahead after CRLF and TAB (55, 69); EOF after an unclosed application (71, 73); adjacent digits and word (75); correct rejection after complete earlier declarations (77). |
| 78–87, 92–93 | Exact zero/one-byte-over boundaries; size faults preempt encoding (79, 82) and lexical errors (83). Line 82 also distinguishes `limit+1` from the full known length. Deep-chain and explicit file-limit descriptors exist; their declared inputs were not generated. |

The new cube adds a single controlled family across all four separators, all body shapes and all suffixes. In particular, a complete earlier declaration and a later ordinary syntax fault can coexist with a still later encoding fault. There is no direct descriptor of that specific pair in these 93 rows. The new EOF control crosses an unclosed nonempty application with trailing CRLF, rather than attributing EOF to its previous token.

## INFERENCE · Fixed matrix, predicted before checking

There are 48 inputs: `def f[x]=x`, exactly one separator, one second fragment, exactly one ASCII space, then the chosen suffix. The fixture file `SYNTHETIC.json` preserves all complete bytes in hex with the length and SHA-256 of each. `PREDICTIONS.json` seals each result and byte limit separately.

At the exact byte count, the table is the same for each separator. “Body” and “suffix” specify the winning location rather than the first unusual byte.

| Second fragment | Empty | ASCII `@` | Complete `c3 a9` (U+00E9) | Incomplete `c3` |
|---|---|---|---|---|
| `def g[y]=y` | OK, EOF | Character 64, suffix | Character 233, suffix | Encoding, suffix |
| `def g[y]=]` | Syntax at body: expected `expression`, actual `Token "]"` | Character 64, suffix | Character 233, suffix | Encoding, suffix |
| `def g[y]=01` | Noncanonical `01`, body | Noncanonical `01`, body | Noncanonical `01`, body | Encoding, suffix |

For one byte less, all 48 matrix results are `tool.source_limit`: the first disallowed byte count is the exact input length. The reader must not return a result on the truncated prefix, even when clipping would drop the only offending byte or split a valid U+00E9.

### Position arithmetic

Use `byte/line/column`. The first declaration uses 10 ASCII bytes. If the separator uses `s` bytes, the second declaration begins at `10+s`; its nine-byte header places the body at `19+s`. After that body and one space, the suffix begins at `21+s` for `y` or `]` and `22+s` for `01`. Empty suffix places EOF there without consuming a suffix byte.

| Separator | Start of second declaration | Body start | Suffix start after `y` or `]` | Suffix start after `01` |
|---|---|---|---|---|
| LF | 11/2/1 | 20/2/10 | 22/2/12 | 23/2/13 |
| CR | 11/2/1 | 20/2/10 | 22/2/12 | 23/2/13 |
| CRLF | 12/2/1 | 21/2/10 | 23/2/12 | 24/2/13 |
| TAB | 11/1/12 | 20/1/21 | 22/1/23 | 23/1/24 |

The smallest phase separation in the cube is visible by changing only the suffix of `M.lf.syntax.*`: empty exposes `]` at `20/2/10`; `@` exposes a later unsupported scalar at `22/2/12`; `c3` instead exposes a malformed sequence at the same later position. The syntax-plus-malformed input at one byte less fails before either source diagnosis.

### Additional controls

All but X11 use their full original byte count as limit. The ledger carries each complete byte string and the exact actual-token variant.

| ID | Winning observation | Consumed-prefix reason |
|---|---|---|
| X01 | `read.encoding` 2/1/2 | Complete U+00E9 occupies two bytes, one column. Incomplete C3 starts next. |
| X02 | `read.encoding` 9/2/3 | Complete U+1F600 (4), CRLF (2), TAB (1), U+00E9 (2); E2 starts a malformed sequence because the following byte 0x28 is not a continuation. Offset 9 points to E2, not 0x28. |
| X03 / X04 | `read.character` 0/1/1, point 64 / 233 | The first of two valid-but-unsupported scalars swaps when the byte sequences are reversed. |
| X05 | `read.syntax` 10/1/11, expected `def`, actual `Token "tail_3"` | In `def f[]=12tail_3`, the canonical digit token is `12`; the word does not belong to it. |
| X06 | `read.noncanonical_natural` 8/1/9, token `00012` | Only the maximal digit run is in the fact; the later word is excluded. |
| X07 | `read.syntax` 13/2/1, expected `, or ]`, actual `End_of_source` | The previous token `x` starts at 10/1/11 and ends at 11/1/12. CRLF consumes two bytes and moves EOF to the next line. |
| X08 | `read.syntax` 14/3/1, expected `, or ]`, actual `End_of_source` | A genuine additional LF after the CRLF makes two line breaks. The previous token is unchanged. |
| X09 | `read.character` 0/1/1, point 65279 | The BOM decodes as U+FEFF but is not whitespace or syntax, even before a valid declaration. |
| X10 | `read.syntax` 14/2/2, expected `expression or ]`, actual `End_of_source` | Unlike X07, no argument precedes EOF. Space, CRLF and TAB follow the opening bracket. |
| X11 | `tool.source_limit`, `limit=8`, `observed_at_least=9`, no position | The complete source is 12 bytes; the report still records only the first disallowed count, not length 12 or the malformed lead's offset. |

## Author execution · Actual comparison

| Decisions | OK | Encoding | Character | Noncanonical natural | Syntax | Tool limit | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Matrix, exact | 4 | 12 | 16 | 12 | 4 | 0 | 48 |
| Matrix, one byte less | 0 | 0 | 0 | 0 | 0 | 48 | 48 |
| Additional | 0 | 2 | 3 | 1 | 4 | 1 | 11 |
| **Total** | **4** | **14** | **19** | **13** | **8** | **49** | **107** |

The checker independently regenerates the 48 matrix hex strings, checks all 59 SHA-256 bindings and verifies the matrix limit pairings. The reference model uses an incremental byte cursor with an explicit UTF-8 validator. Its separate position oracle instead strictly decodes the original prefix, splits displayed lines on CRLF or individual CR/LF, and counts scalars on the last line. The built-in strict decoder independently checks the full in-limit byte string and its first malformed-sequence start when relevant. Frozen literal or formula-derived positions also constrain which offset the model must report; the prefix oracle alone would not choose a winning token. An author-side desk cross-check separately agreed on the matrix counts, X02's malformed offset and X07's EOF and previous-token positions. This is not the independent review.

| Wrong model | Different / 107 | First discriminator and changed outcome |
|---|---:|---|
| Earliest byte-order source fault | 18 | `M.lf.syntax.at/exact`: wrong syntax at 20/2/10 rather than character 64 at 22/2/12. The original size guard is unchanged. |
| Truncate to limit then proceed | 49 | `M.lf.valid.empty/one_less`: wrong successful EOF at 21/2/11 instead of an unlocated tool limit fault. |
| CRLF is two lines | 16 | `M.crlf.valid.empty/exact`: wrong EOF 23/3/12 instead of 23/2/12. |
| Advance column by encoded byte length | 2 | X01: wrong malformed start 2/1/3 instead of 2/1/2. X02 provides a second discriminator. No matrix case alone can kill this mutant: its complete multibyte and malformed suffixes are mutually exclusive. |

No mutation survived. The 428 mutation comparisons are projections on the same 107 source/limit records, not added decision inputs. The bound was 128 bytes per source and 108 records; all cases were checked, largest input 26 bytes, not CAPPED. The serial address-space ceiling was 1 GiB. Hash seals, tool versions and UTC run times are in the clocked logs; the deterministic rows are in `RESULTS.json`.

## Limitations and next check

- **INFERENCE:** The verdict concerns the named, pinned `read_bytes` control flow and its synthetic diagnostic projection. The model materializes its tiny token lists; the source actually replays scanning. Successful model output covers ordered definition names and EOF, not AST spans, stored natural values or interning. Numerical comparison and normal literal construction assume the exposed natural carrier and supplied store operate normally; neither implementation was imported or run.
- **NOT RUN:** OCaml/native execution, the real reader, `read_file` or I/O, host-fault simulation, generated depth/large-fixture cases, repository suites and any downstream sort, theory or model check. No repository file or fixture was changed. No claim of acceptance, installation, independent review or behavior beyond the sealed scope.
- **PROPOSED:** In a separately authorized reader run, check the syntax-plus-malformed/empty-suffix pair and X07 next to the previous token. Preserve tool faults and source refusals as separate variants in any comparison. If those disagree with this ledger, stop and localize to phase selection, UTF-8 decoding or token/EOF position before drawing wider conclusions.
