# Answers to the ten exercises

*Did I get it right?*

Try the [exercises](EXERCISES.md) first. Every price here was computed by hand from [the sheet](SHEET.md) and is what the reference evaluator pays. Prices are work / construction. Each input is a link to a complete start; run it like [first.json](first.json). Your program may be right and have another price, if it has other sites.

## 1. Say the price first

[The start](starts/e01-three.json). Both numbers have two binary digits: a = b = m = 2, p = bits(12) = 4. The addition costs 2 + 2 + 9 + 16 = 29 work, and 3 construction, since 5 has three digits. Entering and two reads cost 3. In all **32 / 3**.

## 2. Only one branch

The root is `["case_of", "test", "order", [[0, "low"]], "rest"]`; `test` compares the input with 6, `low` is the pool's 6, `rest` reads the input.

| Input | Result | Comparison | Whole run |
|---|---:|---:|---:|
| [2](starts/e02-2.json) | 6 | 25 / 2 | 29 / 2 |
| [6](starts/e02-6.json) | 6 | 36 / 2 | 40 / 2 |
| [9](starts/e02-9.json) | 9 | 31 / 2 | 35 / 2 |

The other 4 work: entering, two reads for the comparison, one read of the answer. For 2 the table has `low`, for 6 and 9 `rest`, never both. Input 6 costs most because 6 and 6 have the same number of digits.

## 3. A loop

| Input | Result | Whole run | `call` lines |
|---|---:|---:|---:|
| [0](starts/e03-0.json) | 0 | 30 / 2 | 1 |
| [1](starts/e03-1.json) | 1 | 107 / 6 | 2 |
| [3](starts/e03-3.json) | 6 | 276 / 18 | 4 |

It ends because n gets smaller by 1 at each call and the call with 0 calls no more. The additions come last in the table: each waits for the call inside it.

Let P(n) be the price of `sum(n)` once it is called. P(0) = 3 / 0 + compare(0, 0) = 27 / 2. For n > 0, P(n) = 6 / 0 + compare(n, 0) + sub(n, 1) + P(n − 1) + add(n, 1 + … + (n − 1)). The 6 are five reads and the call. So P(1) = 104 / 6, P(2) = 188 / 11, P(3) = 273 / 18; `main` adds 3 / 0.

## 4. Go through a tuple

| Input | Result | Whole run | `get` lines |
|---|---:|---:|---:|
| [⟨⟩](starts/e04-0.json) | 0 | 33 / 3 | 0 |
| [⟨2,5,2⟩](starts/e04-1.json) | 9 | 325 / 30 | 3 |
| [⟨1⟩](starts/e04-2.json) | 1 | 118 / 8 | 1 |
| [⟨5⟩](starts/e04-5.json) | 5 | 126 / 10 | 1 |

The two fields 2 are one pool entry, but two positions, and both are read. The loop ends because i grows by 1 at each call and stops at the length.

Let j be the length and B(i) the price of `walk(t, i)` once it is called. B(j) = 3 / 0 + length + compare(j, j). For i < j, B(i) = 8 / 0 + length + compare(i, j) + get(i) + add(i, 1) + B(i + 1) + add(field i, sum of the later fields). The 8 are seven reads and the call. For ⟨2,5,2⟩, B(3), B(2), B(1), B(0) are 34 / 4, 133 / 12, 227 / 21, 321 / 30; `main` adds 4 / 0.

## 5. Stopped

| Allowances | Ending | `requested` | `deficits` | Paid in all | Left |
|---|---|---|---|---|---|
| [31 / 3](starts/e05-work-0.json) | work ran out | [29,3] | [1,0] | 3 / 0 | 28 / 3 |
| [32 / 2](starts/e05-construction-1.json) | construction ran out | [29,3] | [0,1] | 3 / 0 | 29 / 2 |
| [31 / 2](starts/e05-work-2.json) | work ran out | [29,3] | [1,1] | 3 / 0 | 28 / 2 |
| [32 / 3](starts/e05-restored.json) | result 5 | [29,3] | [0,0] | 32 / 3 | 0 / 0 |

`event_debit` is [0,0] in the three stops: nothing is paid for a step that isn't covered in full. Inside `fragments` the same line also has `"requested":[29,null]`: the evaluator's note before it knows the size of the sum. Use the member of the line itself.

## 6. The first rule that fits

| Input | Ending | Paid |
|---|---|---:|
| [`option.1(7)`](starts/e06-0.json) | 7 | 4 / 0 |
| [`option.1(5)`](starts/e06-5.json) | 5 | 4 / 0 |
| [`option.0(⟨⟩)`](starts/e06-1.json) | 0 | 4 / 0 |
| [plain 7](starts/e06-2.json) | 0 | 4 / 0 |
| [plain 7, second rule removed](starts/e06-no-rule.json) | `No rule fits` | 3 / 0 |
| [`option.1(7)`, the rules in the other order](starts/e06-reverse.json) | 0 | 4 / 0 |

A `var` pattern takes anything. If that rule stands first, the other is never tried. In that file the variable of the option rule is called `pick.r1.v`, because the rule is now the second. Entering, one read and the call are paid in every run, also in the one that ends with `No rule fits`; matching costs nothing.

## 7. Check, don't search

