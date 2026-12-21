# Predictions frozen before the byte-walk check

**SOURCE:** The pinned reader uses original bytes, half-open spans, a two-byte/one-line CRLF, and one column per ASCII tab. A definition ends at its body's exclusive end; EOF follows skipped whitespace. Sources: `compiler/READER.md:23–29`, `compiler/src/reader.ml:109–120,140–178,210–243,245–267`, `compiler/src/reader.mli:1–22`.

**INFERENCE:** All 125 rows produce the ordered definitions below. The numbers are spellings at distinct source occurrences. This predicts neither interner identity at runtime nor that an application head resolves.

```text
f1(x)  -> Apply(tuple, [Literal("7"), Apply(tuple, []), Literal("7")])
g2()   -> Apply(_x9, [])
```

There are eight maximal words in lexical order: `def f1 x tuple tuple def g2 _x9`. The program retains six word spans; the two spans for `def` are extra lexical evidence. Each row records two definition spans, five expression spans, eight word spans, and a separate EOF. Across the product that is 1,875 spans and 125 EOF positions. Length counts for 47/48/49/50 bytes are 64/48/12/1. EOF line counts for 2/3/4/5 are 8/36/54/27; all EOF columns are 1.

**PROPOSED CONTROLS:** First choose the earliest layout with any difference in product order SP, TAB, LF, CR, CRLF with C varying fastest. Within that layout choose the earliest differing boundary in original-byte order. Coordinates below are offset/line/column. These deliberately faulty models do not posit a reader defect.

| Model-only fault | First layout (A,B,C) | Boundary | Predicted correct | Predicted faulty | Predicted differing layouts |
|---|---|---|---|---|---:|
| CRLF contributes one reported byte | SP,SP,SP | EOF | 47/2/1 | 46/2/1 | 125 |
| CRLF contributes two breaks | SP,SP,SP | EOF | 47/2/1 | 47/3/1 | 125 |
| TAB advances to next eight-column stop | SP,SP,TAB | second definition and its keyword start | 30/1/31 | 30/1/33 | 61 |
| Keep first `7` location for both | SP,SP,SP | second literal start | 27/1/28 | 16/1/17 | 125 |
| End final definition at EOF | SP,SP,SP | second definition end | 44/1/45 | 47/2/1 | 125 |

Non-EOF CRLF controls first differ at `SP,SP,CRLF`: the second definition and keyword start at 31/2/1, not 30/2/1 (one-byte mutant) or 31/3/1 (two-break mutant). An all-space row has only the fixed trailing tab; any column change there is erased at the final break, so it does not distinguish tab stops.
