# 6 · Changes 3, 4 and 5

Prices and sizes: SOURCE, own runs ([results/records.md](results/records.md), [results/programs.md](results/programs.md)). Judgements: INFERENCE.

## Change 3 · A shorter record line

| | bytes | no repeat | no decimal form | no `L` | all |
|---|---:|---:|---:|---:|---:|
| the draft's whole test set | 8,661,191 | 4.1 % | 0.3 % | 0.01 % | 4.3 % |
| one product of 8 digits | 3,394 | 7.5 % | 0.9 % | – | 8.0 % |
| one product of 1,024 digits | 8,802 | 33.0 % | 14.3 % | – | 40.2 % |
| one product of 8,192 digits | 46,146 | 46.7 % | 21.4 % | – | 57.4 % |

**For.** A long result stands in a line four times, twice in binary and twice in decimal. Turning a long number into decimal is real work for every build, and the price doesn't speak of it. The decimal form also misleads common tools: `JSON.parse` in a browser turns 12345678901234567890 into 12345678901234567000 without a word, and Python refuses numbers of more than 4,300 decimal digits unless told otherwise. `L` is min(a,b), which any reader sees from `a` and `b`; no rule uses it.

**Against.** Edition 3 writes the same repeat and the same decimal form, and is frozen. Its rows live on in edition 4. If the seven differ, one record has two kinds of Commit, and every reader needs both. "The Commit shows what was published" is a rule that a person can keep in mind. The decimal form is what a person reads: 13 ÷ 3 gives 4 and 1, not `100` and `1`. And for ordinary numbers the gain is small. The start's data, which every event line repeats, take 20.8 % of the set's bytes, five times as much as the repeat in the Commit.

**Verdict.** The repeat and the decimal form: **a later edition**, all rows at once, together with the repeated start data. If only one could go, take the repeat, not the decimal form. `L`: **before the freeze** if the page is opened anyway, since nothing depends on it. It is not worth opening the page for.

## Change 4 · Digits that no step can read

| Event | draft | with 4 |
|---|---:|---:|
| `and` of 64 digits and 1 | 100 | 37 |
| `and` of 1,024 digits and 1 | 1,076 | 53 |
| near `shr`, 1,024 digits, amount of 10 digits | 2,116 | 1,604 |
| far `shr`, 1,024 digits, amount of 20 digits | 1,094 | 50 |
| short division, 8 digits by 1,024 | 1,152 | 128 |
| counting the ones of a number of 512 digits | 748,525 | 17.5 % less |
| the other programs of part 5 | | 0 to 0.3 % less |

**For.** The widths alone show that the digits can't matter, so the price stays honest. A test of the last digit of a long number shouldn't cost its whole length.

**Against.** Today one sentence covers all seven: *you pay a+b for the operands*. With 4 there are five cases to remember. And the old rows in the same edition do the same: a `compare` of different widths pays a+b and reads no digit, and a tuple pays the digits of each field and reads none. So α means "the arguments are priced" and not "these digits are read" (DESIGN 15.6). Changing it for four rows gives one edition two meanings of α. The programs of part 5 hardly notice.

**Verdict: a later edition,** and then for `compare`, `tuple` and `case` as well, as one new rule about α.

## Change 5 · Shifting zero

| 0 shifted left by | 1 | 8 | 40 | 1,000 | 1,000,000 |
|---|---:|---:|---:|---:|---:|
| draft | 24 | 66 | 174 | 2,118 | 2,097,282 |
| with 5 | 16 | 19 | 21 | 25 | 35 |

Packing 32 bytes into one number, half of them 0, gets 19.4 % cheaper; the programs of part 5 have no such shift and gain nothing.

**For.** The draft can stop a run for work although the answer is 0 and has one digit. The owner's rule is that the size of the *result* is priced first, and here that size is known to be 1 from the header. DESIGN 15.12 speaks of "a nonzero left shift" for the same reason. The draft already looks at the zero mark for a divisor, so the refusal to look here is the odd one. **The page gets shorter:** without x = 0 the row has no zero test, so its count is b+R like that of `shr`, and the set S is always one interval. The third kind of set, "point and interval", goes with its special rule for D, and so does the example for it. Few pieces of the page are harder to read.

**Against.** One more row, 42 instead of 41, in descriptor, evaluator, runtime, planner, gate and tests. The certified stop needs its exact order with the new row fixed. `mul` with 0 gets a finer S, but no cheaper price, so the two zeros are treated unlike. It isn't built here, so nobody has seen it run.

**Verdict: before the freeze, if change 1 or 2 opens the files.** It removes more rules than it adds. If the owner wants the freeze with the least work, it can wait for a later edition: it makes nothing wrong today, only dear.
