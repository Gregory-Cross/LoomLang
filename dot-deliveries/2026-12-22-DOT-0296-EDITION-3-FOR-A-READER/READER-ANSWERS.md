# Independent reader answers

**Scope:** Paper derivations from TEXT.md only. All pairs are (work, construction); `paid` sums committed debits; `available` means final settled available balances, not a reservation-reduced intermediate balance. I use the stated legal starts, fresh purchases and absence of physical faults. Entry costs (1,0) in every run that enters.

1. **Return 0**; paid **(2,0)**, available **(0,0)**. The ordered paid sequence is entry (1,0) binding input 0, then the root local read (1,0) obtaining that binding. Return is structural, with no further charge. R1.

2. **Work cut on the local read**; paid **(1,0)**, available **(0,0)**. Entry commits at (1,0), leaving (0,0); the read requests (1,0), work deficit 1, no hold or debit. Linked selection of entry has selected debit **(1,0)** and selected availability **(0,0)** immediately after entry. R1, F1, M.

3. **Return ⟨⟩**; paid **(2,1)**, available **(0,0)**. Entry leaves (1,1). The zero-field tuple has j=s=0, so formation requests and commits **(1,1)**, with one header and no slots. This is a content hit on the seeded empty-tuple identity; backing is still staged and the full price is paid. R6, S1.

4. **Return ⟨1,1⟩**; paid **(8,3)**, available **(0,0)**. Entry and two distinct literal events debit (3,0) in total. Two fields each contribute bits(1)=1, so j=2, s=2, quote **(5,3)**, including one header and two slots even though they alias the same natural reference. On the catalogue specified this is the first new content identity, ["formed",1]. R2, R6, S1.

5. **Return truth.1(8)**; paid **(8,2)**, available **(0,0)**. Entry and literal debit (2,0), leaving (6,2). bits(8)=4, so case quote **(6,2)**: one header and one slot. This is a new case, with first formed identity on the stated catalogue. R7, S1.

6. **Return 0**; paid **(27,1)**, available **(0,0)**. Entry and the two evaluations of the shared literal site debit (3,0); that one written literal site has visits **1 and 2**, each with a separate paid read. With a=b=m=1 and p=bits(8)=4, add work is 2+6+16=24. The exact measured result 0 requires one bit, so quote (24,1) commits and uses canonical natural-zero. R2, R8, F2, S1.

7. **Work cut on Add**; paid **(3,0)**, available **(23,0)**. Entry and both literal visits commit. Work request is 24, deficit **1**. The width candidates S={1,2} because the special a=b>=2 case does not apply. With C=0, construction-deficit image **D={1,2}**, min 1, status short; exact deficit is not certified. Preserve symbolic max(0,bits(0+0)-0), bound to the current descriptor/event/operands and C. The mathematical answer has width 1 but the refusal has not measured it. No digit or sizing reads occur, and no work hold or formation occurs. F2, R8.

8. **Construction cut on Sub**; paid **(3,0)**, available **(23,0)**. After entry and literals there is (23,0). Both widths are 1, p=4; Sub work is 1+1+1+16+4=23. It takes the work hold (23,0) and reaches the read-only exact size pass: max(0−1,0)=0 has width 1. Exact deficits are **(0,1)**; release the work hold once without Commit. The size pass genuinely occurred even with C=0; the construction width is not just inferred from a refusal interval. F2, R8.

9. **Return order.1(⟨⟩)** (equal); paid **(27,2)**, available **(0,0)**. Entry and literals debit (3,0); a=b=m=1,p=4, and the equal-width comparison quote is (2+3+16+1+2,2)=(24,2). Under hold, compare the two bit-zero reads, one for each ordered operand, finding equality; no shortcut even though both values denote the same zero. One comparison Commit directly returns the case with empty payload. R9.

10. **Return order.0(⟨⟩)** (less); paid **(26,2)**, available **(0,0)**. Entry and literals debit (3,0); a=1,b=2,m=2,p=bits(10)=4. The different-width quote is (3+3+16+1,2)=(23,2). Compare width headers, with **no digit reads**. One comparison Commit, no separate case charge. R9.

