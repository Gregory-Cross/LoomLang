# What the seven ask storage for

SOURCE for the table, measured with `checks/memory.py`: 343 of 343 pairs of operand and operation ask for exactly this. A block has 88 bytes on this target, a slot 8, a word 4. n and m are the words of x and y, N those of the divisor.

| Row | While the work or the full pair is held | Formed: blocks | their digits | Holds at the commit | When it goes |
|---|---|---|---|---|---|
| `mul.natural` | n+m words, zeroed | 1 | words of xy | 1, the ticket | with the last hold |
| `divmod.funded` | n+1 words: N of the remainder, n−N+1 of the quotient | 3, the pair with 2 slots | words of q, words of r | 3: the ticket, two slots | q and r when the pair dies or later, if a `get` has them |
| `divmod.short` | – | 3 | 1 word for 0, n words for r | 3 | the same |
| `divmod.zero` | – | 1, the pair with 2 slots | none | 3: the ticket, one more on the standing zero, one more on x | the same |
| `shl.zero` | – | 1 | 1 word | 1 | with the last hold |
| `shl`, `shr` near and far, `and`, `or`, `xor` | – | 1 | words of the result | 1 | the same |
| any wrong kind | – | none | none | 1 on the admitted none | the same |

- The buffer lives from the work check to the end of the emission, and `reckon` gives it back on every way out.
- The standing zero is made before the first event, only if the program has a `divmod` and the pool no rooted zero: 1 block and 1 word, held by the pool.
- To spell a number in decimal a copy of its words is made and dropped at once: twice for the event's line and once for the projection; `shl.zero` spells its 0 in the line without one.
- **The machine's own count agrees:** `blocks_allocated` and `owners_acquired` of the live record rise by the columns "blocks" and "holds" in all 343. **It does not count digits or buffers.** A buffer that is never given back leaves the live record at `ok` (fault 4).
- The price: T of a funded division has B+K = a+2 digits for buffer and store. The C code takes n+1 words, so up to 63 digits more by rounding.
