# Review of result 0332: integers and fractions with shape guards, product along the smaller factor

**Verdict: PASS WITH NITS.**

Nits (each reproduced by me):
1. Nothing says how another program calls the libraries, and joining the two loses guards silently. REPORT.md:17 and PROOFS.md:13 and 19 call the helpers private, but no file lists the public functions or says what a caller must copy. 22 definition names occur in both graphs. Ten have other content: fromnat, neg, size, add, sub, cmp, mul, div, check, main. In fraction-F.json these are the unguarded versions. On the reference evaluator its mul(zrow.0(0), zrow.0(⟨⟩)) gives zrow.0(0), a plausible zero, where integer-F.json refuses (use.txt).
2. Some guards could be deleted without any delivered input noticing by its answer (table below). Four need a further input. Three can never matter for the answer.
3. REPORT.md:13 says that the unreachable helper sign was removed. Eight unreachable definitions remain in fraction-F.json: divpp, divpn, divnp, divnn, div, checkpos, checkneg, check. The declaration zsign is unused too.
4. The price of a product is not the same in both orders when one factor is 0 and the other positive: mul(9,0) costs (250,20), mul(0,9) costs (223,18). REPORT.md §3 claims equality only for its example, so nothing there is false, but it should be said.
5. REPORT.md:63 lists the old n where repeated reduction was cheaper as 19, 20, 24, 28, 32, 40. Its own table also has n=13 (133828 against 135759).

0332.patch (PROPOSED) adds a section on use to REPLAY.md and corrects REPORT.md for 1, 3, 4, 5. If it is applied, the two files no longer match OUTPUT_BINDINGS.json, which has to be extended then.

## Is it right?
Yes, within the bounds below. INFERENCE, measured:
- **Wrong shapes.** All 24 public functions, 51 argument places, at least 11 wrong shapes at each: 840 wrong calls through the command and the same 840 by a direct call from a foreign entry, 195 wrong envelopes, 87 foreign commands. Every one gives the documented refusal. All were run on the reference evaluator (2010 runs with the right calls), where value, work, construction and number of events agree with my evaluator every time. No false value and no stop.
- The six shape tests were tried on all 4348 values of a finite set (all nestings to depth two over 0, 1, 2 and the empty tuple): 0 wrong.
- **Odd values that are accepted, all rightly:** zrow.1(0) is -1, not a second zero; q_read takes unreduced pairs; check(a,0,0,a) takes a negative remainder. No wrong shape is accepted. In the checks an unreduced c passes the shape test and then always fails, since no certificate exists. A check answers 0 both for a wrong shape and for a false claim, so a caller can't tell them apart. q_gcdpublic answers with a bare natural but refuses with qout.2.
- A command number out of range or an undeclared choice is refused before entry, with a report and no value.
- **Right calls** against Python integers and fractions: 14,374 for integers and 10,859 for fractions, 0 wrong. They hold complete small boxes (signs, zeros, equal factors, zero divisor) and random values to 200 bits. 162 more on the reference: 0 differences in value or price.
- **Six prices by hand** (HAND-PRICES.md, written before the calls were run): all equal to the reference, in work and construction. With one unit less of either the run stops on that axis.

| call | W, C | goes through |
|---|---|---|
| size(truth.1(⟨⟩)) | 36, 4 | guard, refusal |
| mul with one factor | 60, 7 | envelope, refusal |
| mul(-1,5) | 596, 50 | envelope, two guards, ladder |
| 1/0 + 1/1 | 380, 30 | envelope, fraction guard, qout.1 |
| mul(9,0); mul(0,9) | 250, 20; 223, 18 | zero tests in both orders |
| check(-1,0,0,-1) | 406, 29 | envelope of four, four guards, ordered rules |

## The product along the smaller factor
Proof of the ladder in EXPECTED.md: ladder(n,s,w) = ⟨w·floor(n/s), n mod s⟩ for s ≥ 1. With s = 0 it never ends; the callers exclude that. So the product is max·min. For different positive factors both orders do the same tests on the same widths and then the same ladder, hence equal prices.
Checked: ladder 6724 cases; natural products 9817 ordered pairs (all of 0..96 squared, random to 600 bits, powers of two and their neighbours); signed products 1141 pairs. 0 wrong. The price differs between the orders only for zero with a positive factor.
The zero tests in the product are not needed for the value, only for the price: ladder(0,1,b) gives 0 as well.

