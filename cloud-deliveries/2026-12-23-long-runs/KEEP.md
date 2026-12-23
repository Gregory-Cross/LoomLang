# A record that nobody wants to keep whole

*PROPOSED. A page to choose from, not a rule.* Measured on program 1 with 297,526 lines and 884 MB (SOURCE, run here).

One fact decides most of it: **the same start gives the same record on every run.** So a lost record can be made again, in 12 s here, as long as the start and the evaluator are kept.

| | What is kept | Bytes | What it still proves | What it no longer proves |
|---|---|---:|---|---|
| A | The whole record, packed (`xz -1`) | 21.2 MB (`gzip -6`: 47.2) | Everything. A reader needs no evaluator. | Nothing is lost. |
| B | Digest, length and last line, read as a stream | about 700 | *Which* record it was. Whoever runs it again sees at once whether they got the same one. | What stood in it, without running again. If the digests differ: where. |
| C | A comparer that reads both sides at once and keeps the verdict (`tools/both.py`) | about 400 | That on this day, evaluator and image wrote the same bytes. | Anything about a later run. That both are *right*: a fault they share passes. |
| D | B with a digest for each 10,000 lines (`tools/keep.py`) | 2.8 KB | As B, and *which stretch* differs. A single stretch can be made again and shown to belong to the kept run. | As B, but the place is known to 10,000 lines. |

**Checked:** in D, stretch 17 was made again and had its kept digest. With one word of line 175,000 changed, the same command refused it. In C, one changed bit was found with its line and byte. NOT RUN: any of this with the pinned Windows images.

## What none of them does

- A digest doesn't say that a record is right. It says that it is *this* one.
- B, C and D hang on the evaluator that made the record. Its digest and that of the start must stand beside them, or the note is worthless.
- Making a stretch again means running from the beginning. Neither today's evaluator nor the image can start in the middle. A model in Python can, from saved states (branch dot/0434; read, not run here). That would be a fifth way, once a state has a definition.
- The last line alone says little: it holds the answer, not the price. The line before it holds the sums paid.

## My lean

**D and C together: under 4 KB for each run.** Run both sides at once, compare every byte, and write one note: digests of start, evaluator and image, the length, the digest of the whole, one digest for each 10,000 lines, the last event and the last line. That keeps what a reader can check, and the rest can be made again.

**Keep A as well for the first real certificate, and for each result that is published.** 21 MB is cheap, and it is the only form that survives the loss of the evaluator. At 30,000 lines it should be about 2 MB (INFERENCE, from the same ratio).

What would change my mind: a record that takes hours to make. Then D's "run it again" is no longer cheap, and A becomes the rule.
