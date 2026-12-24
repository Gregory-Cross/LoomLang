# 3 · Other ways to price a division

γ alone, INFERENCE, worked out from the formulas:

| a, b | draft | reader's 1 | **ours** | sign and quotient together | first round in the load | ours with change 2 | check n = dq+r | words of 32, one step each |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8, 4 | 181 | 91 | **81** | 71 | 61 | 51 | 76 | 13 |
| 64, 2 | 1,273 | 523 | **517** | 391 | 385 | 325 | 512 | 17 |
| 100, 100 | 1,013 | 811 | **609** | 607 | 405 | 407 | 604 | 31 |
| 200, 100 | 61,813 | 21,211 | **21,009** | 20,807 | 20,605 | 10,707 | 21,004 | 61 |
| 2048, 1024 | 6,309,901 | 2,109,451 | **2,107,401** | 2,105,351 | 2,103,301 | 1,055,751 | 2,107,396 | 2,311 |

**The reader's claim holds:** the draft's division costs 2.9 to 3.0 times its check for long quotients. The check is counted as the draft counts: 2(Kb + K+b) for d·q and 2(a+1) for the sum. **Ours is always the check plus 5:** 2(b+1) + 2K(b+2) + 2b + 3 − 2Kb − 2K − 2b − 2a − 2 = 2K+2b+3−2a = 5, since K+b = a+1. That is a good place to stop, and easy to remember: *finding quotient and remainder costs what multiplying back and adding costs.*

## Better counts, and why not

1. **Sign and quotient digit in one action** (the top place of the sweep also forms the quotient's cell): 2B(K+1)+2b+3. Allowed by the unit. It saves 2K, so 1 part in B+1. But one step then does two things, and the proof has to follow both. For a divisor of 1 or 2 digits it saves a quarter to a third. **No:** small gain, less plain.
2. **The first round in the load** (load n's top b digits and subtract d in the same sweep), with 1: 2KB+2b+3. The least I found with one digit of the quotient a sweep. The dividend is then read partly upwards and partly downwards, so the record needs two ranges for it. It helps where K is small, so in a gcd. **No**, for the same reason, but it is the honest candidate if somebody wants the last tenth.
3. **Two quotient digits in a sweep** (digits −2 to 2). About half of ours for large b. It must look at several top digits of both numbers to choose, and turn signed digits into plain ones at the end. **No:** not simple, and nobody could check it by hand.
4. **Fast methods** (division by a product with an approximate inverse). Less for thousands of digits, more below. `mul` is priced by the school method; division should stand beside it. **No.**
5. **The price of the check.** The page would say: "γ is what multiplying dq and adding r would cost". The machine would have to get q and r from nowhere. The owner decided the exact count of a schedule, and a check is no schedule that finds the answer. It gains 5 steps. **No.**
6. **Words of 32 or 64 digits.** The page would say: "A = ⌈a/32⌉ words, one step multiplies two words". The figure in the table comes from calling one word step 1. But that step treats 32·32 pairs of digits. If it is counted in digits, the price is about that of `mul` again, and it jumps at every multiple of 32: 33 digits cost what 64 cost. The unit "binary digit" is decided, and one edition would have two units. **No.** A build may divide by words all the same.
7. **A price by what happens** (only the subtractions carried out). The price must be known from the widths before any digit is read. **Not allowed.**
8. **Keep the draft and lower it to the steps carried out.** Not known beforehand either, and with ours the question goes away: nothing is skipped.

INFERENCE. None of this shows that ours is the least possible. It shows that every better one I found is less simple.
