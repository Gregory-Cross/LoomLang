# 0292 · What I expect, written before the author's checks were opened

Read so far: EDITION.md, REFERENCE.md, BYTE-CASES.md, the descriptor's contract rows (B04 to B08, B13, A09, A12), PROGRAM-INPUT.md 112-141 and 222-234, the author's REPORT, HANDOFF and OPEN, and the documents in STARTS.jsonl. Not opened: ANSWERS, CONTROLS, RESULTS, INDEX, the scripts. The evaluator has not been run.

## Rules (SOURCE)

1. A call pays (1,0) once, after all arguments, before any head (EDITION.md:26, :69).
2. before-quote stops before the quote: no request, assignment, hold, debit. hold stops after the full hold, with the whole pair outstanding and released once. commit keeps the debit (EDITION.md:122, :124).
3. A ruled call stopped at any of the three gives no matcher line. A ruled call refused for work gives one line `unreached` (EDITION.md:122).
4. Each open subject gives one cut, innermost first. A failure gives none (EDITION.md:69, :128).
5. A subject that has been selected is closed. A stop in its arm gives no cut for it, only for analyses outside it.
6. Order at one event: arguments, before-quote, position checks and assignment, WorkCheck, ConstructionCheck, full hold, hold stop, Stage, Commit, commit stop, transfer, heads (EDITION.md:51, :53, :55, :122).
   For natural Add and Sub: before-quote, WorkCheck, work hold, sizing, ConstructionCheck, full hold, hold stop. A short construction there releases the work hold once with no debit.
   So with a short grant: before-quote gives the interruption; hold and commit give the allowance stop, work first.
7. A stage never reached stops nothing (EDITION.md:120).
8. A self jump counts a new visit of each site and a new activation, and keeps depth (EDITION.md:71).
9. Projection of an interruption has only the cause. Linked: selected debit and the available pair just after it, else zero and final available.

## Where I think an error is likely

- The author's order for natural arithmetic is left open though EDITION.md:53 and :55 settle it.
- `available` for a selection at the top entry must be sampled at the entry, not at the end.
- before-quote rows: the author carries values and a price row where the page has nulls.
- Activation number of a target after a commit stop: staged, but not entered.
- Pending frames of a jump: the replaced activation must not be listed.
- 100 documents, but only 14 programs and one offered value apart inside each group: at most about 40 distinct behaviours.

## My own documents, answers by hand

W and C are what is spent. `n`=1, `a`=c.0(1), `b`=c.1(1), `aa`=c.0(a). Points: Q before-quote, H hold, K commit. Cause `s`.

| Name | Program and target | Q | H | K | Matcher lines, cuts | No schedule |
|---|---|---|---|---|---|---|
| Arm | case_of(rd,c,[0:arm=binder,1:lit]) on a; stop at arm | paid 2 (2,0) | paid 2, out (1,0) | paid 3 (3,0) | 0 cuts, one select | return 1, (3,0) |
| ArmIn | outer case_of(inner case_of(rd) [0: call f(binder)]) on aa; stop at that call f, f=[var x]->x | paid 3 (3,0) | paid 3, out (1,0) | paid 4 (4,0) | no matcher; 1 cut (outer) | outer arm binder read: return 1, (6,0) |
| Two | outer case_of(inner case_of(call f(rd))) on aa; stop at call f | paid 2 (2,0) | out (1,0) | paid 3 (3,0) | no matcher; 2 cuts, inner then outer | inner binder read, outer binder read: return 1, (6,0) |
| Body | f(p,q) heads [c.0(x), y] -> tuple(x,y), called f(rd, lit 7) on a; stop at read of y | paid 5 (5,0) | out (1,0) | paid 6 (6,0) | one matched line; formation frame pending with x and its contribution 1 | (1,7), (13,3) |
| Fail | f heads [c.0(x)] on b; stop at the call | paid 2 (2,0) | out (1,0) | paid 3 (3,0) | none | failure f(c.1(1)), (3,0) |
| FailJump | f [c.0(x)] -> f(x), on a; stop at f.again 1 | paid 4 (4,0) | out (1,0) | paid 5 (5,0) | one matched line, none for the jump | failure f(1), (5,0) |
| ArgSub | case_of(call f(case c.0(rd))) on a; stop at the case formation | paid 2 (2,0) | out (3,2) | paid 3 (5,2) | none; 1 cut; argument frame of f pending with none done | f's body read, binder read: c.0(1), (8,2) |
| Jump | main case_of(call f(rd),c,[0:binder],else lit 7); f [x] -> case_of(x read,c,[0: f(binder)],else x read) on aa; stop at f.again 2 | entry, rd, call, x, binder, call, x, binder: paid 8 (8,0) | out (1,0) | paid 9 (9,0) | two matched lines; f's own two analyses closed; 1 cut (main) | third activation reads x=1, a natural, outside: none; main outside: none; paid 10 (10,0) |

Precedence. ShortF: main.use = f(rd) on natural 3; f [x] -> add(x, lit 7). Before the add 5 paid (5,0). Add of widths 2 and 3: p=bits(14)=4, work 2+3+4+16+8=33, construction bits(10)=4.

| Grant | Q | H | K |
|---|---|---|---|
| (38,4) exact | interrupt, available (33,4) | interrupt, out (33,4), available (33,4) | interrupt, available (0,0) |
| (37,4) W short | interrupt, available (32,4) | work, deficit 1 | work |
| (38,3) C short | interrupt, available (33,3) | construction, exact deficit 1, only the work hold (33,0) taken and released | construction |
| (37,3) both | interrupt | work | work |

The same grid for the formation c.0(x) in the body (x natural 3, width 2: (4,2); before it 4 paid): exact (8,2), short (7,2), (8,1), (7,1). No hold at all is taken in the short C case there. For compare(x, lit 7): widths differ, work 2+3+3+16+1=25, C 2, before it 5 paid. For the ruled call itself: exact W 3, short W 2: Q interrupt with no line, H and K work with one `unreached` line. Entry with W=0: Q interrupt with nothing paid, H and K work stop.

Legal but unreached: Jump with f.again 3 returns none (10,0).
Document errors (exit 2, no record): target a case_of site, a let, f.entry for f not the top entry, visit 0, `after` "quote", an extra member in the schedule.
