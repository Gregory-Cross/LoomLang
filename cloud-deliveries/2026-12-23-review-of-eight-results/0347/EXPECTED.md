# EXPECTED, written before opening draw.py, the author's report, checks or pictures

Known so far: the common brief, my card, the file list, the evaluator's own record shape (two existing `a3b` starts run by me).

## What I expect to be right
- Every committed event appears once, in record order, with site, price and balance. Small ASCII runs look fine at desktop width.
- XML special characters are escaped; output is deterministic.

## What I expect to be wrong or missing
1. Hostile records: a tampered `settled`/`balances_before`, two swapped events, or a record without its last line gets drawn although it is false. Correct: refuse, with a message and a nonzero exit, and leave no picture.
2. Long or non-ASCII names, big numbers, or long runs run out of the box or overlap.
3. At 360-390 px phone width, text shrinks below about 9 px when the SVG is an `<img>` at 100% width.
4. Dark mode: no background rectangle, or black text on a transparent ground.
5. `private-structure` records (case analysis, rule selection, unmatched call) are left out without saying so.
6. Directional control characters in names (U+202E) can turn the text round, so the picture reads wrongly. The evaluator permits them.
7. Meaning by colour alone (work against construction, paid against refused).

## What each of my pictures must show (worked out by hand from the price table before any run)
Notation: site (work, construction) -> balance after. `+` paid, `x` refused.

Program CALL: `d(p) = g(<p, 5>)`, `g(q) = option.1(q)`, input 7 (widths 7:3, 5:3).
- **A calls-ok**, W 50, C 20, both observers: entry (1,0)->49,20; a (1,0)->48,20; b (1,0)->47,20; t (9,3)->38,17; r call (1,0)->37,17; g.q (1,0)->36,17; g.r case (3,2)->33,15. 7 paid, result `option.1(<7,5>)`. Linked-exact with t selected: debit (9,3), available 38,17.
- **B cut-work**, W 12, C 20: as A as far as t ->0,17; then x r call wants (1,0), short by (1,0). 4 paid, 1 refused, no result.
- **C cut-construction**, W 50, C 2: x t wants (9,3), short by (0,1); balance stays 47,2. 3 paid, 1 refused.
- **D refusal**, C absent from the grant: no event, no balances, one pre-entry report: configuration, an absent grant. Must not look like a run that stopped or that returned.
- **E zero-paid**, W 0, C 0: x entry wants (1,0), short by (1,0). 0 paid, 1 refused.
- **F long**, a chain of 60 `option.1` taken apart by a rule `f(option.1(x)) = f(x)`, `f(y) = 5`: entry, read, call, then (read, call) 60 times, then literal: 1+2+120+1 = 124 paid at (1,0) each. W 200 -> 76. Result 5. Between them 61 rule selections that are not priced.
- **G odd names**: as A, with definition and binder names that hold `<&'>`, CJK, an 80-character name and U+202E. Same numbers as A. Every name readable or marked as shortened.
- **H unmatched**: `d(p) = f(p)`, with f only defined on option.0; input 7. Paid entry, read, call -> 7,0 from 10; then failure `f(7)`, neither a result nor a cut.
- **I wide numbers**: as A with W and C = 10^40. Digits exact, never rounded.
- **J tuple/case analysis**: `case_of` on an option.1(5) value: entry, read subject, read payload -> 3 paid.

Hostile records, each must be refused (no picture): cut in mid-line; last line missing; middle event missing; two events swapped; `settled` changed; price changed; wrong JSON; duplicate member; two runs joined; empty file; a result added to a cut run; balances as floats or negative; a false final balance in the projection.
