# Independent simulated reader: Add and Get (card 0390)

SOURCE: Read the card and only the bound E3 EDITION.md (verified SHA-256
877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564).
No delivery, code or other writer output read. Internal simulated reader, not
an external human. Parent supplied the 0389 convention in one sentence:
one bounded grouped digit column action (operand reads, bit op and carry or
borrow) is one unit; coordinate/control and output reservation are separately
accounted. Individual raw reads are distinct. No execution or finite census
here (NOT RUN); the following are hand inequalities and separating cases.

## Add

SOURCE E3-b: a,b positive widths, m=max(a,b), R=m+1, p=bits(2(a+b+2)).
W=a+b+3R+4p, C=bits(x+y). Work is checked before sizing, sizing before
construction hold, then stage. The work-short case must not read a digit.
With construction-short, width is exact after the read-only measurement, but
no debit commits.

INFERENCE (conditional grouped schedule): At the quote inspect the two
width headers and use the a+b allowance for width/header and control work.
Pay no operand-payload read there. Reserve 4p for coordinate setup/control
as named by E3 (the text does not itself prove any implementation's bit
cost for this). Under WorkHold, run R grouped full-adder columns,
zero extending each operand; carry is one bit. Track the last nonzero bit
index (width 1 if no nonzero), with no result value formed. Let c be that
width. Once C fits, stage by replaying R grouped full-adder columns
and emitting only c bits; allow a separate c units for output
reservation/writing. Carry-out from column m−1 is emitted at column m,
whose input bits are both zero; after this column carry is zero. Bound
x+y < 2^(m+1), so c≤R. Thus (a+b)+4p+R+R+c ≤ W and C=c exactly.
There is no pair of positive widths and operands exceeding W under this
schedule. For two maximum-width operands, x=y=2^m−1, c=R (for m≥1),
so that envelope is attained. For x=y=0, c=1, R=2, slack is one.

OPEN: This proof uses a bounded column iterator, zero-padding checks,
last-nonzero tracking, and byte-backed output index under the grouped/control
allowances. E3 does not give an independent cost theorem for these helpers.
If an arbitrary-precision coordinate increment or comparison must be paid
bitwise on every column, 4p alone does not prove that repeated cost fits.
Even counting two separate raw digit reads instead of one grouped full
adder transition changes the accounting. For example with x=y=3 (a=b=2,
R=3), the two complete walks read four actual digits each, not three
grouped column actions each. Counting every read, each of six full-adder
actions, and three output writes gives 17 versus 13 for
a+b+3R (before 4p). This is not a violation of E3's grouped schedule,
and not a physical-time comparison; it shows that one must not silently
replace the unit. E3 does not require this separate raw schedule.
Likewise no claim that storage, intern lookup, arbitrary-precision quote,
transport, Commit or all cleanup fit this finite digit budget physically.

## Get

SOURCE E3-b: for a tuple t with j fields and natural i of width b,
both inside and outside use W=b+2, C=0. Fund that common quote before
deciding the position. At j=0 or b>bits(j) skip index payload. Otherwise
test under hold, reading a slot only on an inside hit. Wrong-kind selects
none without position testing and has h(t)+h(i)+1.

A conditional grouped schedule:
1. one combined header/route action reads tuple arity, index kind and width;
   if j=0 or width too large, record skip.
2. for each of b low-first digits, take one grouped digit+index action
   (obtain digit, update bounded index / comparison state). A comparison to
   the arity may be integrated with the scan. This assumes a header giving
   arity J whose coordinate/power-of-two comparisons are bounded grouped
   actions, not charged separately as arbitrary-precision arithmetic.
3. one grouped selection action: inside read the slot and retain the
   existing reference; outside retain none. No logical construction.
This uses <= b+2. When skipped, it uses only 2; no payload or slot.
When i≥j but not skipped, it scans ≤b and emits none. Thus no violation for
any width under these precise assumptions; if the index has unbounded
numeric width and tuple indexing is not unit-cost, the claim is conditional.

IMPORTANT SEPARATING CASE, stricter separately-counted header convention:
If tuple header discovery and index header discovery each cost one unit,
with each digit action and slot selection separate, the all-inside path
costs 2+b+1 = b+3, exceeding b+2. Smallest j=1, i=0 (b=1):
read tuple header (1), read natural header (1), read its one digit and
determine position (1), read slot 0 and retain (1). Schedule cost 4, quote 3.
This remains if using the same grouped digit transition as above, since
the extra action is the header. A confirmed underprice requires a rule
that these are independently charged actions, rather than allowing the
two header/route actions to be one or counting one in setup/control.
This is a real difference in the cost model, not a raw wall-time allegation.

For a nonzero boundary control j=2, i=1 (b=1): same 4 vs 3 under separate
headers, while j=0,i=0 skips payload and costs at most 3 (fits). For
j=1,i=2 (b=2>bits(j)), skip payload, retain none; <=3 against quote 4.
Wrong-kind uses no digit or slot scan and h(t),h(i)≥1, so two individual
header actions plus one selection fit exactly or slack. It is the funded
inside route with both headers and slot that separates these models.
An outside route requiring the scan and charging none retention as a
separate action also exceeds by one under separate headers, e.g. j=1,
i=1; no slot is read.

INFERENCE: With the explicitly grouped two-header convention, both rows
have schedules within their quotes; the independent review finds no
unconditional numerical underprice. But Get's unit definition is pivotal:
specify exactly which header action(s) and coordinate/index primitives are
covered before declaring a proved universal computational cost bound.
The quote can be frozen as a reference debit while its physical-work
interpretation remains open, not frozen as a proved operation count.
