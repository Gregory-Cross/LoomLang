# Independent first predictions and reading
This is a novice use of E4 from the visitor pages. I generated JSON trees from my own small expression shorthand, not from Loom source or existing programs. All starts have a4-pair and two large grants; shared named pool entries, one offered input, and both test inputs present so only admission differs. All main definitions call a helper (except direct recursive entry calls) so selection is priced. Site names are generated uniquely. I expect both samples below to finish, but cannot know that the parser agrees before running.

Source sentences:
- RUN.md: a start can be run on Linux, Result/Paid; output from playground is not records. No browser/clone/install attempted.
- WRITE.md: "A definition has parameters, a root and sites"; "Each site is used in one place"; "A site and a parameter of the same definition can't have the same name"; "A case_of can't be an operand of prim, length or get". I build separate read sites, and choose the branches at the root of a helper or branch body.
- ENDINGS.md: "A price that uses up exactly what is left is still paid"; a none is a result, not a stop. I assume no costs exceed grant for the small inputs.
- MESSAGES.md: "Two pool entries have the same value; ... Remove it and use the other name." I assign one pool name per distinct number and tuple, reuse names, and keep constants even if unused.
- SHEET.md: "get field I, from 0"; "sub ... difference, or 0 if B is larger"; "case_of ... B if S is option.1"; compare returns order.0/1/2; a let binds its own site name. All syntax comes from table and MODEL.md, whose "A call may stand anywhere" plus full sample envelope helped.
- LONG-LOOPS.md: "a definition calls itself, and each call is one round"; "Let nothing wait"; "Ask 'is i less than n?', as above". This guides the accumulation/indices and early return. "The larger of a and b is a + (b − a)" gives T01 directly. 
- SHEET and MODEL announce E3 only and explicitly contradict E4 ("There is no multiplication and no division"), so I used E4 as override. E4 README says "Not frozen and not installed"; E4 EDITION identifies a4-pair and exact keys; E4 WORDS "A division ... gives both answers at once, as a pair ... Take them out with get at 0 and at 1"; "A shift ... shr drops low digits"; "and ... work on the binary digits". E4-c formed identities are separate but no need to use them.
- Shelf index orientation only; no shelf implementation read.
- No source-level uncertainties in arithmetic itself. Potential uncertainties: whether E4 implementation accepts all old forms unchanged, especially get(divmod(...)), nested case_of, let binding, and whether zero/empty literal naming meets pre-entry conditions. E4 says old rows kept and tree/scope explicitly. Selection guidance in WRITE says even absent site okay; I selected actual paid call.

Task-specific derivations and expected outputs (first, second):
T01 max(a,b)=a+(b-a truncated), LONG-LOOPS formula. Predictions 11, 13.
T02 mul then add, E4 WORDS and SHEET: 3*4+2*7=26; 0+18=18. Predictions 26,18.
T03 check divisor equality with zero; otherwise one divmod, use let to bind its tuple and helper for q and r. If r=0 return q, else q+1. Predictions 4,0. Possible syntax uncertainty: whether a let inside a branch and its dual gets respect scope.
T04 shift right by k then AND 7 (binary 111). First 90 >> 2=22, AND 7=6; 1 >>5=0. Predictions 6,0.
T05 compare zero; case construction per SHEET without arity count; use empty pool tuple as payload, or subtract 1. Predictions option.0(⟨⟩), option.1(8).
T06 tail recursion over tuple length; add (entry AND 1) to running accumulator, then increment index. Inputs have odd 1,3,9 =3; empty terminates before get. Predictions 3,0.
T07 shift natural one digit per round; collect low bit (AND1) in accumulator until zero. 45=101101, four bits; 0 none. Predictions 4,0.
T08 if b=0 then a else recurse(b, get(divmod(a,b),1)), relying on WORDS. 48,18→18,12→12,6→6,0; 0,0 returns 0. Predictions 6,0.
T09 indices i=0 and j=max(n−1,0), when i<j compare entries, recurse inward only if equal; if i≥j return1, so even empty is safe. Predictions 1,0. Nested case_of follows LONG-LOOPS "A branch may be another case_of".
T10 test b=0 first, then r<b, then compare a with b*q+r. 17=5*3+2 and 2<5; 17=5*2+7 but 7≥5. Predictions 1,0. Uses E4 mul, SHEET compare and LONG-LOOPS nested choice.
