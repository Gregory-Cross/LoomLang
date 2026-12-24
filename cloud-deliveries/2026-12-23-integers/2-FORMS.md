# The form of an integer: two designs and a choice

What the pages say already stands in [1-SOURCES.md](1-SOURCES.md).

**First a difference.** Our task says that the owner settled this: "The operations are two rows, one for naturals and one for integers." The repository records something else (SOURCE, `docs/design/DECISIONS.md:930`): "They are written as two rows of numbers, one for 0, 1, 2, ... and one for -1, -2, -3, ..." One speaks of operations, the other of numbers. Both can hold together, and the chosen design meets both: two series of operations, and an integer written in one of two rows of numbers. **The owner should say which of the two they decided.**

A second one: `docs/design/DESIGN.md:2019` adopts four kinds of values, natural, bytes, tuple and case. Either design below adds a kind for negative numbers, so it needs the owner's yes.

## Design A: a kind of its own

An integer is a value of kind `integer`. Its header has a sign and a width. The natural 3 and the integer 3 are two values that never equal each other.

| Question | Answer |
|---|---|
| program | `iadd`, … as on [our page](PAGE.md), and two more, `to-integer` and `to-natural` |
| pool | `["integer",0,3,"101"]` is the integer 5, with 1 in place of 0 it is −5. The integer 0 has sign 0 only |
| record | needs a mark, or the integer 5 and the natural 5 read alike: `+5`, `-5`, `+0` as texts |
| zero | one integer 0, but beside it the natural 0. The standing zero gets a twin |
| width, sign | digits of the magnitude; the sign is in the header and free |
| natural → integer | copies the digits: a steps, R = a, T = 2p, so [3a+2p, a] with p = bits(2(a+2)). For 5: [17,3] |
| integer → natural | the same price if it isn't negative; else none, [a+1,0] |
| undefined, prices, order, refusals | as on our page |
| an integer operation on a natural | wrong kind, none |

*For it:* a program that mixes the two up gets none each time, not only when a number happens to be negative. The kind of a result never depends on digits.
*Against it:* two zeros. Each length, index, counter and constant that meets an integer has to be converted: 9 more work and 1 more construction for the smallest numbers, 17 and 3 for 5, and one more site. The mathematics says ℕ ⊂ ℤ, and each proof would carry the map between them.

## Design B: one line of numbers

The naturals stay what they are. Only the negatives are new, a kind `negative` with the digits of the magnitude. An integer is one or the other.

| Question | Answer |
|---|---|
| program | `iadd`, `isub`, `imul`, `idivmod`, `icompare`, `ineg`, `iabs`. No conversion |
| pool | 5 as today; −5 is `["negative",5]` or `["negative",3,"101"]` |
| record | 5 and `-5` |
| zero | one in the whole language, and its name stays |
| width, sign | digits of the magnitude; the sign is the kind and is free |
| natural → integer | nothing happens, nothing is paid |
| integer → natural | `icompare` with 0, and use the number itself; or `iabs` |
| a natural operation on a negative | wrong kind, none |

*For it:* it is word for word the row of 0, 1, 2, … and the row of −1, −2, −3, … A length or an index is an integer at once. A result that isn't negative can be used as an index at once.
*Against it:* `sub` in place of `isub` goes unnoticed as long as no operand is negative: `sub` of 3 and 5 gives 0. The kind of a result can depend on digits, so a compiler learns it only from the value.

## The digits: magnitude, or −1−n

In the second row one can keep n for −1−n. The shelf does so today: `examples/run.py` writes `tag('zrow', 1, -x-1)`.

| | digits of \|z\| | digits of −1−z |
|---|---|---|
| −1, −4, −8 | 1, 100, 1000 | 0, 11, 111 |
| no second zero | needs a rule: the magnitude is at least 1 | by itself |
| width of −z | that of z | one less for powers of 2 |
| `ineg`, `iabs` | copy a digits; the headers give c | count up or down by 1, with a carry; c only after a size pass |
| `imul`, `idivmod` | the natural schedule on the digits | the same, after adding 1 to each negative operand, and taking 1 off a negative result |
| x ↦ −1−x, bitwise work | a count by 1 | only the kind changes |

The rule "at least 1" is of the kind that the pool has already: "the highest digit is 1".

## Who pays for the sign

SOURCE, `docs/design/DESIGN.md` §15.11: "The first digit includes the natural's tag." The sign is one more value of this tag, so it costs no cell. It can't be used to store things for free: each number has at least one paid digit and one sign, so there are never more signs than paid digits.
Reading it is reading a header, which E3-b makes free. The price that a sign *causes* is paid by the row it chooses: unlike signs mean a difference and not a sum, a negative dividend one step and one cell more.

A sign with a cell of its own would make 5 and −5 differ in price in every operation, or make every natural pay for a sign it doesn't use.

## The choice

**Design B with the digits of the magnitude.** PROPOSED. It has one zero, no conversions, the prices of the naturals where the steps are the same, and it adds one kind and touches no old value. Its weak point, `sub` for `isub`, is a mistake that a checker of programs can find: a warning where the result of an integer operation goes into `sub`.

Could `iadd`, `imul` and `icompare` then be dropped, with `add`, `mul` and `compare` taking negatives too? On naturals they give the same answers and prices. Only `sub` and `divmod` need a second form. That would save three names. We keep the two series, since the task calls them settled, and since `add` then still notices a negative that came in by mistake. A question for the owner, not urgent.
