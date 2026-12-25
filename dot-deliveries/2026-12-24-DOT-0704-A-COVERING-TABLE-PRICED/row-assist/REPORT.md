# Row-price author contribution — PARTIAL (no new checked row theorem)

All exact typed inputs are natural a,b,M,p,r,s, bit widths at most B≥1, K bounds r and s. The intended actual body1 result is `boolV (rowB a b M ⟨p,r,s⟩)` with componentwise price at most `cap (B+2) (57+32(K+1))`. No assumption that evidence is right. This is a target, not a kernel result. Source and component price rules are exact bound 0697 and 0693 artifacts; lead independently rebuilt Units697 and ModBudget697 successfully before my attempted checks.

New proof design (not rerunning the previous 0697 monolithic row proof):
1. `RowGT704` explicit typed first-guard and exact appended environment lookup.
2. `RowSimple704` six ordinary guard subject computations (five scalar comparisons and remainder comparison); R1 depends on the separately checked-in-future GT and explicitly supplies inferred comparator argument types.
3. `RowMods704` two actual modular call compositions, each invokes already proven `mod_budget`, bounds result width by bits(p) and then compares to zero.
4. `RowSubjects704` case dispatcher and defined per-check counts; `RowExpr704` list recursion, branches on exact compare tag and charges selected branch only; `RowBudget697` handles p=0 as immediate gt1 rejection and composes the eight tests for positive p. The exact inactive failed guards do not contribute runtime price.

Paper count: each simple test costs ≤7 units; both modular tests cost ≤7+modCount K (4 ordered arguments + call + recursive body + literal0 + compare); all eight tests plus one terminal literal yield 8·7+2·16(K+1)+1=57+32(K+1). Every modular operand for a positive divisor is within B or residue < p; width H=B+2. The p=0 case exits at first comparison before any modRec call. This is why the candidate does not require correct evidence. The source join is still open.

Actual attempts: `RowSimple704` R0 (new split, not prior capped draft) reached its 150-second compiler cap, exit124, zero diagnostic; no object. `RowGT704` (isolated new explicit first-check proof) was deferred at 180-second shared lock timeout exit75; compiler did not launch. No object. R1 rest of RowSimple, RowMods, RowSubjects, RowExpr and final RowBudget are UNCHECKED / NOT RUN, since prerequisites unestablished. No retries of actual compiler caps and no native runs. All prior versions and exact freeze hashes retained. Lean4.34 core only, -j1 -s65536, 8GiB VAS, exclusive shared lock, natural bounded release. The positive checked Units and ModBudget modules are lead evidence, not a new result of my contribution.
