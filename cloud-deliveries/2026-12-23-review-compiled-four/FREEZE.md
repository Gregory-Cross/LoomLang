# What the compiled program must do, written before the patches were opened

Written 2026-12-24T05:36:45Z UTC. Read before: EDITION.md, MEMBERS.md, DIVISION-PRICE.md of edition 4 after patch 2 of the series; E3-b, E3-c, E3-g of edition 3; the one row that patch 5 adds to EDITION.md; the lines that `last/3-shift-zero.patch` changes in EDITION.md. Of patches 3 and 5 only the list of the files and the count of lines had been seen, no code.

INFERENCE throughout, drawn from those pages. O = order, X = way out, L = call in last place, S = storage.

## O · One event of the seven

| Step | Sized (`mul`, `divmod.funded`, `shl.natural`, `shr` near, `and`, `or`, `xor`) | Sized by headers (`shr` far) | Paired (`divmod.zero`, `divmod.short`, `shl.zero` after the last patch) | Work only (seven wrong kinds) |
|---|---|---|---|---|
| O1 | operands in written order, each paid; one site twice = two visits | same | same | same |
| O2 | schedule `before-quote`: line with no phases, stop | same | same | same |
| O3 | classify by kind, width, zero mark at width 1. No digit read. Kind first: a tuple dividend with divisor 0 is a wrong kind | same | same | same |
| O4 | `shl`: is it certified (b ≥ bits(W)+2)? This test comes before 2^b or w is formed. `shl.zero` comes before this test | – | – | – |
| O5 | form w exactly, whatever its size | same | w and c | w |
| O6 | w > W: refused for work, with S and D; `[w−W, d]` | same | w>W or c>C: PairCheck; both parts of the deficit; axis is work if w > W | w > W |
| O7 | WorkHold | WorkHold | – | – |
| O8 | room for the workspace may be asked for, first here. No room: release, incomplete | – | – | – |
| O9 | size pass: c exactly, also if C = 0. An amount y counts as a number: no truncation to a machine word | c = 1 from the headers | – | – |
| O10 | c > C: ConstructionCheck, Release of [w,0], nothing paid, kept digits dropped | same | – | – |
| O11 | everything that can fail for storage (stop line, result, records, tickets) is taken before the pair is paid | same | same | same |
| O12 | FullHold; schedule `hold`: HostStop, Release of [w,c], no Stage, no Commit, no name taken | same | same | same |
| O13 | result formed (length limit is met here, before Commit); Stage; Commit: pay once [w,c]; names: one, or q, r, pair in this order | one name | `divmod.zero` one name, zero is the standing one, x keeps its name; `divmod.short` three | no name, none handed on |
| O14 | the line of the event is written, once | same | same | same |
| O15 | schedule `commit`: line has commit and stop; names and payment stay | same | same | same |
| O16 | operands dropped in reverse order, after the result is safe; if x and y are one value it is dropped twice, for two holds | same | `divmod.zero`: the pair holds x, so x must gain a hold before the operand's goes | same |

## X · Ways out

| Way | Must hold |
|---|---|
| X1 result | all lines, projection, exit 0, nothing outstanding, storage and tickets back to zero |
| X2 stop by a check or by the schedule | line of the event, cut lines innermost first, projection, exit 0; workspace, private result and operands released once; balance as before the event (but after a stop at `commit`) |
| X3 no storage | either no line for the event and none after it, exit neither 0 nor 2 where it can be chosen; or (page after `1-points`) a stop at `hold` with `memory guard` for the line of an event. All released once. The first status that stops the run stays; a later failure in cleaning up doesn't replace it |
| X4 output fails | nothing written after the failure; what stands is a prefix; exit not 0; all released |
| X5 no room for open calls | only an ordinary call is tested; stop at `hold`, `stack guard`; nothing paid for the call; arguments released |
| X6 length limit | after every refusal and `hold`, before `commit`; incomplete, not a refusal |

## L · Call in last place

- L1 A place counts only where a call of the own definition would be a jump: root or root of a rule's body, through let bodies and selected branches, with nothing left to do. Not an operand, not a let's initializer, not an analysis' subject, not a call's argument.
- L2 All arguments are obtained and paid first, then the call is checked and charged once, then its line.
- L3 Then binders innermost first, then parameters in reverse, are released; all checks of the moves come before the first move. Arguments that came from a binder must hold their value themselves.
- L4 No argument may overwrite one still to be moved: any permutation, any repetition, more or fewer parameters than the caller has.
- L5 The new activation has the next number; depth unchanged and not tested; the opener's place of return stays, and the value carries the opener's Commit as payment.
- L6 The first frame of a run hands nothing over: there the call is an ordinary one, adds one and is tested.
- L7 A frame that takes over must have room for what the callee needs, and nothing of the caller's may remain readable (analysis visits are run-wide, open analyses of the caller are closed).
- L8 A stop or failure in the callee unwinds only what is live: once each. A failure names the latest call's arguments.
- L9 The manifest lists every place chosen, also an empty list. Records don't depend on the choice.

## S · Sizes

- S1 A product has up to a+b digits, `shl` a+y, `divmod` quotient up to a−b+1. Limb counts are ceil(width/30) or as the runtime has it; the sum of two widths must not wrap; bytes = count·size must not wrap.
- S2 The buffer of a division has b+1 digits: one more than the divisor, also where b is a multiple of the limb.
- S3 `shr` by y ≥ a gives 0 without using y as a C shift; a shift by the limb's own length is never written in C.
- S4 A price can be longer than a machine word: `mul` has ab, `shl` has 2^b.
- S5 A result of zero is one digit wide and is written in the one form.

## Older programs

The assembly text and the runtime's behaviour for all older profiles stay, but for the depth of edition 3 (SOURCE: the card).
