# P61 reporting addendum

SOURCE. These corrections apply only to the original explanatory text. They preserve the original predictions, chronology, captures and patch.

## P61-1

Replace the first sentence under Scope and result in DIFFERENCES.md with this text.

The 121 unplanted row names include two replay populations and two harnesses. Excluding those four leaves 117 healthy row names.

INFERENCE. The remaining count is 117 + 22 − 6 − 7 + 4 = 130 distinct inputs after mixed overlap, aliases and extra cases.

## P61-2

In prior/expected.json supersede only “Json_in diagnostic suffix is unbound.” in the two reasoning entries below.

**bad-repeated-key**

JIN 99 places the repeated member v0 at byte 346 (/pool/v0).

**bad-malformed-numeral**

JIN 132–133 places the noncanonical natural at byte 342 (/pool/v0).

SOURCE. Both observers reproduce these stderr suffixes. JIN denotes reference/ocaml/src/json_in.ml. See the original review CORRECTIONS.md lines 5–17 and replay.jsonl under the two control names.
