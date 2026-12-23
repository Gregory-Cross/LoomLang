Wed Dec 23 04:58:16 UTC 2026

# EXPECTED — review 0310 (fractions in edition 3), written before opening the author's checks

Read so far: REPORT.md, HANDOFF.md, FREEZE.md, the program (printed by pp.py from EXAMPLE-read.json), E3 EDITION.md.
Not yet opened: predictions, logs, oracles, panel.py, library.py, price_recurrences.py, native ledgers.
Note: EXAMPLE-read.json's grant (2168,156) was seen while printing the program; REPORT.md itself states add 0+0, checkadd 0/0/0 and harmonic n=2 prices.

## a) Proofs and shapes — expectations
- Existence and uniqueness (REPORT §2): expect both to hold. Uniqueness step "d | e" from p·n+q·d=1 times e and n·e=m·d is the standard argument; zero handled separately (n=0 → m·d=0 → m=0; gcd(0,d)=d=1).
- Carrier = {⟨zrow.k(u),d⟩ : u,d naturals, d≥1, gcd(|n|,d)=1} with |P(u)|=u, |N(u)|=u+1. Exactly one shape per rational: 0 ↦ ⟨zrow.0(0),1⟩ only; integers ↦ d=1; zrow.1(0) is −1 (no negative zero exists in zrow).
- Wrong shapes, my own list: W1 not a tuple (natural, case, none); W2 tuple of length ≠2; W3 numerator not a zrow case (natural, zsign case, order case, tuple); W4 zrow payload not natural; W5 denominator not natural; W6 d=0; W7 positive d but not reduced (incl. zero numerator with d>1).
- Expected program behaviour (from program text): q_status gives 2 for W1–W5, 1 for W6 (only when numerator and d are well kinded), 2 for W7; public ops map 1→qout.1, 2→qout.2; q_read maps W7 to its reduced value (by design); checkers return 0; gcd/harmonic give qout.2 for non-naturals.
- Doubtful: the dispatch `main` reads fields by get(), so a command payload with EXTRA fields (e.g. qcmd.3(⟨a,b,junk⟩)) is expected to be accepted silently with a plausible answer; a non-qcmd input gives structural none. REPORT §3 puts the command shape outside the claim ("supplied by the documented dispatch contract").

## b) Ten calls priced by hand (E3-b rows; R=(1,0) for entry/local/literal/call; analysis, let and matching free)
Notation: K = compare, A = add, S = sub; p = bits(2(a+b+2)).
1. fromint(0), input qcmd.0(zrow.0(0)). entry 1, read cmd 1, read b0 1, call 1, read a 1, call isint 1, read x 1, call isnat 1, 2 reads, call nat_eq 1, 2 reads, K(0,0)=1+1+4+16+2=24 (C2), call order_eq 1, literal one 1, literal one 1, K(1,1)=24 (C2), read 1, literal 1, tuple ⟨case,1⟩ = (1+1)+2+1=5 (C3), case qout.0 over tuple = 3 (C2).
   W = 74, C = 9, paid events 22. Result qout.0(⟨zrow.0(0),1⟩).
2. read(⟨zsign.1(0),1⟩) (legacy negative zero). 4 (entry, cmd, b1, call) + 2 (read a, call rawstatus) + read a 1 + length j=2 (3, C2) + literal 1 + call 1 + 2 reads + K(2,2)=2+2+4+16+4=28 (C2) + call 1 + literal 1 + literal 1 + K(1,1)=24 (C2) + 2×(read, literal, get = 1+1+3) + read 1 + call isint 1 + literal zero (var rule) 1 + literal 1 + K(0,1)=24 (C2) + literal two 1 + read 1 + literal 1 + K(2,0)=2+1+4+16=23 (C2) + read 1 + call q_err 1 + read 1 + literal 1 + K(2,1)=23 (C2) + literal empty 1 + case 3 (C2).
   W = 164, C = 14, paid events 39. Result qout.2(⟨⟩).
4. gcd(6,4), input qcmd.9(⟨6,4⟩). main: entry, cmd, 2×(read, literal, get 3), call: W 13, 9 events.
   Each isnat guard (6 and 4, both width 3): read, call, 2 reads, call, 2 reads, K(6,6)=3+3+4+20+6=36, call, literal, literal, K(1,1)=24: W 70, C4, 12 events; two guards 140, C8, 24 events. q_gcd call 3 (2 reads, call).
   q_gcd(6,4): 2 + K(4,0)=24 → 26; reads 3, call q_rem 1; q_rem(6,4) = [2+K(4,6)=36] + [3 reads + A(4,4)=38 (C4) + call] + q_rem(6,8)=[2+K(8,6)=31 (p=5) + read 1]=34 + [2+K(4,6)=36] + [2+S(6,4)=3+3+3+20+8=37 (C2)] = 191 (C12, 18 events); call q_gcd 1 → 222, C14, 26 events.
   q_gcd(4,2): 2+K(2,0)=23 → 25; 3 + 1; q_rem(4,2) = [2+K(2,4)=25] + [3+A(2,2)=29 (C3)+1] + q_rem(4,4)=191 (C11: equal compare → second branch, ends in S(4,4) with C bits(0)=1) + [2+K(2,0)=23] + read 1 = 277 (C18, 30 events); call 1 → 307, C20, 38 events.
   q_gcd(2,0): 2+K(0,0)=24, read a 1 → 27, C2, 4 events.
   W = 13+140+3+222+307+27 = 712, C = 8+14+20+2 = 44, paid events 104. Result 2.
