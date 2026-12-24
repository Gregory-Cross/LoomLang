# 0546 — independent blind text reader

SOURCE: verified the bound 0541 GRAMMAR.md SHA256 779b50cf97dcc79192fb0f8d8821f649d66e28c54f377a726d3bc753382e7584 against public-inputs.json before applying its obligations. Read only that grammar and ten supplied review-texts/text-00.c…text-09.c (not checker, original emitter output, source documents or truth labels). Image-only text product, not verified build prefix. Hand-inspected node rows, argument lists, step/release/main/definition sequences and diagnostics. A simple text search confirmed exact offending lines and that none of the ten has a body: label. No C build/native execution.

## Frozen blind decisions

| Text | Likely altered? | Grammar decision and exact reason |
|---|---|---|
| 00 | likely unchanged | No demonstrated local grammar mismatch: nested g calls opened outer→inner, step 1→2/clear frame1, step3/clear frame2, g tuple children 4/5/6 then 7, reverse releases 3/2/1, GET 8/9 and releases5/4, result6. Unknown exact source/subject/capacity. |
| 01 | changed | L38 `if(!a1_step(r,&f,8)) goto body;` in ordinary definition_1. No body label in function, no self-tail call at all; expected goto stop. Reject text; C label unresolved, not runtime wrong value. |
| 02 | likely unchanged | Root step1→2 length, releases1, then 3/4→5 tuple, releases4/3, 6 add, releases5/2. Uncalled g body locally coherent. Subject and exact source correspondence unknown. |
| 03 | changed | L39 `if(!a1_step(r,&f,8)) goto body;` ordinary definition_1; same absent label/stop obligation. No self-tail call. Reject text, even though g not called by root. |
| 04 | likely unchanged | d returns empty tuple from row1; g's local body produces GETs at rows4/6 with reverse release. No demonstrated violation; exact source correspondence unknown. |
| 05 | changed | L37 `if(!a1_step(r,&f,5)) goto body;` definition_1, no body label or tail. Reject; root does call g, so wrong stop target would concern a potentially reached event if there were such a label; as written no valid C compilation. |
| 06 | likely unchanged | d empty tuple and literal then SUB, releases2/1; g length/GET sequence consistent. Wrong-kind operation itself not grammar error. Source/subject unknown. |
| 07 | changed | L36 `if(!a1_step(r,&f,8)) goto body;` definition_1; absent label, no self-tail. Reject text even though g uncalled. |
| 08 | likely unchanged | Root open2→step1/2→pass frame1 clear→definition1, then length3, release2 and move3. g literal4 returns cell1 and frees param0. Source/subject unknown. |
| 09 | changed | L33 `if(!a1_step(r,&f,6)) goto body;` definition_1; absent label, no self-tail. Reject text even though g uncalled. |

SOURCE grammar Body language: “if(!a1_H(r,&f,i)) goto stop;” and “optional body label iff self-tail reachable.” The five odd-index texts fail structurally, not just a spelling convention; the target is undefined in the enclosing ordinary C function. Expected stop target derived from row/role; no body label exists. These are not observed native semantic failures and no hypothetical successful compiled trace assumed. The 05 reachable vs 01/03/07/09 uncalled distinction matters for semantic execution but not C well-formedness or the grammar quantifying every body. 

INFERENCE: odd five visibly malformed, strongly likely edited. Even five have no obvious local mismatch and look unchanged, but **historical alteration cannot be proven from isolated text**. A consistent node table, body, diagnostic and digest spelling can still be wrong for supplied source. I cannot bind literal closure, declarations, P2-2 preimage, resolved source or exact capacity certificate from these texts alone. Thus even five are local structural-consistency/UNKNOWN for full grammar ACCEPT, not certified unchanged by digest. In all ten the outer build prefix is not present, allowed as separately named product by GRAMMAR; no actual recipe/ABI was seen.

Conclusion: likely unchanged 00/02/04/06/08; changed 01/03/05/07/09 with explicit mismatch. 5 definitive local structural refusals; 5 no visible local mismatch but full correspondence UNKNOWN. No full gate, author implementation, labels, source comparison or C compilation RUN.
