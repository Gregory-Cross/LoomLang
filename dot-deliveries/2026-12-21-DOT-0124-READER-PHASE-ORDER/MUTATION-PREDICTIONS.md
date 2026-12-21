# Frozen discriminator predictions

INFERENCE. These estimates use the cube structure and the hand-worked additional inputs, not checker output.

| Deliberately wrong model | Predicted differing decision records | Reason |
|---|---:|---|
| Final choice is the earliest source fault by byte offset, ignoring phases; size guard is unchanged | 18 | On each of four separators: syntax before either unsupported suffix or the incomplete-leading-byte suffix (3), and leading-zero run before the incomplete-leading-byte suffix (1). X01 and X02 also have an unsupported scalar earlier than the encoding fault. |
| Clip at the limit and read the clipped bytes | 49 | All 48 one-less calls cross the size guard; X11 does too. Each incorrectly yields a source result. |
| Treat CRLF as two line breaks | 16 | All 12 in-limit CRLF matrix calls expose a position after it. X02, X07, X08 and X10 do too. |
| Advance columns by encoded byte length | 2 | X01 and X02 reach an encoding fault after a completed multibyte scalar on the same line. The matrix's mutually exclusive suffixes never combine a completed multibyte scalar with a later encoding fault. |

No mutation is predicted to survive. The size guard is tested independently of location; it has no source position.
