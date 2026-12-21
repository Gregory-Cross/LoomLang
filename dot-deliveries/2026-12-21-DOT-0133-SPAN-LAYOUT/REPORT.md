**Verdict: PASS (bounded author desk agreement only).** The fragment prediction and the independent byte walk/parser agreed on all 125 layouts: 1,875 half-open spans, 125 EOFs and 3,875 coordinate triplets. Both written `7` occurrences kept their own locations in every layout. All five deliberately wrong models were distinguished. The pinned OCaml reader was inspected, not run.

## SOURCE: pinned reader and fixture scope

The four public inputs matched their recorded SHA-256 digests at LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`.

| Source location | Rule used here |
|---|---|
| `compiler/READER.md:7–21`; `compiler/src/reader.ml:136–178` | ASCII word initial/continuation characters, maximal word and digit runs, the four punctuation bytes, and whitespace skipping. `def` is scanned as a word and consumed in the definition position. |
| `compiler/READER.md:23–29`; `compiler/src/reader.mli:1–22` | Half-open spans; original byte offset from zero; line and column from one; ordered definitions/parameters/children; original source and a separate EOF. |
| `compiler/src/reader.ml:109–120,145–167` | One ASCII space or tab advances one byte and one column. CR and LF take one byte each; CRLF takes two bytes as a single break. Each break resets column to one. EOF is the zero-width token after the final skip. |
| `compiler/src/reader.ml:210–243` | Word spans come from tokens; a literal uses its own token span; a bare word is a Reference; a bracketed word is Apply, including zero arguments. Apply spans end after the closing bracket. |
| `compiler/src/reader.ml:245–270` | Empty parameter list is explicit; definition starts at `def` and ends with its body, not at the following definition or EOF. |
| `compiler/READER.md:52–56` | This is the reader boundary. No claim about resolution, admission, arity eligibility, execution or a diagnostic ordering is made. |

**SOURCE / INFERENCE (fixture overlap):** Static inspection of `compiler/fixtures/reader/cases.jsonl` found 93 rows, 89 directly specified as text or hex bytes, and zero byte-identical sources in the 125-layout product. No row was executed. The closest existing rows already cover individual concerns:

| Fixture rows (JSONL line) | Existing coverage in written expectations |
|---|---|
| `whitespace` (2); `spans.empty` (24) | Mixed whitespace alone; EOF after CRLF and tab. |
| `ident.case` (5); `calls.spaced` (10) | ASCII word spellings including underscores/digits; whitespace around a call. |
| `tuple.empty` (6); `tuple.order` (7); `decl.unchecked` (13) | Empty tuple application, nested ordered children, and bracketed and bare words as surface forms. |
| `calls.forward-self` (9); `decl.accounting` (11); `decl.no-terminator` (15) | Multiple ordered definitions, explicit empty parameter lists, and parsing without terminators. |
| `literal.intern` (16) | Repeated literal spelling with an interner-view expectation; not a position-view row. |
| `spans.lf` (18); `spans.crlf` (20); `spans.cr` (22) | Individual newline widths, tab columns, word/expression locations, and EOF. |

The new joint coverage is all combinations of three independent whitespace placements, nested and empty applications, two equal literal spellings at different source locations, and a final definition distinct from EOF.

## INFERENCE: derivations and exact forms

The byte source is `def` + A + `f1[x]=tuple[7,` + B + `tuple[],7]` + C + `def g2[]=_x9[]` + TAB + CRLF. The space in `def g2` is fixed. Layouts use the product order SP, TAB, LF, CR, CRLF with C varying fastest.

1. **Fragment prediction.** Expand the three labelled gaps, sum preceding byte lengths for each fragment boundary, and join the relevant first and last boundaries into a span. For a boundary at byte offset `o`, take the original prefix `source[0:o]`. Let `n` count complete CRLF/LF/CR breaks in that prefix, treating CRLF as one break, and `last` be the exclusive end of the last break (0 if none). The position is `(o, 1+n, 1+o-last)`. No requested endpoint falls between CR and LF. For gap lengths `a,b,c`, first and second `7` start at `15+a` and `25+a+b`, the definitions end at `27+a+b` and `41+a+b+c`, and EOF is byte `44+a+b+c`.
2. **Independent walk.** Reconstruct the sources separately. Scan bytes for maximal tokens and parse the actual token stream to get forms and raw byte ranges. Walk the original bytes while maintaining byte offset, line and column; consume CRLF together and increment the column by one for a tab. Use the resulting coordinates at the observed ranges and at EOF. The walker/parser does not import the fragment builder, uses no labelled-fragment endpoints, and compares all forms, ordered span roles, original byte slices and position triplets to the frozen predictions. It also checks that both literal slices are exactly `7` and disjoint, and that the bytes after the last definition are exactly `09 0d 0a`.
3. **Cross-check.** An independent desk helper derived the full all-space offsets, length/EOF histograms, the five first differences and their detection counts without reading author artifacts or running code. These matched the check. A separate arithmetic anchor check also matched 12 coordinates from the all-space and mixed CRLF/TAB/CR rows. These are author-side checks, not the proposed independent review.

In every row the eight maximal words are `def f1 x tuple tuple def g2 _x9`, with the two `def` spans recorded as extra lexical evidence rather than words stored in the public program record. The other six words are the two definition names, the parameter `x`, and the three application heads. The ordered forms are:

```text
Definition(name=f1, parameters=[x],
           body=Apply(tuple, [Literal("7"), Apply(tuple, []), Literal("7")]))