11. **Return none = option.0(⟨⟩)**; paid **(6,0)**, available **(0,0)**. Entry and literals debit (3,0). Case contribution h(none)=1 and h(0)=1. Wrong-kind add requests (1+1+1,0)=(3,0); headers suffice, no arithmetic sizing/digits or new construction, retaining admitted none. Construction charge **0**. R8.

12. **Return none**; paid **(6,0)**, available **(0,0)**. Entry and two literal events debit (3,0); tuple-natural Get requests (2+bits(0),0)=(3,0). Under funding, j=0 makes the index necessarily outside. No index digit/body reads and no field/slot reads. Retain none; no construction. R10.

13. **Return 0**; paid **(4,1)**, available **(0,0)**. Entry and the literal debit (2,0). Tuple header gives j=0 with width 1; Length quote (1+bits(0),bits(0))=(2,1). Commit forms the natural result by hitting the canonical seeded-zero identity ["canonical","natural-zero"], paying one construction unit despite the hit. No sizing pass or tuple field reads. R11, S1.

14. **Return 1**; paid **(3,0)**, available **(0,0)**. Entry, initializer literal, then the body local y each debit (1,0). Let extension and binder release are structural. The **body local's Commit**, not the initializer's Commit, supplies the returned argument witness and origin if this let result is used as an argument. R3, R4.

15. **Return 1**; paid **(4,0)**, available **(0,0)**. Entry, caller literal, caller-site call, callee local each debit (1,0). The nested call's **caller-site call Commit**, not the callee's local Commit, supplies f's returned value for a subsequent argument; actual origin still follows the callee body. R4.

16. **Return none**; paid **(2,0)**, available **(0,0)**. Entry and subject literal each debit (1,0). A natural is outside choice option; no else execution, no payload slot read. The outside result has structural origin and the **subject literal Commit** as its paid supplier. Analysis itself does not debit or construct. This is E3 Reading A, not the older else-on-outside reading. R12, B1.

17. **Committed unmatched-call failure**; paid **(3,0)**, available **(0,0)**. Entry, literal 1, and caller-site call each commit (1,0), so the callee reaches the sole head. The constructor pattern fails by kind on its first parameter at payload depth zero; no matching body executes. Report nearest failing definition f, ordered argument values [1], held=[]; no normal result, no additional matching/failure price. R13–R14, M.

18. **Work cut on the caller-site call**; paid **(2,0)**, available **(0,0)**. Entry and argument literal commit; the call's eligible argument is checked/assigned to the refused quote, which requests (1,0). Work deficit 1 and no call Commit or callee activation transfer. **Selection unreached** is recorded after WorkCheck refusal, rather than head inspection or unmatched failure. R4, R14, F1.

19. **Scheduled interruption on root read**, cause `test`; paid **(1,0)**, final available **(1,0)**. Entry commits and leaves (1,0); root read takes full hold (1,0), then HostStop at after_full_hold, with **outstanding_at_stop=(1,0)**. One Release restores the reservation; **final outstanding=(0,0)**. No Stage/Commit of the read and no value return. Committed prefix count 1 and committed pair (1,0). Entry's linked **selected_debit=(1,0)**, **selected available=(1,0)** (the availability immediately after entry's Commit), survived the stop. E1, M, M1.

20. **Single pre-entry refusal/report**, exit **0**, ground count **1**, category configuration, cause/detail `missing-required-grant`, phase pre-entry, locus kind export with the context export field. The legal empty grant object is missing both axes, counted together as one ground, not a zero grant. Ordinary observer; no entry, debit, settled pair, sample or projection. A1, A3.

**Text limits / ambiguity:** These semantic outcomes are determinate on the given valid-start assumptions. Exact byte rendering and external REF record functions are explicitly unavailable (M and B7); no exact wire answer is claimed. Pool label spellings, individual site names, purchase IDs and program identifier strings are not supplied in the shorthand exercises, so cannot be fabricated. For #7 the true mathematical width is 1 but the WorkCheck refusal may record only its prescribed symbolic deficit and interval image, not an observed exact width. For #8 the text establishes reaching read-only size measurement and its result, not every underlying implementation digit-access record.
