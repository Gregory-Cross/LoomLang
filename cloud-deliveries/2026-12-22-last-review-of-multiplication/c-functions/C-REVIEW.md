# Review of `a4_nat.c` and `a4_nat.h`

Read completely: `a4_nat.c` (SHA-256 `a98ff4eb…`, in full in RESULTS.txt) and `a4_nat.h` (`761dc8d4…`), with `m1_nat.c`, `m1_nat.h`, `a1_nat.c`, `a1_order.h` and the callers in `a1_runtime.c`. The expected answers were written from tables E4-b and the header's list of limits. The author's checks were opened only after my first complete run, and only to search `driver.c` for shifts. No finding rests on them.

**Verdict.** INFERENCE · No wrong price, width, number or range was found for operands and quotes that keep the stated preconditions. The limits in `a4_nat.h` are the real ones, for `size_t` of 64 and of 32 digits. There is one defect in the C, which needs a caller's fault to show (finding 1). In two places the text and the C do not say the same (findings 2 and 3). Four remarks follow.

## Findings

### 1. DEFECT · A shift that does not belong to `x` is answered *true* with a wrong number, or reads outside `x`

`a4_nat.c:215–227` (`nat_shl`) and `230–242` (`nat_shr`).

SOURCE · `a4_nat.h:62`: "false: a fault of the caller, and the destination is not a result: it has not the words of the result, or see below."

INFERENCE · Both functions hold only the destination against `shift->width`. Neither holds the shift against `x`. Multiplication, division and the bitwise emission do measure their operands.

| Call | Answer | Right |
|---|---|---|
| `nat_shl` or `nat_shr`, x = 2^32+9, shift {width 4, amount 0}, one word reserved | *true*, number 9, range 0..3 | *false*: the result has two words |
| `nat_shl` or `nat_shr`, x = 5, shift {1, 0} | *true*, number 5, range 0..0, though three digits were used | *false* |
| `nat_shr`, x of two words, shift {1, 64} | reads `limbs[2]`, outside the block (address checker) | *false* |

This cannot happen if the caller passes on the unchanged answer of the size pass for the same `x`. The hole is in the refusal that the header promises, not in the arithmetic.

