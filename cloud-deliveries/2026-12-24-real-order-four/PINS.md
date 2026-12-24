# more-pins.patch and PAGE.diff

## The 42 lines: PASS WITH NITS. They go in

Read and run by a subagent of this session, on Linux with Lean 4.34.0; faults chosen before the author's were opened. SOURCE.

- **Each line is true and none is empty.** They refuse what they should: of 13 weakenings, each of which still builds, the old check noticed 0 and this one 11. The author's own eight: 8 of 8.
- **Nothing else, nearly.** Seven of nine harmless changes pass: other names of bound variables, comments, order of lemmas, another way to write the same. Two are refused: two conditions of `rowOK` in another order, and a field with another name. That is a false alarm in the strict sense; the message names the line, and one line mends it.
- From nothing: build passed, 965 theorems, 40 files read again by the kernel, 21 of 21 of the folder's own faults.

| Weakened | Before | With the patch |
|---|---|---|
| 06 `answer`: other inputs mean whatever the program returns | not seen | seen |
| 09 `Input` with a further condition; `Input.path` not read from `ids`; `Walk`; `sameGraph`; `negativeAnswer` (five faults) | not seen | seen |
| 10 `checkedRows` for d ≤ 100 only; `rowOK` with a bound on the third entry | not seen | seen |
| `enters_finite`, `enters_pell`, `enters_double` (three) | not seen | seen |
| 06 `price`: some number that fits, no formula any more | not seen | **not seen** |
| `lucas` for n below 10^6 only | not seen | **not seen** |

**The nit:** the heading says that the definitions of this folder are pinned. `ShelfDouble.price` isn't, and the statements of `lucas`, `value_plain`, `value_ruled`, `value_of_run` and `returns_of_value` aren't written out. Nothing is wrong today: it is a gap in the guard against later changes, and older than the patch. PROPOSED for later, not in this install: this line, which holds today and fails on the fault above, and the other names in the heading.

```lean
example (n q : Nat) : ShelfDouble.price n q = ⟨15 + (5 * bits q + 3 + 4 * pw (bits q) (bits q)) + (bits (q + q) + bits n + 4 + 4 * pw (bits (q + q)) (bits n) +
    if bits (q + q) = bits n then 2 * max (bits (q + q)) (bits n) else 0), bits (q + q) + 2⟩ := rfl
```

## The sentence of PAGE.diff: PASS

SOURCE, from Table E4-b, by hand and by enumeration (488,601 pairs of widths; for `shl` 3,083 numbers x with amounts up to 59 digits):

| It says | Computed |
|---|---|
| `8p` for a division of a shorter number | T of `divmod.short` is 8p. The old "4p for the others" was wrong for every a < b |
| `4p` for the others | T is 4p for the shifts, `and`, `or`, `xor`, and in E3-b for `add`, `sub`, `compare`; 0 for `divmod.zero` and the wrong kinds. "At most" is right |
| a+b+8p for a product, a+2+8p for a funded division (unchanged) | R+8p = a+b+8p; B+K+8p = (b+1)+(a−b+1)+8p = a+2+8p |
| p "little more than the width of a+b" | 0 to 2 more |
| for `shl` "little more than the wider of b and the width of a" | 1 to 3 more. An amount of 21 digits: p = 23, 4p = 92 |

It belongs to the page of the memory limit, not to edition 4, and isn't part of this install.
