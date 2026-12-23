# The three patches, read

SOURCE = seen in a file or a run here, INFERENCE = argued, PROPOSED = my choice. "The author" wrote patches 1 to 3. `4-READER.patch` has my corrections; it goes on top of the three and nobody else has read it.

## 1 · What was written before

[BEFORE.md](BEFORE.md) says what the theorems should say when one event forms three values. **It isn't mine.** A wrong diff command had shown me parts of the author's proofs on names before I had written anything. So a subagent wrote it that saw only the extension and the page. I then compared:

| Demand | Found in 3-DIVISION | Now |
|---|---|---|
| the price of an event is the sum of the costs of all it makes, not only at least each of them | `construction_is_cost`: equality, for every event | same |
| the 3 for ⟨0, x⟩ is a header and two slots, nothing for the zero | yes | same |
| k counts values, not events | `kth_value_formed`: yes | same |
| **from an event one can tell its numbers** | only by counting through the list; no theorem names the event | `event_numbers`, `division_event`: after m values the quotient is m+1, the remainder m+2, the tuple m+3, at 3 + both widths |
| each event makes as many values as its row says | `event_forms_its_row`: yes | same |
| `mentions` has all three names | yes, **but nothing would notice if it hadn't** | examples and a planted fault |
| a refused row leaves only itself possible; one name, one value; what is held is paid for; the core decides | yes, the old sentences word for word | same |
| the earlier rule may give q and r one name | yes: the rule is asked three times, the tuple's key has its answers | same |
| **`Good` holds for a document without a zero** | no: it asks for the zero if the program divides, and the reader installs it | accepted, see below |
| the bounds of a funded division aren't called sharp | "not both need occur": right | same |

**The standing zero.** The demand was that a pool without a zero stays in order by itself. The author lets the reader add the zero to the installed values of a program that divides. I checked both cases (`Checks.lean`): with it `good` is true, without it false. So the hypothesis is met by every document that is read. One effect is not said in the text: under `--earlier` a computed zero in such a program then takes the standing name. INFERENCE: harmless, since no edition has that rule and a division.

## 2 · The lines that the author names

| Lines | Verdict |
|---|---|
| `Edition3/Same.lean`, `Record.lean`: `up_inj`, `same_run`, `same_record_any_rule`, `same_names_in_order`, `kth_forming_event` | right, and as strong as their words. None has a hypothesis |
| `Act.made`, `Effect.commit` | right. Quotient, remainder, tuple, and the tuple's key has the two names just given |
| `divmodQuote` | right against the page, and by part 3 |
| `opLits` | right. It also counts a division in code that is never reached; that only asks for a zero that the reader installs |
| the standing zero in `Decode.lean` | right: installed only if the program divides and the pool has none |

**Weaker than its words?** No theorem is. **A hypothesis that is never met?** No. `kth_forming_event` now has one (no event of three values); every program of edition 3 meets it, which is proved.
**But the statements stood in one place only.** If one is weakened and its proof still goes through, no check speaks. Four of my twelve faults did that. The theorems on names are now repeated word for word in `Checks.lean`, as those on runs already were. INFERENCE: the text of edition 3 on main has the same gap for its theorems on names.

## 3 · Prices, digits, refusals

A subagent wrote a model of the whole record from the pages alone ([drawn/RESULT.md](drawn/RESULT.md)); it had read no other model and neither `Price.lean` nor `Width.lean`.

| Starts | Number | Differences |
|---|---:|---:|
| from 2,000 drawn programs, stopped at the exact prices of their own events, one unit short, and by a schedule | 31,719 | 0 |
| every pair x, y from 0 to 70, all seven operations, paid | 497 starts, 35,287 pairs | 0 |
| the same pairs, one unit of work short | 35,287 | 0 |
| left shifts with little work | 5,041 | 0 |
| starts of the evaluator's own delivery | 575 | 0 |

- The evaluator's records equal the model's byte for byte, digit ranges included. The Lean answers equal it in every field that they have. The binary was that after patch 3.
- No start was refused before entry, so nothing agrees by refusal. All 16 new rows were paid and also refused.
- Five faults in the model are reported by the comparison; that in the digits by the evaluator only, since `e3run` had none then.
- **The price of `and`, `or`, `xor`** is R+1 in all three. The owner hasn't decided.
- **For the page (PROPOSED):** for a funded division with b ≥ 2 it gives 5 to a+4 as possible constructions. 5 occurs only if a ≤ b+1. The lower end max(5, a−b+4) is right and occurs for all widths that I tried (up to 9); a+4 fails only at widths 3 and 2.

## 4 · Twelve faults

`tools/twelve.py`. **Before: 8 noticed. After `4-READER.patch`: 12** ([logs](logs/)). Not noticed were four statements that say less: `mentions` without quotient and remainder; "value k" only for runs without a division; a paid number whose event is no longer said to have made it; and the division by zero without its remainder.
Four new faults of this kind and of the digits stand in the folder's `faults.py`.

## 5 · The digits read

It was short, so it is done: `LoomE3/Digits.lean`, 260 lines, two thirds of them proof.

- `digits`: the page's table of ranges for the ten operations on two numbers.
- `digits_inside`: no digit above an operand's width is read.
- `digits_enough`: two pairs of operands with the same headers and the same digits in these ranges have the same row, price, bounds and value. So the table leaves out nothing that the result needs. Excepted is the value ⟨0, x⟩, which holds x unread.
- `e3run` prints the ranges under the new profile, and check 5 compares them: 205 events of the 305 fixed documents, and 8,763 events of 3,000 drawn starts, no difference from the evaluator. Seen to fail with a planted fault.

**Worth it?** Yes: the owner decided that records show digits as ranges, and this is a statement about them that a comparison can't give. Not worth it now: the schedule of steps behind the price. It would need a model of the digit machine for each operation, and no theorem here waits for it.

## 6 · Verdicts

| Patch | Verdict | Why |
|---|---|---|
| `1-CORRECTIONS` | **PASS** | the map is one to one, the crash is mended, check 6 looks at the copy |
| `2-PRODUCT` | **PASS** | value, price and both sharp bounds are right. The author's `faults.py` stops with an error after this patch alone, as REVIEW.md of that branch says; patch 3 mends it |
| `3-DIVISION` | **PASS WITH NITS** | nothing is wrong. Missing were the link from an event to its numbers and a second place for the statements; `4-READER.patch` has both |

All of this holds for the patches with the SHA-256 in `SHA256SUMS.txt`.