Definition(name=g2, parameters=[],
           body=Apply(_x9, []))
```

The brackets matter even when there is nothing between them. The separate small desk pair `def f[]=_x9` / `def f[]=_x9[]` yielded Reference / Apply with an empty argument list and body ends at `11/1/12` / `13/1/14`, respectively. Both have empty **parameter** lists independently. The pair is not part of the 125-layout product. The two numerals retain their own positions even if a value model shares their value; no value identity was measured.

### Full anchor: A=SP, B=SP, C=SP

Position notation is `byte/line/column`, with exclusive end. Slices are original bytes. Larger slices that contain B vary across layouts, as intended; it is the two derivations for the *same* layout that must agree on their bytes.

| Record | Slice | Start | End |
|---|---|---|---|
| First definition | `def f1[x]=tuple[7, tuple[],7]` | 0/1/1 | 29/1/30 |
| First lexical keyword | `def` | 0/1/1 | 3/1/4 |
| First name | `f1` | 4/1/5 | 6/1/7 |
| First parameter | `x` | 7/1/8 | 8/1/9 |
| Outer Apply | `tuple[7, tuple[],7]` | 10/1/11 | 29/1/30 |
| Outer head | `tuple` | 10/1/11 | 15/1/16 |
| First Literal | `7` | 16/1/17 | 17/1/18 |
| Inner Apply | `tuple[]` | 19/1/20 | 26/1/27 |
| Inner head | `tuple` | 19/1/20 | 24/1/25 |
| Second Literal | `7` | 27/1/28 | 28/1/29 |
| Final definition | `def g2[]=_x9[]` | 30/1/31 | 44/1/45 |
| Final lexical keyword | `def` | 30/1/31 | 33/1/34 |
| Final name | `g2` | 34/1/35 | 36/1/37 |
| Final Apply | `_x9[]` | 39/1/40 | 44/1/45 |
| Final head | `_x9` | 39/1/40 | 42/1/43 |
| EOF (point) | empty | 47/2/1 | same |

For A=CRLF, B=TAB, C=CR, the `7` starts are `17/2/13` and `28/2/24`, the final definition is `31/3/1–45/3/15`, and EOF is `48/4/1`. The last definition never includes the trailing tab or CRLF. The tab advances a column even at the tail, but the final line break resets the EOF column to one.

### PROPOSED fault models and observed separations

The following are countermodels in the standalone checker, not findings of compiler faults. Earliest means first layout in product order, then first affected original-byte boundary within that row. Both CRLF controls keep the original bytes and change only one coordinate rule.

| Fault model | Earliest layout (A,B,C) | First affected observed boundary | Correct → faulty | Layouts distinguished |
|---|---|---|---|---:|
| Count CRLF as one reported byte | SP,SP,SP | EOF | 47/2/1 → 46/2/1 | 125 |
| Count CRLF as two line breaks | SP,SP,SP | EOF | 47/2/1 → 47/3/1 | 125 |
| Use eight-column tab stops | SP,SP,TAB | Second definition/keyword start | 30/1/31 → 30/1/33 | 61 |
| Use first literal's span for both `7`s | SP,SP,SP | Second literal start | 27/1/28 → 16/1/17 | 125 |
| Extend final definition to EOF | SP,SP,SP | Final definition end | 44/1/45 → 47/2/1 | 125 |

The first non-EOF CRLF difference for both models is SP,SP,CRLF at the second definition and keyword start: `31/2/1` versus `30/2/1` or `31/3/1`. The mandatory tail has a CRLF in every row, but its preceding mandatory tab cannot expose tab stops because its column is reset before EOF. An optional TAB exposes a following endpoint in exactly `125−4³=61` rows. Location sharing is invisible to ordered forms and literal slice strings alone: both still read `7`. Extending the last definition additionally appends the three trailing bytes to just that definition slice.

## Checked counts, bounds and replay

| Item | Executed or inspected result |
|---|---:|
| Product layouts, matching exact ordered forms, slices and positions | 125 / 125 |
| Source bytes total; maximum per layout | 5,950; 50 of 128 |
| Rows with 47 / 48 / 49 / 50 source bytes | 64 / 48 / 12 / 1 |
| Reader spans: 250 definitions, 625 expressions, 750 retained words | 1,625 |
| Supplemental lexical `def` spans; total span records | 250; 1,875 (15 of 64 per row) |
| EOF records; endpoint triplets including EOF | 125; 3,875 |
| EOF lines 2 / 3 / 4 / 5 (all column 1) | 8 / 36 / 54 / 27 |
| Lexemes (excluding EOF): 1,000 words, 250 digits, 1,750 punctuation | 3,000 |
| Ordered distinct literal pair and last-definition/tail split | 125 / 125 |
| Fault-model/layout comparisons; intentionally differing | 625; 561 |
| Small separate shape controls; anchor coordinate checks | 2; 12 |
| Compiled reader or OCaml/native execution; original fixture runs; external review | NOT RUN |

The full stipulated finite product was exhausted; no check was CAPPED. All executable checks were serial, Python 3.12.16 standard library, with a 1 GiB virtual address-space ceiling. [PREDICTIONS.md](PREDICTIONS.md) and the full [POSITIONS.json](POSITIONS.json) were generated and hashed before the byte-walk check; the hashes were verified afterward. [FIXTURES.jsonl](FIXTURES.jsonl) keeps both escaped ASCII and authoritative hexadecimal bytes. [CHECK_RESULTS.json](CHECK_RESULTS.json) has actual checked counts, ties at earliest affected positions, and the reference/apply pair. See [COMMANDS.md](COMMANDS.md) and [logs](logs/) for exact invocations, versions and clocked runs.

**Limit:** Evidence is for ASCII rule transcription on this bounded input family. No repository source was edited or executed; no wider agreement, Unicode, diagnostics, resolution, admission, runtime, installation or owner decision is established. **PROPOSED:** An independent reviewer can rebuild positions from byte prefix lengths and independent line splitting, checking each literal's location and EOF separately. Reviewer independence and availability are unconfirmed, no routing was done, and external review remains NOT RUN.