PROPOSED · old, line 215:

    bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {
        if (z->count!=(shift->width-1)/32+1) return false;

new:

    bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {
        size_t a;
        if (m1_nat_width(x,&a) || shift->zero!=m1_nat_zero(x) || shift->width!=(shift->zero ? 1 : a+shift->amount)) return false;
        if (z->count!=(shift->width-1)/32+1) return false;

old, line 230:

    bool nat_shr(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {
        if (z->count!=(shift->width-1)/32+1) return false;

new:

    bool nat_shr(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx) {
        size_t a;
        if (m1_nat_width(x,&a) || (shift->zero ? shift->width!=1 : shift->amount>=a || shift->width!=a-shift->amount)) return false;
        if (z->count!=(shift->width-1)/32+1) return false;

Lines 224 and 239 (`if (z->count>1 && !z->limbs[z->count-1]) return false;`) can then go. Tested with `fix.py`: no difference in 1,881,835 cases, and every call of the table is refused.

### 2. TEXT AND C DIFFER · The emission of a product with a zero factor. A third remedy is better than A and B

`EDITION.md:113`; `a4_nat.c:152–153`; `a4_nat.h:25`. Smallest input: 0 · 2^32, widths 1 and 33. The range says 0..32 of operand 2. The C reads word 0 only. Up to width 32 one word holds the whole range and nothing shows.

INFERENCE · This is the only place in `a4_nat.c` where a word of a range is not read.

**C, recommended: the ranges are those of the columns that are written, 0 to c−1, as in the bitwise rows.** For xy > 0, c ≥ a+b−1 ≥ max(a,b), so min(a,c) = a and min(b,c) = b: nothing changes. For a zero factor c = 1, and both ranges are 0..0. That is what `nat_mul` reads now.

PROPOSED · `EDITION.md:113`, old:

    | `add.natural`, `sub.natural`, `mul.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | the same |

new:

    | `add.natural`, `sub.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | the same |
    | `mul.natural` | operand 1, 0 to a−1, `column`; operand 2, 0 to b−1, `column` | operand 1, 0 to min(a,c)−1, `column`; operand 2, 0 to min(b,c)−1, `column`. That is the whole width unless a factor is 0 |

`EDITION.md:109`, old: "in the rows of `and`, `or`, `xor` c is the construction". New: "in the rows of `mul`, `and`, `or`, `xor` c is the construction".

Elsewhere:
- `a4_nat.c:152–153`: `a-1` becomes `zero ? 0 : a-1`, and `b-1` becomes `zero ? 0 : b-1`. The last sentence of the comment at 142–144 goes.
- `a4_nat.h:25`, new: "MUL size (1,0,a-1,COLUMN) (2,0,b-1,COLUMN); emission the same, but (1,0,0,COLUMN) (2,0,0,COLUMN) if a factor is 0".
- `cases/rows.py`, function `ranges`: the same formula. Of the delivered records of `mul`, only `mul-0-5-F` (two files) changes: operand 2 from 0..2 to 0..0. Of all 534 digests in `checks.json`, whole programs included, four change: `mul-0-5-F` and `mul-5-0-F`, both observers (computed by the main reviewer).

| | A: no range for a zero factor | B: keep the text | C: columns 0..c−1 |
|---|---|---|---|
| What the record says | nothing is read, but `nat_mul` reads word 0 of both | a scan that the C does not make | what the C reads |
| Rule for a checker | a special case | the simplest | one formula, already used for three rows |
| Size of the record | two items fewer | unchanged | two items, shorter numbers |
| Work in C | must skip column 0 | unchanged, or ⌈b/32⌉ words read for nothing | unchanged |
| Price | unchanged | unchanged | unchanged: γ reserves two whole scans, and a reserved step may stay undone, as in a division with q = 0 |

SOURCE · `MUL.md`: "one counting implementation scans binary product columns … Only the second scan fills the staged result". `BITWISE.md`: "Emission processes columns i=0,…,c−1 in increasing order". INFERENCE · `MUL.md` does not say that the second scan ends at column c−1. So C needs that sentence in the edition, or on the page. This is a small change of the reference schedule, so it needs the decision that such changes need. With exactness put before the optimizer's freedom, C is better than B. A does not fit the C as it is.

### 3. TEXT · The permission sentence is still needed, for subtraction, and it contradicts itself

`EDITION.md:123`, old:

> An image may read whole words. It must not take a digit outside the ranges, but it may do without some of them, for example when one factor is zero.

**(a) A subtraction that gives 0 reads less than its range too.** INFERENCE · `a1_nat.c`, `nat_sub_floor` leaves right after `nat_compare` if x ≤ y. That reads from the top word to the first difference, and nothing if the word counts differ. Smallest input: 0 − 2^32. Shown with 5 − 2^32 and the operands' words missing (`demo_sub.c`). So a rule for `mul` alone, A or C, does not make the sentence superfluous.

**(b)** A whole word at the edge of a range holds digits outside it. So the first half of the sentence forbids what the sentence before it allows.

**(c) The answer of `nat_bits` does depend on such digits.** INFERENCE · After the size pass, change a digit at place c or above in the top word of the result, and the function says *false* (`a4_nat.c:183`). Smallest: `and` of 2 and 4 has c = 1; with 2 and 6 in the emission it refuses. `xor` of 4 and 4 has c = 1; with 6 and 4 it refuses. No *number* or *width* ever changed: 339,310 digits flipped in emissions, 716,510 in size passes. The check is useful and should stay. With unchanged operands it never refuses.

PROPOSED · new:

> An image may read whole words. Each word that it reads holds a digit of a range of the same pass, and the width and the number that it gives do not depend on digits of that word outside the ranges. It may do without some digits of a range, for example when a difference is 0.

If remedy C is not taken, add "or when a factor is 0".

## Remarks (no error)

**R1. A header that is read from a word.** `a4_nat.c:148, 181, 349`: in the emissions `m1_nat_width` takes the top word of each operand, and the hook does not see it. For `xor` of 2^32 with itself (c = 1, ranges 0..0) that word holds no digit of a range. SOURCE · The comment at 12–13 admits it: "These are no reads of a pass." But `a4_nat.h:23` says without exception: "No word is taken that has no digit in a range of the same pass." PROPOSED · Add there: "The width and the zero mark are worked out from the count and the top word. That is a read of the header, not of a pass." Or give the emissions the widths that the runtime already keeps in its blocks.

**R2. Writing a long number costs far more than was paid.** `m1_nat_decimal` (`m1_nat.c:93–118`) divides by 10 once for each decimal digit, so its cost grows with c². Measured, gcc -O2:

| 1 shifted left by | w | shift | decimal |
|---:|---:|---:|---:|
| 131,072 | 524,406 | below 0.0001 s | 0.28 s |
| 524,288 | 2,097,282 | below 0.0001 s | 4.2 s |

INFERENCE · Four times as long for each doubling. A shift by 2^28, w about 2^30, would take some 13 days. An addition makes a number longer by one digit at most; `mul` and `shl` make long ones at once. PROPOSED · Divide by 10^9 (at most nine times faster), and let the build name a limit for a number that it writes, as E4-e asks. A record has no price, so this is no wrong payment.

**R3. `zero` with b ≥ 2.** `a4_price(A4_DIVMOD,5,2,true,…)` quotes the row `divmod.zero`. SOURCE · E4-b: "b ≥ 2 means positive. At b = 1 the zero mark decides." A caller with a wrong mark gets a wrong price in silence. PROPOSED · `a4_nat.c:63`, old `if (zero) {`, new `if (zero && b==1) {`. NOT RUN.

**R4. Small things.**
- `a4_nat.c:323`: `width(g)` narrows `uint64_t` to `size_t`, one -Wconversion warning at 32 digits. The value is safe. New: `width((uint32_t)g)`.
- `a4_quote.lo` and `.hi` are 0 in the rows with a known c. `a1_runtime.c:1212` adds `q.hi` to the paid construction. The caller for E4 must take `c` in those rows.
- `nat_size_divmod` divides by 0 for the divisor 0 and wraps for a < b. It cannot refuse. The header's "For the row A4_FUNDED only" covers this.
- For the far row `nat_size_shr` gives `amount` 0, which is not the amount. Nobody uses it.
- An operand whose top word is zero breaks line 295 (a shift by 32 or more, which C does not define). The invariant at lines 3–6 excludes it, and every producer keeps it.

## Limits, at the last accepted value and beside it

INFERENCE · Read, and tested for D = 64 and 32, with M = 2^D−1:

| Operation | Last accepted | First refused | Found |
|---|---|---|---|
| all | m = M/64 | M/64+1 | right. `shl` is certified before this guard, as the header says |
| `mul` | ab ≤ M/4 | the next product | right; the double floor `SIZE_MAX/4/b` loses nothing |
| `divmod` | (a−b+1)(b+1) ≤ M/8 | the next | right |
| `shl` | b = D−2 | D−1 | right and sharp: at D−1 already 2^(b+1)+3a+2b−1 > M |
| certificate | b = grant+1 is not certified | grant+2 is certified | right |
| `shr` | b = bits(a) is near | bits(a)+1 is far | right |

- **Prices.** I recomputed the six sums of the comment at 23–40, and all are right. Every accepted price was compared with the exact integer. None wraps.
- **Shifts by the word size.** None. `pair>>(32-s)` and `pair>>(32-k)` shift 64 digits by 1..32. `amount_of` shifts twice by 16.
- **Windows.** The code has no `long`. clang, told that target (`long` 32 digits, `size_t` 64), gives no warning. NOT RUN there.
- **Overlap.** Words are only read as `uint32_t`. x and y may be one object (2,561 cases). Destination and scratch must be apart from the operands, as stated.
- **Scratch.** N words are enough: the address checker watched blocks of exactly N words.
- **Division.** I followed the proof at 244–273, with its one test of the estimate and one addition back. The bound carry ≤ B−1 needs the cap at t = e. Without the cap the result is wrong (planted faults, below).

## Digits read

INFERENCE · For every value case, the words taken through `word()` were compared with the words of the ranges. In `a4_nat.c` no other line takes a word of an operand directly.

| Function | Word outside the ranges | Word of a range not read |
|---|---|---|
| all four size passes, also with a one-word divisor, q = 0, unequal widths, or a scan that ends early | none | none |
| `nat_divmod`, `nat_bits`, `nat_shl` (nothing for x = 0), `nat_shr` (nothing for y ≥ a) | none, but see R1 | none |
| `nat_mul` | none | only with a zero factor |
| `nat_sub_floor` (`a1_nat.c`) | none | yes, if the difference is 0 |
| `compare` (`a1_order.h`), read but NOT RUN | none: the widths come first | none |

## Machine work against the price

INFERENCE · In words, with n_x = ⌈a/32⌉ and n_y = ⌈b/32⌉. Reserving a result clears ⌈c/32⌉ words, and c ≤ R ≤ w.

| Function | Machine | Price | More than paid? |
|---|---|---|---|
| `a4_price` | constant, a few hundred steps | – | no |
| `mul`, each pass | n_x·n_y + n_x + n_y | 2ab + … | no |
| `divmod.funded`, each pass | (n_x−n_y+1)·n_y + n_x | 6KB + … | no |
| `divmod.short` | n_x, whatever b is | 4a + b + … | no |
| `shl` | ⌈c/32⌉ | 2^(b+1) + … | no. 0 shifted by 2^61 writes one word, and no long block is asked for |
| `shr` | ⌈c/32⌉ | 2R + … | no |
| `and`, `or`, `xor` | at most ⌈m/32⌉ in each pass | 2m + … | no |
| `m1_nat_decimal` | grows with c² | none | **yes**, R2 |

## What was tested

INFERENCE · `RESULTS.txt`, from `run.sh`:

| Build | Cases | Differences |
|---|---:|---:|
| gcc -O1, address and undefined, 64 | 1,881,835 | 0 |
| clang -O2, undefined, 64 | 1,881,835 | 0 |
| gcc -O3, 64 | 1,881,835 | 0 |
| gcc -m32 -O2, no C library, 32 | 825,368 | 0 |
| clang -m32 -O2, undefined, 32 | 825,368 | 0 |

- **Prices** (at 64 about 1.7 million): all widths 0..139 squared, for `shl` with up to seven grants; all pairs of widths within 3 of each power of two and each limit; products beside M/4 and M/8.
- **Values** (at 64 about 160,000): all pairs below 100; patterns at the widths 1, 2, 31–33, 63–65, 95–97, 127–129; shifts beside word edges and beside the width; random ones up to 9,000 digits. For division also sparse words, the edges yq−1, yq, yq+1 and yq+y−1, and remainders whose top word equals the divisor's.
- **Rare lines**, counted by gcov: 287,442 long division steps, 14,522 of them with the addition back. Every limit was reached.
- **Misuse:** 20 calls. 16 are refused without a range, 3 show finding 1, one shows R3.
- **NOT RUN:** the pinned Windows compiler, any compiled Loom program, clang's address checker, long division and products above 9,000 digits, a failed reservation. The runs had no memory cap by `ulimit`: the address checker cannot start under one.

## Planted faults

INFERENCE · 30 planted, 30 noticed, each named in `RESULTS.txt`: 10 in prices and limits, 3 in `mul`, 3 in the bitwise functions, 5 in the shifts, 9 in the division.

**The first round missed one:** the cap of the estimate at t = e removed. No input made the carry pass 32 digits. I added the family "the remainder's top word equals the divisor's", and now it is noticed. The delivered code passes that family.

Two were noticed without a compared answer. `shr` with ≤ for < was stopped by the address checker. `shl` without its zero test gave an output too large to hold, so I also ran one small case by hand: 0 shifted by 1 then has width 2 instead of 1.

## Run again

    ./run.sh SOURCES M1 > RESULTS.txt

SOURCES holds `a4_nat.c` and `a4_nat.h`; M1 is `compiler/m2/runtime`. It takes about six minutes, one process at a time, and leaves no binary.