| Input | Answer | Paid |
|---|---|---:|
| [⟨6,3⟩](starts/e07-6-3.json) | `truth.1(⟨⟩)` | 80 / 5 |
| [⟨6,2⟩](starts/e07-6-2.json) | `truth.0(⟨⟩)` | 80 / 5 |
| [⟨7,3⟩](starts/e07-7-3.json) | `truth.0(⟨⟩)` | 80 / 5 |
| [⟨5,3⟩](starts/e07-5-3.json) | `truth.0(⟨⟩)` | 80 / 5 |

The root is `let` n, inside it `let` q, inside that the `case_of`. Without additions and comparison it costs 15: entering 1, each field 5, two reads of q, one of n, one of the answer. Then 29 / 3 for 3 + 3 (3 has two digits) and 36 / 2 for the comparison.

⟨6,2⟩ is rejected because 2 is the wrong certificate. With 3 the same claim about 6 is accepted. So a rejected certificate doesn't make the claim false.

If your program says yes to ⟨5,3⟩, it probably says yes whenever n is *at most* twice q. That happens if the yes stands in the last part of `case_of` and only `order.0` gives a no. The three other inputs don't show it.

## 8. Why a yes is right

| Input | Answer | Paid |
|---|---|---:|
| [⟨6,2⟩](starts/e08-6-2.json) | `truth.1(⟨⟩)` | 114 / 8 |
| [⟨6,1⟩](starts/e08-6-1.json) | `truth.0(⟨⟩)` | 93 / 6 |
| [⟨7,2⟩](starts/e08-7-2.json) | `truth.0(⟨⟩)` | 114 / 8 |
| [⟨5,2⟩](starts/e08-5-2.json) | `truth.0(⟨⟩)` | 114 / 8 |
| [⟨0,0⟩](starts/e08-0-0.json) | `truth.1(⟨⟩)` | 88 / 4 |

The proof, for an input of exactly two whole numbers:

1. The two `get` give n and q, and the two `let` name them.
2. The two additions are exact, so their result is 3q.
3. `compare` gives `order.1` only for equal numbers, and only that branch gives `truth.1(⟨⟩)`.
4. So a yes means n = 3q.

After `truth.0(⟨⟩)` you know that n isn't three times *this* q, and no more. After a stop you know nothing. The proof assumes that the evaluator follows the rules. It says nothing about other inputs: ⟨6,2,0⟩ also gets a yes, because nobody looks at the third field.

## 9. A bound before the run

Let M = b + 2. No number added or compared has more than M digits, so p ≤ bits(4M + 4). By the sheet an addition costs at most 5M + 3 + 4·bits(4M + 4) work, and the comparison no more than that. With the 16 for the rest:

- work ≤ 16 + 3·(5M + 3 + 4·bits(4M + 4)),
- construction ≤ (b + 1) + (b + 2) + 2 = 2b + 5.

For b = 3 this is **160 / 11**, for b = 7 it is 232 / 19. The comparison alone costs at most 4M + 4 + 4·bits(4M + 4); using that gives 156 for b = 3. Smaller bounds are possible.

| Input | Allowances | Answer | Paid |
|---|---:|---|---:|
| [⟨6,2⟩](starts/e09-6-2.json) | 160 / 11 | `truth.1(⟨⟩)` | 114 / 8 |
| [⟨7,2⟩](starts/e09-7-2.json) | 160 / 11 | `truth.0(⟨⟩)` | 114 / 8 |
| [⟨7,7⟩](starts/e09-7-7.json) | 160 / 11 | `truth.0(⟨⟩)` | 128 / 11 |
| [⟨64,86⟩](starts/e09-64-86.json) | 232 / 19 | `truth.0(⟨⟩)` | 188 / 19 |

Four runs show four inputs. The bound covers every input of the kind, because the program does the same number of steps for each, and each price was taken for the greatest number of digits.

## 10. A checker of your own

One example: the input is ⟨t, n⟩, a tuple of whole numbers and a number, and the claim is that n is the total of t. Two `let` name t and n, `walk` from exercise 4 adds the fields, and the program compares.

| Input | Ending | Paid |
|---|---|---:|
| [⟨⟨2,5,2⟩,9⟩](starts/e10-0.json) | `truth.1(⟨⟩)` | 377 / 32 |
| [⟨⟨2,5,2⟩,8⟩](starts/e10-1.json) | `truth.0(⟨⟩)` | 377 / 32 |
| [⟨⟨⟩,1⟩](starts/e10-2.json) | `truth.0(⟨⟩)` | 69 / 5 |
| [⟨⟨⟩,0⟩](starts/e10-3.json) | `truth.1(⟨⟩)` | 69 / 5 |
| [⟨⟨2,5,2⟩,9⟩ with 376 / 32](starts/e10-stop.json) | work ran out | 376 / 32 |

**Why a yes is right.** `walk(t, i)` gives the sum of the fields from i on. That is true at the end, where it gives 0. If it is true for i + 1, it is true for i, since field i is added. So `walk(t, 0)` is the total, and a yes means that n equals it. The loop ends because i grows up to the length.

**What a no means.** Here there is no separate certificate: the claim itself is computed. So `truth.0(⟨⟩)` does say that n is not the total. In exercise 7 it says less. After a stop you know nothing, even though only the read of the answer was missing here.

**Price.** 16 / 0 + B(0) + compare(total, n), with B from exercise 4. A bound for j fields, where the fields and n have at most b digits: let M = b + bits(j) and U = 5M + 3 + 4·bits(4M + 4). Then work ≤ 20 + M + 2U + j·(11 + 2M + 3U), and construction ≤ j·(3M + 2) + M + 4. For j = 3 and b = 4 this gives 678 / 70. It holds because every sum and position has at most M digits.
