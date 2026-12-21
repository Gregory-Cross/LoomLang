# Predictions, written before executing the Python checker

**SOURCE premises.** At the public pin, `value.ml:116–133` dispatches exact bytes and the supplied child count; `value.ml:97–114` defines entry, lookup and insertion; `natural.ml:65–80` validates ASCII digits in full and only then folds them. Seed every case with none and natural seven, outside the measured decode trace. Existing TSV rows are inert source evidence, not checker inputs.

**INFERENCE, by combinatorics.** For positive length ℓ, each selected first byte occurs on `5 × 12^(ℓ−1)` rows. One first byte is reserved, eight are unknown and three are known. Of the known tags, ordinary none contributes one row at length 2; length 3 has four one-digit natural rows and five correctly supplied tuple rows; length 4 has 3 × 4 two-digit naturals. Empty is malformed with all five child lists.

| Family / length | Labels | OK | Malformed_frame | Reserved_sequence | Unknown_kind |
|---|---:|---:|---:|---:|---:|
| Alphabet 0 | 5 | 0 | 5 | 0 | 0 |
| Alphabet 1 | 60 | 0 | 15 | 5 | 40 |
| Alphabet 2 | 720 | 1 | 179 | 60 | 480 |
| Alphabet 3 | 8,640 | 9 | 2,151 | 720 | 5,760 |
| Alphabet 4 | 103,680 | 12 | 25,908 | 8,640 | 69,120 |
| Alphabet subtotal | 113,105 | 22 | 28,258 | 9,425 | 75,400 |
| Every first byte | 256 | 1 | 2 | 1 | 252 |
| Eleven originals, each with five changed forms | 66 | 11 | 55 | 0 | 0 |
| Total | 113,427 | 34 | 28,315 | 9,426 | 75,652 |

**INFERENCE, observable effects in the models.** The 34 successes comprise 22 naturals, 10 tuples and 2 existing-none returns. None of the clean natural successes returns seven on its *first* decode. Expect 32 first value constructors, candidates, lookups and insertions; 32 repeat constructors, candidates and lookups; zero repeat insertions. No refusal calls a value constructor, candidate/lookup or insertion, or alters membership. Some malformed N rows still call `Natural.of_decimal`: expect 144 first parse calls in the alphabet family (12 with one-byte operand, 132 with two-byte operands), zero in the first-byte family, and 16 in the canonical family (six originals, five extra-LF and five CRLF attempts; longer zero-prefixed forms are stopped by the header guard). That is 160 first parse calls, including 138 malformed, plus 22 successful repeat parse calls. Largest supplied header: 22 bytes (a changed 2^60 header); largest child count: 10; cap not reached. The alphabet labels are distinct; 12 first-byte and 32 canonical labels repeat an earlier byte/children pair, so all 113,427 labels still contribute (113,383 distinct pairs).

**PROPOSED detection predictions.** Rank a witness by header length, supplied child count, raw byte lexicographic order and then fixture child order. The candidate smallest labels below are in the alphabet family. Every changed model should differ in result, ordered content, exact bytes, or the directed operation trace.

| Change | Bytes (hex) | Children | Predicted difference |
|---|---|---|---|
| Accept leading zero in N | 4e30300a | [] | Malformed becomes natural 0 |
| Accept leading zero in T | 5430300a | [] | Malformed becomes empty tuple |
| Accept trailing bytes after O LF | 4f0a00 | [] | Malformed becomes none |
| Drop NUL in N numeral | 4e00300a | [] | Malformed becomes natural 0 |
| Normalize final CRLF | 4f0d0a | [] | Malformed becomes none |
| Ignore canonical T width mismatch | 54310a | [] | Malformed becomes empty tuple |
| Reverse tuple children | 54320a | [none, 7] | Order changes, same local header |
| Test LF before S reservation | 53 | [] | Reserved becomes malformed |
| Construct preseeded seven on short N refusal | 4e | [] | Same refusal and membership, constructor and lookup observed |
| Look up existing none on S refusal | 53 | [] | Same refusal and membership, lookup observed |

The shortest direct Natural/header contrast is decimal payload hex `3030`: it denotes mathematical zero for `Natural.of_decimal` and prints `30`; the local frame `4e30300a` is malformed before calling the decimal parser.
