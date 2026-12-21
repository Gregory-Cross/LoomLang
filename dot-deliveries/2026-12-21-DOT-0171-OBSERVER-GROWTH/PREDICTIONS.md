# Frozen predictions · Loom desk card 0171

2026-12-21T23:40:02.328445985Z

This is a desk-model experiment over the admitted forms in the card. Before writing/running the comparison, I predict:

- 198 labels (3 widths × 33 depths × 2 inputs), with 42 separately rendered bounded labels (depth 0–6). At fixed depth and width the graph has `d+1` reachable nodes and `wd` field references, no unreachable builtin none. The fresh frame probe store retains `d+2` nodes including none; one new natural before execution, a reuse hit when Eval receives it, and one new tuple per call.
- The main input is read once. Each of the `d` calls adds one call debit, `w` local reads and a tuple. The first tuple's A is `w*max(1,bit_length(input))`; later A is `w`. Each tuple R is `w+1`; T and W are zero. Full invoice totals are `2` at depth zero and `2+d(3w+2)+w(p-1)` otherwise. The invoice W component alone is `2+d(w+1)`. The `d+1` returns cost zero.
- Fragments follow `L(0)=1+decimal_digits(input)`, `L(i)=wL(i-1)+w+2`. Constructor-log fragments occur once per positive level in inner-to-outer order; final-answer text adds a second copy of the last level when d>0. Empty log is a literal hyphen, not a text fragment.
- Compact graph size is `63+decimal_digits(input)+d(36+3w)+(w+1)sum_{j=1..d} decimal_digits(j)`. The ID at depth 10 first needs two digits. The report envelope and its LF are not included.
- First strict crossings of 1024 / 65536 / 1048576 bytes respectively, hand derived. A dash means no crossing through depth 32.

| w | input | final text | all log fragments plus final text | compact graph |
|---:|---:|---|---|---|
| 2 | 0 | 8 / 14 / 18 | 6 / 12 / 16 | 21 / — / — |
| 2 | 1234567890 | 7 / 13 / 17 | 5 / 11 / 15 | 21 / — / — |
| 3 | 0 | 5 / 9 / 12 | 5 / 8 / 11 | 19 / — / — |
| 3 | 1234567890 | 4 / 8 / 11 | 4 / 7 / 10 | 19 / — / — |
| 4 | 0 | 5 / 8 / 10 | 4 / 7 / 9 | 18 / — / — |
| 4 | 1234567890 | 4 / 7 / 9 | 3 / 6 / 8 | 18 / — / — |

- The full frame/primitive log also has accounting/delta prefixes and separators. I predict its first 1,048,576-byte crossing is the same as the log-fragments-only crossing, which is not always the same as the log-fragments-plus-final-answer crossing.
- All six altered models are distinguishable. The wrong fixed-width ID count should first differ at depth 10; most other changes should first appear at depth 1, forgetting earlier log entries at depth 2. No synthetic expanded text is created at depth >6; no real program, capacity failure, or compiler probe is run.
