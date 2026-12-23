# Blind reader 2 — answers from supplied page only

Read only reader-only/page and situations; supplied page hashes agree with SHA256SUMS. These are answers about the proposed E4 text, not adoption of Q1–Q3. E3 and INPUT are named but their full bytes are not supplied here, so I rely on the page's expressly stated changes, not guessed contents of inherited clauses. References E = EDITION.md, M = MEMBERS.md, D = DIVISION-PRICE.md; E line numbers below.

| Situation | Required behaviour / ambiguity | Operative text |
|---|---|---|
| 1A | The named frozen INPUT bytes, not the current link target, govern which byte a wrong-text refusal names. | E 22 “Each counts with exactly the bytes named here, whatever stands under its path later”; E 29 “only which byte a refusal of a wrong text names.” |
| 1B | Verify the input's bytes against the specified SHA-256/frozen identity; then use that INPUT only for wrong-text byte selection, not the whole admission semantics. The page alone does not supply the algorithm for choosing that byte. | E 29 gives the digest, freeze commit and limited role; E 67 “INPUT fixes which byte the message names.” |
| 1C | No. A working link with different bytes is not the normative file. Report differences, don't replace the freeze. | E 22; E 32 “Report the difference all the same.” |
| 2A | Yes, E3's “both profiles” includes a4-pair where E3 is inherited. | E 36 “both profiles ... include a4-pair.” |
| 2B | Read “Neither E3 name” as neither of the original names **nor** a4-pair, within inherited clauses. | E 36 “Neither E3 name” includes a4-pair. |
| 2C | Yes; E3 a3b-only rule extends to a4 unless changed here. | E 36 “what E3 says for a3b-pair alone holds for a4-pair too.” |
| 3A | For input, observe z then a, in written order. Record-object serialization is different: it sorts name bytes, thus a then z. The question's unqualified “observed” could refer to either; distinguish. | E 43 “written order of members is preserved”; M opening “Sort the members of every object by the bytes of their names.” |
| 3B | Input order must not be normalized by sorting; output record object keys are sorted and array order preserved. | E 43; M opening “A list keeps its order.” |
| 3C | Duplicate object members at any depth are a document error, exit 2, no line; wrong byte fixed by INPUT for text breach. | E 60 “No object has a member twice, at any depth”; E 67. |
| 4A | Allowed provided both are labels of existing values of the pool. No kind restriction. | E 63 “builtin_pool is a list of labels of the pool, whatever their values.” |
| 4B | Allowed, existing label may recur. | E 63 “a label may stand in it more than once.” |
| 4C | Not permitted; a missing label is not a label of the pool. E 67 says breach document error. No separate ground given in page for this case. | E 63 list of labels of pool; E 67 “A breach is a document error.” |
| 5A | Valid as far as this test goes: both W,C are written natural numbers. | E 60 natural decimal spelling; E 63 “W and C are numbers.” |
| 5B | Null is a legal JSON token but not a number for W; document error, exit 2 and no line. | E 63 “W and C are numbers”; E 67. |
| 5C | Missing W is expressly a ground rather than document error; one ground yields report and exit 0, multiple exit 2. The exact cause name/fields require E3-d. | E 62 “if one is missing, that is a ground”; E 17 “exactly one gives a report and exit 0, several give exit 2.” |
| 6A | Reject: entry must have a root, not merely rules. Document error exit 2 no line. | E 65 “The entry has a root and exactly one parameter”; E 67. |
| 6B | Reject: exactly one required. Same document-error route. | E 65, 67. |
| 6C | Pass this specific entry-shape check; other document, grounds and screen checks remain. | E 65; E 204 “first the document, then the grounds, then the screen.” |
| 7A | Reject sharing between two distinct parents: each site written at one place only. | E 65 “as ... the child of one site, with one exception”; E 67. |
| 7B | Allowed only exception, two operands of one prim. Evaluate/pay twice, separate visits, even if identical references. | E 65 “two operands of one prim may be the same site”; E 105 “evaluated and paid twice.” |
| 7C | Reject duplicate rule bodies by same site: body of one rule only. | E 65 “as the body of one rule”; E 67. |
| 8A | For positive divisor and a<b, quotient is 0, remainder equals dividend, still form two new numbers and a tuple. | E 76 quotient equation; E 194 “divmod.short and divmod.funded form them in one Commit”; E 198 no lookup of equal contents. |
| 8B | Both new zeros take distinct formed names in quotient then remainder order, not standing zero, even if input was zero. Tuple third name. | E 194 “quotient takes the next number, the remainder the one after it, the tuple the third”; E 198 “A formed zero is [\"formed\",k].” |
| 8C | Each successful short division consumes three consecutive formation-counter numbers at Commit, so two consecutive such divisions consume six (other formations interposed would also take numbers). No dedup by contents. | E 194, 196, 198. |
| 9A | No: row divmod.short price exceeds its actual step need. w=a+b+3(a+4)+8p, c=a+4. The paired row uses PairCheck/FullHold, no SizePass. | E 84 “for divmod.short and divmod.zero the price is more than they need”; E 90, 113; D §3 “price is more than the steps need.” |
| 9B | A valid zero mark selects divmod.zero even if divisor is a formed zero. Pay its listed pair if affordable: w=a+b+4, c=3; form tuple only. If insufficient pair, refuse. | E 103 “at b=1 the zero mark decides”; E 89, 113, 117; E 198 standing zero and dividend name. |
| 9C | Positive funded division (a≥b): reserve result R=a+4, workspace B+8p and schedule γ=N as listed; size pass after WorkHold counts widths, second pass only if C can fund c. Reserved actions may be skipped but paid; actual machine instruction count not prescribed. | E 91,111,118–123; D §1 “two passes ... second ... only if c≤C”; D “reserved if it is paid for, whether or not it is carried out.” |
| 10A | Incomplete, previous correct whole lines remain; no line it cannot make, no later lines/whole projection, no agreement. Report limit outside record and site/visit if at event; exit nonzero. | E 224 “incomplete ... Lines written before stay ... never counts as agreement.” |
| 10B | Same incomplete status, no whole projection. If storage prevents choosing exit, any nonzero possible including 2. | E 224 “If storage runs out before that, it can be any other than 0, also 2.” |
| 10C | If still able to choose exit, choose neither 0 nor 2. Limit not an edition result/refusal. | E 224 “A build that can still choose it takes neither 0 nor 2.” |
| 11A | Could be incomplete due to storage; exit 2 without document message does not prove document refusal. | E 224 explicitly says “an exit 2 without a message about the document doesn't show that the document was refused.” |
| 11B | Document error: exit 2, no record line; message's byte for text/whitespace fixed by INPUT, words otherwise not all fixed. | E 17,67. |
| 11C | Not allowed if still able to choose: must choose neither 0 nor 2. | E 224. |
| 12A | Count the wrong complete line as a difference, even though total run incomplete. Not agreement. | E 224 “each whole line ... must be that of the expected record, and a line that differs is a difference.” |
| 12B | Incomplete, not agreement; ten matching whole lines do not make an agreed run. No differing whole line from these facts. | E 224 “An incomplete run never counts as agreement.” |
| 12C | No whole projection; inadequate complete run, never agreement. Earlier whole lines compare; a partial line cannot be counted as an agreed line. The text's normative “writes neither the line” conflicts with literal partial bytes if physical termination occurs mid-write; no explicit separate partial-byte discrepancy counting rule beyond complete lines and E 230 all-byte comparison. | E 224 “writes neither the line that it can't make ... each whole line”; E 230 “all bytes of the output, and the exit.” |
| 13A | Work refusal wins over length of result limit at the same event; report refusal normally (not incomplete for that length cap). | E 224 “A limit on the length of a result comes after every refusal.” |
| 13B | Same-event stop at hold wins before result length cap; reach full hold then HostStop and release, no Stage/Commit. | E 224 “after a stop ... at hold”; E 217. |
| 13C | Result length cap occurs before stop at Commit. Incomplete, no Commit line or completed projection from this event; prior lines stay. | E 224 “before a stop at its commit.” |
| 14A | Release WorkHold; incomplete before c known, no record line it can't make. This is buffer storage failure, not result length cap. | E 226 “after the WorkHold, when c isn't known yet ... hold is released and the run is incomplete.” |
| 14B | Buffer failure can occur before construction refusal; construction shortfall cannot take precedence if c not yet known. Release hold and incomplete. | E 226 “can come before a refusal for construction.” |
| 14C | Buffer failure can occur before stop at hold, because FullHold never reached. Release WorkHold and incomplete. | E 226 “before a stop at hold of the same event”; E 217 specifies after FullHold. |
| 15A | Outside record say which limit met and site and visit; incomplete nonzero exit (not 2 if still freely choosing); no whole projection. | E 224 “It says outside the record which limit it met, and at which site and visit if it stands at an event.” |
| 15B | Storage failure still incomplete, any nonzero exit allowed if cannot choose, including 2; exit 2 is not evidence of document refusal. **Ambiguity:** E 224 says diagnostic must be emitted, but expressly relaxes only exit choice, not the reporting obligation if there is physically no room to emit it. No explicit permission to omit diagnostic. | E 224 “It says outside the record...” and “If storage runs out before that ... any other than 0”; latter concerns exit only. |
| 15C | Not permitted. A build cap is not a work/construction refusal. | E 224 “A limit is never told as a refusal for work or construction.” |

All 45 situations addressed. Remaining explicit edge uncertainty is handling an actual torn line and impossible out-of-record diagnostic when storage is exhausted; both are otherwise incomplete and never agreement. Input versus output member order needs the specified distinction. The page marks the positive-division formation ordering and buffer rule as owner questions, so the responses report proposed wording, not an adopted release.
