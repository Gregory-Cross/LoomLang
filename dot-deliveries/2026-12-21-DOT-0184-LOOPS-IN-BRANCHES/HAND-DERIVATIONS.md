# Hand calculations for the small starts

**INFERENCE.** Let β(x) be the positive binary width of natural x (including β(0)=1). Use fee 1 for Top, Local, Literal, and ordinary Call (zero C). Use `Tuple` (s+j+1,j+1) and `Case` (a+2,2). Compare and Sub work, using widths a,b and p=β(2(a+b+2)), are a+b+4+4p+[a=b]2a and 2a+b+4p+2(max(a,b)+1), respectively. Compare spends 2 C and Sub spends β(result) C. These are the card's paper rows, not new defaults. All prefixes below are prior paid ordinals. P-Top is one paid entry, not a second charge on every function entry.

## T01, explicit else, n=2

**INFERENCE.** `main(d)=f(d)`: Top, Local, Call cost (3,0). In f(2), `compare(2,0)` costs (23,2), its two reads cost (2,0), and the selected else evaluates `sub(2,1)` for (27,1), two more reads for (2,0), and Call for (1,0): (55,3) and seven events. In f(1) those numbers are (24,2), two reads, (23,1), two reads and Call: (52,3) and seven events. Finally f(0) compares equal for (24,2) plus two reads, reads literal 0 and forms a one-field tuple for (3,2): (30,4) and five events. Sum **W140/C10, 22 paid**, result `[0]`. Three analysis enter/select pairs and one projection give **29 modeled rows**.

**INFERENCE.** (W−1,C)=(139,10) and (W,C−1)=(140,9) both stop at `f:s4/visit 1` (Tuple), after ordinal 21. The balances and deficits against (3,2) are (2,2)→(1,0) and (3,1)→(0,1). At full grant the selected first recursive call supplied debit (1,0) and balances (82,7). Peak frames at n=2 are 2 versus 4; at n=63 they are 2 versus 65.

**INFERENCE · Family formula.** At each i>0, five one-unit events plus Compare and Sub, C=2+β(i−1). Across n transfers `W = 33 + Σ(5 + CompareW(i,0) + SubW(i,1))`, `C = 4 + Σ(2 + β(i−1))`, paid `8+7n`, rows `11+9n`. Neither a wider integer nor an extra charge escapes the formula. H4/H6 are separate old locked graphs, not this recurrence.

## T02, selected nested arm in a let body, n=2

**INFERENCE.** Input is `gate.1(gate.1(gate.0(0)))`, encoded as three rooted catalogue entries. Entry and wrapper are (3,0), three paid. At each link f pays Local twice (initializer and subject), prepares `mark.1(1)` for (4,2) including its literal, then reads the **outer** branch's `rest` and pays Call for (2,0). Thus a link uses (8,2), six paid. The ending f pays two locals, its payload local and Tuple (3,2): (6,2), four paid. **W25/C6, 19 paid**, result `[0]`. At each link let + outer analysis + inner analysis contribute 1+2+2 structural rows; the base contributes 1+2. Including the projection the total is **33 rows**. Hence `W=9+8n`, `C=2+2n`, paid `7+6n`, rows `11+11n`.

**INFERENCE.** The unit reductions first refuse `f:s4/visit 1` at prefix 18. As in T01 it is the (3,2) tuple quote with balances (2,2) or (3,1); the two deficits are (1,0) or (0,1). The last call follows let-body → selected → selected and still needs the outer arm binder while staging. This separates “only one selected arm may convey last position” and “let does not convey last position”. Frame peak is 2 versus 4 at n=2; 2 versus 65 at n=63.

## T03, direct entry-root self call, two transfers

**INFERENCE.** `main(d) = main((d,))` never returns with unbounded allowance. For initial d=2, Top pays (1,0); the first Local, Tuple and Call spend (1,0)+(4,2)+(1,0), since natural 2 has width 2. The next Local, Tuple and Call spend (1,0)+(3,2)+(1,0), since a tuple contributes one. **W12/C4, seven paid** clears two transfers. At exact grant the next Local (`main:s2/visit 3`, activation 3) is the first unpaid event; it quotes (1,0) with (0,0) available. Eight event rows plus projection give **nine rows**. For any n≥1, using initial natural n, W=5n+β(n), C=2n, paid=1+3n and rows=3+3n; the n=0 entry-only edge also satisfies these formulas.

**INFERENCE.** At grant (11,4) the second Call `main:s0/visit 2` is refused at prefix 6, (1,0) against (0,0). At (12,3) the second Tuple `main:s1/visit 2` is refused at prefix 5, (3,2) against (4,1). The reference uses one physical frame even at n=64. A policy refusing root reuse opens n extra frames, so n=64 first demands 65. The simpler “lets only” policy **does** treat an empty path as last and is not the separating policy here.

## T12, two positions with one value reference

**INFERENCE.** The entry and wrapper spend (5,0): Top, Local, two Literals, Call. At n=1 the non-base f pays two reads and Compare (24,2), two reads and Sub (23,1), two distinct reads of a=2, then Call: (54,3), nine paid. The new f pays two reads and Compare (24,2), two distinct parameter reads and the two-field Tuple `(2,2)` for (7,3): (35,5), six paid. Sum **W94/C8, 20 paid, 25 rows**, result `[2,2]`. The purchased second recursive Call is not reached; its uncommitted sample is debit (0,0) with final (0,0). At n=2 the same written Call has a second visit; success (1,0) differs from the (0,0) of an erroneous per-activation visit counter even when the result agrees.

**SOURCE / REPLAY.** Small exact traces are in `traces/`; both short cuts for the primary shallow T12 (n=2) are in `SHORTAGES.json`. For arithmetic and projection use `docs/spec/evaluator/ADD.md:7–11`, `SUB.md:11–37`, `COMPARE.md:13–23`, `TUPLE.md`, `CASE.md:77–88` and `LINKED-EXACT.md:3–7`, scoped by `PROFILE.md`.