The author's price claims, recomputed by my evaluator:
- 3·2^127 and 2^127·3: (4011,565) both, also on the reference; before (139537,17552) and (3521,549).
- 1559 of the 8128 pairs a<b≤128 do not improve on both axes: right. In 1080 of them neither axis improves. If 2a ≤ b the count falls to 59 of 4096, if 4a ≤ b to 1 of 2016 (INFERENCE, this box only).
- For a ≥ b the new product costs exactly one comparison more: all 8256 pairs.
- The harmonic table: all 25 rows right in all four columns, two rows also on the reference. Final-only takes less work for every n from 1 to 40, not only at the sampled ones, and less construction from n=2.
- All 1901 older rows in every variant (6973 prices): 0 differences. So are the sums for guards at the entry against guards everywhere, the counts of division against its check, the family a=b (gain from width 4 on) and the common-factor rows.

## Which guards do the delivered inputs notice?
I took out each of 83 tests in turn. By the answer alone 76 are noticed. The exact price notices each of the 74 guards taken out as a whole branch (price_notice.py; the nine changed rule answers were not tried for price).

| Test | Noticed? | What to do |
|---|---|---|
| q_checkadd: b reduced | no | add ⟨1/2, ⟨2,6⟩, 5/6, -1, 1⟩ |
| q_checkadd: c a pair | no | add ⟨1/2, 1/3, ⟨5,6,1⟩, -1, 1⟩ |
| q_checkadd: u a signed row | no | add ⟨1/2, -1/2, 0/1, zrow.1(⟨⟩), 1⟩ |
| q_checkmul: c a pair | no | add ⟨1/2, 1/3, ⟨1,6,1⟩, 1, 0⟩ |
| v a signed row, both checks | no | nothing: no input can show it |
| z_isint, last rule (not a row at all) | no | nothing: every function that follows refuses it as well |

With the first four tests removed the reference answers 1 to these inputs, an accepted false check. The whole library answers 0. They are in further.py with seven others.
The test of v: the denominator of c is positive there, so v is always multiplied and a wrong v always spoils the sum (4680 odd calls for each check, 0 other answers). The last rule: 4992 odd calls, 0 other answers.
In q_checkadd the unreduced a is noticed by one row of the second reader only, the certificate test by eight older rows only.
PROPOSED: q_solve tests its own solution at the end. By the algebra that refusal can't be reached. It costs about four tenths of the work: (28938,2427) with, (16934,1394) without, for the system 1..6.

## Can we use it, and for what?
Yes: as source libraries of exact integers and fractions in edition 3. Direct calls of the public functions from a foreign entry work and stay guarded. E3 has no import, so a caller copies the function, all definitions it calls, the declarations zrow/2 and qout/4 and the pool constants; mul alone needs six further definitions and only zrow/2 (tried on the reference). Nothing in the language protects the helpers: q_quot(3,0), called directly, uses up any grant.
Guards cost much for small numbers: add(2,3) takes (223,19) through the command, (51,5) without guards.
First to correct: rename the ten names before both libraries go into one program, and say how to call them.

## What was done, and what fails when it should
- Planted price faults (get, compare) are seen in 131 and 162 of 162 calls. A wrong oracle for division gives 162 mismatches, a wrong harmonic value 1. A ladder with < for ≤ gives 320 wrong ladders and 8304 wrong products. The product without the swap keeps its values and loses the equal prices. The libraries before the guards fail my list at all 17 integer places, and in the envelopes of all 15 functions with several arguments and of fromnat.
- The author's 4943 recorded observations equal the predictions; those 4918 rows for the recommended libraries give the same value, W, C and events in my evaluator. 84 bound files have the stated hashes. The 1000 distinct commands in each of the four banks are distinct.

NOT RUN: the author's scripts, so not the rebuilding of the two graphs from library.py; the author's start documents byte by byte; linked-exact; compiled programs; Windows; the reader's scripts (his 558 rows were read and give the same values).

Files: loom.py (evaluator; built on that of an earlier review, rules added), oracle.py, shapes.py, guards.py, calls.py, hand.py, ladder.py, claims.py, without.py, price_notice.py, further.py, use.py and their .txt outputs. Environment variables are named in loom.py; LOOM_DATA is the folder of the opened archives.
