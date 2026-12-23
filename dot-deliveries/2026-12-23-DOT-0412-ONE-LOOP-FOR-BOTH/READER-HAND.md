# Independent hand derivation, card 0412

Read only `DEFINITION.md` and `PRICES.md` from `q0412/delivery`. These are proposed semantics, not established E3 rows. No model or tests consulted or executed.

## Scope and assumptions

I take W=8,C=4 at the admitted loop boundary after obtaining `n`; exclude any top-entry and count-operand charges, as PRICES explicitly excludes these from its totals. I assume evaluating the body variable `i` returns the existing index reference without a further charged event. The supplied pages do not quote ordinary variable lookup; if it is charged, add its exact debit before append/fill and re-evaluate each cutoff. I use canonical natural width bits(0)=bits(1)=1, bits(2)=2, hence h(0)=h(1)=1. The pages do not explicitly define zero's width, so the convention is an assumption, not a derivation. No host interruption, marker, or live limit beyond stated W/C. This is the row-only loop `main(n)=for i<n do i yield row`, with natural n and no seed.

## n=2, grant (8,4)

**I:** initial balance (8,4). Each row in this table is an attempted event, and cumulative debit counts commits only. Body return (existing ref) and final structural control are not additional events under assumptions.

| Event | Quote W,C | Outcome | Cumulative W,C | Remaining W,C | Private row state |
|---|---:|---|---:|---:|---|
| header | 1,1 | Commit | 1,1 | 7,3 | new row ID, header, no slots |
| turn i=0 | 2,1 | Commit | 3,2 | 5,2 | no slots; fresh index 0 |
| append 0 | 2,1 | Commit | 5,3 | 3,1 | one filled slot, ref to 0 |
| turn i=1 | 2,1 | Commit | 7,4 | 1,0 | one filled slot; fresh index 1 |
| append 1 | 2,1 | W refusal | 7,4 | 1,0 | no second slot, held body result 1 |

Both axes would fall short by 1, but W is checked first; the pages establish first refusal W, not whether a public deficit report includes the unexamined C-axis. Four commits. No result/partial row, no refund; clean up private row, filled slot/reference, pending body/index ownership and unpublished header once. A failed append cannot publish or debit a second slot.

**U:** initial balance (8,4).

| Event | Quote W,C | Outcome | Cumulative W,C | Remaining W,C | Private row state |
|---|---:|---|---:|---:|---|
| count.read n=2 | 3,0 | Commit | 3,0 | 5,4 | exact n recorded; no row yet |
| reserve | 3,3 | Commit | 6,3 | 2,1 | new row ID, two unfilled slots |
| turn i=0 | 2,1 | Commit | 8,4 | 0,0 | two unfilled slots; fresh index 0 |
| fill 0 | 1,0 | W refusal | 8,4 | 0,0 | no filled slots, held body result 0 |

Three commits. W shortfall 1, C sufficient for fill. No i=1 turn reached. Clean up both reserved slots/header and pending body/index ownership once; paid reserve cannot be refunded merely because slots were unfilled. Never expose an unfilled slot or the row ID as a returned row.

These are genuinely different stopped records; at equal grants I reaches second append and has one filled private slot; U reaches first fill and has none. Ordinary public result is stop in both, but paid debit/first unpaid occurrence differ.

## Success and additional cutoff

I full events: header (1,1), turn0 (2,1), append0 (2,1), turn1 (2,1), append1 (2,1). Total (9,5), five commits. U full: read (3,0), reserve (3,3), turn0 (2,1), fill0 (1,0), turn1 (2,1), fill1 (1,0); total (12,5), six commits. At grant (9,5), I structurally publishes [0,1] at zero balance; U commits count.read, reserve, turn0, fill0 at cumulative (9,4), then refuses turn1 (2,1), remaining (0,1). At (12,5), both succeed but I ends (3,0) and U (0,0); index identity distinct per paid turn and new row identity fresh. Equal content is not a licence for exact trace/replay agreement. At grant (9,4), I can afford second append's W but fails C (cumulative 7,4; balance 2,0), separating W-first cutoff from C-only cutoff. 

## n=0, grant (8,4)

I commits header (1,1), observes no iterations and publishes fresh empty row. Total (1,1), balance (7,3), one commit. U commits count.read (2,0), then reserve (1,1), no iterations, publishes fresh empty row; total (3,1), balance (5,3), two commits. Both construct exactly one header, no indices or slots. Any scheduled stop after final header/reserve Commit but before structural publication leaves committed fresh private identity and no public row even at n=0. At grant (1,1), I succeeds and U refuses count.read, W shortfall 1 (nothing paid). At grant (2,1), U commits count.read then reserve refuses W shortfall 1 at (0,1), without row identity allocated.

## Half-row invariant and first-stop obligations

At header/reserve Commit exactly one private fresh row identity enters used identities. A failed attempt before that Commit creates no identity. With k completed append/fill commits, I has exactly k allocated, filled slots; U has n allocated slots with exactly prefix k filled, suffix n-k unfilled. Each paid turn corresponds to one fresh index; immediately after a turn and prior to append/fill, there are k filled slots but a current index/body evaluation or held result pending, so number of paid turns is k+1. Filled reference ownership passes only at successful slot event Commit, never on a refused staging step. In last/seeded variant the supplied pages add separate simultaneous carry update, not applicable here. Cleanup must release pending references once, release each filled-slot owned reference once, discard backing/header and never read an uninitialized suffix as a reference; no debit reversal. After each paid slot Commit exactly the new entry is present but unpublished. After final slot Commit, an injected scheduled stop still sees paid update and no public result; only subsequent final structural publication exposes row. This distinguishes private state and public result as well as paid debit. The pages don't specify exact E3 record fields, how a pending index/body ref shares identity/ownership, or exact host-failure mapping; those remain unsupplied, not inferred.

## Alternative width convention

If bits(0)=0, the arithmetic changes materially: I n=2 full cost (7,4), so (8,4) succeeds; U n=2 full cost (10,4) and would include a zero-work fill0, with initial prefix count.read/reserve/turn0/fill0 at (7,3), then turn1 refused for W at (1,1). U n=0 cost (2,1). Such zero-price fill would need clarification if positive work per paid event is a governing invariant. Thus explicit width-one convention (and explicit body/operand cost boundary) is essential to the numeric example.
