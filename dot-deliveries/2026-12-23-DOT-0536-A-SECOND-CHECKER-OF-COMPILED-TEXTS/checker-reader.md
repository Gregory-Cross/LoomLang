# 0536 independent checker-reader — RETURN for a relation-necessity claim; UNKNOWN for unestablished exact checker grammar
SOURCE: read only RELATION.md, frozen delivery/independent.py, and one public bound actual C example from the 0302 OUTPUT manifest. Exact checker SHA 5587c269ee0323f55633d13cc35288e21fa2e21a2a4be57f2b7de4f670d1399d matches FIRST-FREEZE. C example dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/compiler/program.c SHA a1a585b34d6e22e41acc1af8bacc9d34f2a7d60719f36fd6a06a7c7fe97bb2f2, pinned commit 53f1845667a9658a2554350943732c97b142c5a7. No author checker, lead experiments or private event records read. No emitter imported. Reproducible probe script checker-reader-probe.py, expected labels frozen via checker-reader-freeze.sha256 before running; actual output checker-reader-probe.tsv. Ran Python under 1 GiB address-space and 30s timeout, exit0, all 13 predictions matched. C compilation/native execution NOT RUN in this review.

## Additional distinguishing controls independent of label-name finding
The original E3 no-rules C example is a root with two successive nested CASE formations, proper release/return/projection. The independent checker returns UNKNOWN for its unmodified bound bytes (not ACCEPT). Consider editing only the first ordinary release:
    if(!a1_release(r,&f,1,false)) return M1_INVALID;
to
    if(!a1_release(r,&f,1,(false))) return M1_INVALID;
INFERENCE: this is R-equivalent C. Parentheses do not change the bool value, helper, cell, timing, or control; no pointer, label, grant, subject, ticket or emitted record changes. R1 requires the semantic ordered walk and R2–3 exact ownership; they do not distinguish these spellings. The checker returns REJECT, reason “K13/K18: release flag is neither prescribed literal” (inspect, release check), because tokens ['(','false',')'] aren't exactly ['false']. Integer zero instead of false also converts to false under C's bool parameter and receives the same REJECT; parenthesized true on cleanup likewise REJECT. These three independently expose a lexical rejection of semantically unchanged text.

K21 analogue on the same actual text: replace return "full destination t1"; with return "full destination" " t1";. Adjacent C character string literals are concatenated, so the resulting array has identical contents including the space after destination and NUL; the runtime pointer +17 remains valid. The checker returns REJECT “K21: short diagnostic string”, because it examines each lexical string independently. By contrast deleting the trailing space and cell name entirely yields a genuinely defective K21 diagnostic and is correctly REJECTed. This is distinct from a program label beginning with the words: the changed diagnostic is precisely the intended helper, but valid C spelling is misclassified. None of these semantic-equivalence controls were compiled/run here; equivalence follows from ordinary C expression/literal semantics.

Scope caution: if the intended accepted syntax is separately stipulated to be a strict canonical text subsequence (literal true/false tokens and single prefixed string spelling), these four right-under-R variants can be *outside that grammar* and refusal not a false REJECT for that narrower language. RELATION.md does not impose such a lexical grammar, and frozen independent.py explicitly says it intentionally has no guessed serialization and its rejections are “demonstrated page-level faults.” They are therefore counterexamples to interpreting all REJECTs as *necessity of the stated relation*. Need separate status like OUT-OF-FORM for syntactic limits or an explicit canonical grammar; do not infer C semantic nonconformance from spelling. This conclusion does not inspect or claim a failure of the author's checker.

## Wrong text probes and UNKNOWN boundary
| Changed source | Relation obligation violated | Frozen checker actual |
|---|---|---|
| remove release after first CASE | R2 exact live cells (extra old operand remains); can remain invisible to stdout | UNKNOWN |
| exchange CASE2 and CASE3 steps | R1 ordered walk, R2 source missing at reached step | UNKNOWN |
| move result from cell2 instead of cell3 | R2 correct result holder (cell2 already released) | UNKNOWN |
| remove normal projection | R8/R_end complete public record | UNKNOWN |
| shrink ticket array+image capacity 5→1 | R9 room (entry's ticket leaves no local-read ticket) | UNKNOWN |
| goto stop immediately after entry | R1 walk and R_stop reason | UNKNOWN |
| rename a1_move to unknown helper | R1 and text/operation identification | UNKNOWN |
| shorten diagnostic to "full destination" | K21 pointer/string contract | REJECT |

No wrong text was ACCEPTed: inspect has no ACCEPT exit at all. Seven of eight structurally wrong controls returned UNKNOWN; one recognized short diagnostic rejected. Do not relabel UNKNOWN as agreement/pass or as false acceptance. Correct baseline UNKNOWN demonstrates precisely that the checker is not yet a decision procedure for R. To complete it need exact source/C dialect and grammar, binding of rows/subject, ordered structural/event/body control, table/live-cell dataflow and proof that checker conditions imply R; runtime numeric and transfer invariants separately needed. RELATION alone leaves those details open. No tests of concurrency, runtime, C build, compiler behavior or raw record equality carried out.

Verdict: RETURN if offered as an exact sufficient/necessary relation checker; bounded necessary-token screen with an explicit canonical spelling restriction could be useful but remains UNKNOWN for full conformance. No affirmative ACCEPT or observed wrong native result claimed.