The other calls were priced by my own meter (e3model.py, an interpreter written from E3-b, which reproduces the three hand results above exactly); totals, before any evaluator run:
| # | call | W | C | events | result |
|---|---|---|---|---|---|
| 1 | fromint 0 | 74 | 9 | 22 | qout.0(⟨zrow.0(0),1⟩) |
| 2 | read ⟨zsign.1(0),1⟩ | 164 | 14 | 39 | qout.2(⟨⟩) |
| 3 | read −12/18 unreduced | 2168 | 156 | 303 | qout.0(⟨zrow.1(1),3⟩) |
| 4 | gcd(6,4) | 712 | 44 | 104 | 2 |
| 5 | gcd(144,89) | 2743 | 181 | 312 | 1 |
| 6 | add 0+0 | 1278 | 103 | 305 | qout.0(⟨zrow.0(0),1⟩) |
| 7 | div −1/2 ÷ 1/3 | 2721 | 204 | 510 | qout.0(⟨zrow.1(2),2⟩) |
| 8 | div 1/2 ÷ 0 | 1114 | 78 | 232 | qout.1(⟨⟩) |
| 9 | add ⟨2,4⟩ (unreduced) + 1/3 | 765 | 52 | 140 | qout.2(⟨⟩) |
| 10 | checkadd 0,0,0,u=0,v=1 | 2164 | 175 | 518 | 1 |
| 11 | harmeach 2 | 2767 | 244 | 536 | qout.0(⟨zrow.0(3),2⟩) |
| 12 | harmfinal 2 | 2686 | 237 | 509 | qout.0(⟨zrow.0(3),2⟩) |
Expect the evaluator to agree on all twelve; any difference is either my reading of E3-b or a fault, to be resolved by row.

## c) Random differential test — plan and expectations
Own oracle: Python Fraction plus a per-function promise table derived from REPORT §3 (not from the program's code paths). ≥2,000 calls over all 15 commands, ≥30% wrong shapes W1–W7. Expect full agreement except: q_read accepts W7 by design (promised); dispatch extra fields accepted silently (outside the claim). Expect no fraction function to return a plausible success on W1–W7 other than q_read.

## d) Checking costs more than computing — expectations
Exact claim (REPORT §6, top line): the supplied Bézout checker is never cheaper on the 98 measured valid claims; "not a universal lower bound". Under E3 both gcd (Euclid by doubling remainder) and multiplication (ladder doubling) are quadratic in width, so the question is constant factors, not asymptotics; no general impossibility is expected to be provable from asymptotics alone.
Expectation: the author's checker loses at all sizes, because its final cross-multiplication works on widths about 4n (raw sum × claimed result) besides the Bézout products. A checker given g (raw = g·c) and Bézout numbers avoids the 4n-wide products; I expect it still loses at small sizes and may win at large widths or on Fibonacci-like (many-step Euclid) sums. A checker that accepts non-canonical operands (rawstatus instead of status) drops two operand gcds and should win more often, but changes the boundary. To be measured, not assumed.

## e) Harmonic and linear examples
Expect the model table to be reproduced by my meter for all 25 sizes per arm; expect the evaluator to reproduce the capped and skipped sizes (each n=24,28,32,40; final n=28,32,40) when stdout is streamed rather than capped at 128 MiB. Linear systems: expect (7/17, 1/17) and (−1/6, 1), singular → qout.3, noncanonical → qout.2.

## How I will try to break it
Planted faults for each check (meter row faults, oracle faults); random wrong shapes; large and Fibonacci sizes for (d); stream the capped harmonic runs.

## Correction, appended
Wed Dec 23 05:51:25 UTC 2026
Section b's title is too strong. Calls 1 and 2 were worked by hand before any run. Call 4 was worked by hand after my meter had already printed its total. The other nine totals came from the meter. Already known from REPORT.md: calls 6, 10, 11, 12; from the grant in EXAMPLE-read.json: call 3. Seven further prices worked blind by hand are in HAND-7.md.
Section d's expectations are superseded by REVIEW.md (d).
