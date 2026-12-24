# The frozen list against the source

Numbers O, X, L, S are those of [FREEZE.md](FREEZE.md). Paths are under `compiler/m2`. All SOURCE, read on the tree with all patches; the changes of `last/3-shift-zero.patch` were read as part of it.

| Item | Where | Found |
|---|---|---|
| O1, O2 | `event_step`: `scheduled` stands before `attempt` | as listed |
| O3 | `reckon`: `kind` is tested before the zero mark; the mark comes from `m1_nat_zero`, not from the name | as listed |
| O4 | `a4_price`: `op==A4_SHL && !zero && b>=2 && b-2>=grant`, `grant` = bits(W left) from `width_left`, on whole numbers | as listed. `zero` first, so `shl.zero` is never certified |
| O5, S4 | the proof above `a4_price` that no sum or product wraps | followed term by term. Past the guards the run ends with 3 and says `quote capacity` |
| O6 | `refuse_work`, and `reckon` for the two early divisions and `shl.zero` | as listed, work before construction |
| O7, O8 | the buffer is asked for after the work check; none: `digit buffer`, exit 3, no line | as E4-e allows |
| O9 | `amount_of`: at most 62 digits for `shl` (guard `b>digits-2`), bits(a) for `shr` | no truncation. The far `shr` never reads the amount |
| O10 | `stage` returns before `prepare_stop`; `reckon` frees the buffer | as listed |
| O11, O12 | `prepare_stop`, then `STOPPED`, then the length, then room | as listed |
| O13, X6 | `a4_printable` stands after `STOPPED` and before any room for the result | as listed |
| O13, names | `part_room`: q, r, pair = formed+1, +2, +3; `commit` moves the counter by three | as listed. `divmod.zero` takes one |
| O16 | `A1_FILLED` with `divided`: each slot gains a hold in `commit`, before the operands are released by the printed text | x lives on in ⟨0, x⟩ |
| X2, X3 | `discard_parts` after a stop and at `cancel`; `e->part` is emptied by `commit`, so nothing goes twice | as listed |
| X3, first status | `a4_note` keeps the first limit; `fail_holder` and `close_run` keep the first fault; `r->resource` is set once per run, since every caller leaves | as listed |
| X5 | `deep = CALL && !tail && level==A1_DEPTH` | as listed |
| L1 | `arms.last_calls` goes down through `paths`, `calls.last_place` up from the site; `verify_order` holds one against the other | as listed |
| L2, L3 | `lower_body`: `tail`, releases of binders inner first, parameters from last to first, `hand` | as listed. `a1_hand` checks all arguments, then moves |
| L4 | from the frame into the driver's array, from there into the next frame: source and destination never overlap | as listed |
| L5 | `a1_hand` keeps `f->origin`, `a1_receive` sets it; `level` is the waiting caller's plus one | as listed |
| L6 | `handed_over(..., top)` is empty for `root` | as listed |
| L7 | nothing points into the frame that is given up: its cells are empty, `caller` of the next frame is the waiting one, and `pending` sets every `inner` on its way before it reads one | as listed |
| L9 | `a1_bundle.handed`, and `check_image.py` compares | as listed; `[]` if there is none |
| S1, S2 | `a1_space`; buffer: words of x and y for a product, words of x and one for a division | enough: N words of the remainder and n−N+1 of the quotient |
| S3 | `nat_shl` shifts 64-digit words by 1 to 32, `nat_shr` by 0 to 31, `moved` by 1 to 32 | no shift by 64 |
| S5 | `write_kept`, `nat_bits`, `nat_shr` | one form |
| Knuth's estimate | one test of the third digit, then at most one adding back | the argument in the comment holds; 260,000 drawn cases of all seven, 25,000 of them funded divisions, many with words 0, 1, 2³¹±1, 2³²−1, agree with Python |
| Aliased operands | both are only read; x and y may be one number | cases with equal operands in the fuzz share one number, and one in eight operations of the drawn programs has one site in both places; all agree |
