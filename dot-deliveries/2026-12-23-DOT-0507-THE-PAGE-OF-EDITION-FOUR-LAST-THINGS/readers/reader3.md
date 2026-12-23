# Reader 3 — blind situation answers

Read only the reader-only page bundle and question list. Citations refer to line numbers in EDITION (E), MEMBERS (M), and DIVISION-PRICE (D). The page still explicitly describes itself as proposed (E3–5; Q1–Q3 pending); the answers below describe its stated intended behavior, not an adopted implementation.

| Situation | Reading and operative words |
|---|---|
| 1A | The hash-bound frozen INPUT text governs which byte is named, not the newer linked text. E22 “exactly the bytes named here, whatever stands under its path later”; E29 “only which byte a refusal of a wrong text names”; E67. |
| 1B | Verify that actual bytes match the frozen INPUT SHA-256 in E29 (628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3), then use it only for wrong-text byte selection. E22,29,67. The referenced source itself isn't present in the blind bundle, so the actual wrong-byte rule cannot be restated. |
| 1C | No, a working link with the wrong digest is not the bound input. E22 and E29. If files differ, E32 “Report the difference all the same.” |
| 2A | Yes, in the inherited passages. E36 explicitly says “both profiles” includes a4-pair. E3-f and most of E3-g remain E3-specific. |
| 2B | Read “Neither E3 name” as covering a4 too in inherited passages. E36 names that phrase expressly. |
| 2C | Yes, subject to the specified changes and chapter boundary: E36 “what E3 says for a3b-pair alone holds for a4-pair too.” |
| 3A | Input order z,a is preserved (E43 “written order of members is preserved”). If asking about emitted record object order instead, a,z, since M5 says “Sort the members of every object by the bytes of their names”. |
| 3B | Do not sort written input members; both orders must be preserved (E43). Record objects are nonetheless sorted by M5; lists keep their order. This is not itself a promise that two differently ordered starts produce different public results. |
| 3C | Duplicate members, at any depth, are document errors (E60 “No object has a member twice”; E67 exit 2, no line; INPUT fixes the offending byte for a Text breach). |
| 4A | Allowed as to kinds if both are existing valid pool labels: E63 “whatever their values.” |
| 4B | Allowed: E63 “a label may stand in it more than once.” |
| 4C | Document error, exit 2, no line: E63 list “of labels of the pool”; E67 “A breach is a document error.” |
| 5A | Accepted as to grant shape and natural types, subject to other checks: E60 decimal spelling, E62 grant W,C, E63 “W and C are numbers.” |
| 5B | Document error rather than a ground, because explicit null is not a number; E63 and E67. E60 allowing null in the general JSON grammar does not permit it as a grant number. |
| 5C | Missing W is a ground, not a document error: E62 “if one is missing, that is a ground”; E17 exactly one ground produces report and exit 0; several exit 2. |
| 6A | Document error, exit 2, no line: E65 “The entry has a root and exactly one parameter”; E67. Non-entry definitions may instead have rules. |
| 6B | Document error, exit 2, no line: E65 “exactly one parameter”; E67. |
| 6C | Accepted as to entry shape, subject to the remainder of document, ground and screen checks; E65, E204. |
| 7A | Document error. E65 requires tree(s) and “Each site is written at one place only”, exception only two operands of one prim; E67. |
| 7B | Allowed, each operand evaluated and paid separately with its own visit. E65 exception; E105 “evaluated and paid twice”; reads may give same name, formations give two names. |
| 7C | Document error. E65 permits one site “as the body of one rule”; sharing rule bodies has no exception; E67. |
| 8A | Three newly formed values, quotient 0, remainder x, tuple with those two references, all in one Commit. E76,82,194 “forms three”; E198 forbids equal-content lookups. |
| 8B | Quotient and remainder are distinct newly formed zero references [formed,k] and [formed,k+1], tuple [formed,k+2], not the standing zero. E194,198 “A formed zero is ... also if the pool has a zero.” The canonical-zero exception belongs to division by zero only. |
| 8C | Each successful division advances the common formation-number counter by 3 (if first starts at k then k,k+1,k+2, second k+3,k+4,k+5 assuming no intervening formations); E194,196,198. Equal operands don't intern or reset names. |
| 9A | No. E84 “for divmod.short and divmod.zero the price is more than they need”; D114 explicitly says neither of these two prices is exact step need. Paired row w=a+b+3(a+4)+8p; c=a+4 (D27). |
| 9B | Yes, if both allowances suffice; valid zero mark selects divmod.zero (E103) with w=a+b+4,c=3 (E84,89; D28), paid on Commit, not a free or refused operation. Paired Quote/PairCheck/FullHold/Stage/Commit (E113). Standing zero and x reused; only tuple formed (E82). |
| 9C | For funded row (a>=b) w=a+b+R+T+N, N reserves all actions, including skipped subtracts; c=3+bits(q)+bits(r). D13,25–26,30,62; E111,119. Quote [w,null]; check/hold work, first pass finds widths; only with adequate C proceed to FullHold, Stage second pass and Commit. N is reserved count, not all physically executed actions; actual subtract steps can be skipped. |
| 10A | Incomplete, keep earlier correct complete lines, omit unmakeable line and all later lines, no whole projection; diagnose limit outside record, nonzero exit, no agreement. E224 “writes neither the line that it can't make nor any later one” and “never counts as agreement.” |
| 10B | Incomplete, no projection, nonzero exit; previous whole lines still checked. E224. The diagnostic is required in general, but inability to report it due to exhausted storage is not explicitly exempted (see 15B). |
| 10C | If still able to choose, exit neither 0 nor 2. E224 “A build that can still choose it takes neither 0 nor 2”. Other nonzero code not specified. |
| 11A | Possible storage-exhaustion incomplete run, *not evidence* that document was refused; E224 “If storage runs out before that ... also 2 ... an exit 2 without a message about the document doesn't show that the document was refused.” |
| 11B | Document error exit 2 and no record line (E17,67); distinguish by proper document message, which for malformed Text/White space uses the frozen INPUT byte rule. |
| 11C | Wrong behavior: if able to select exit, limit outcome must use neither 0 nor 2 (E224); no document-error inference solely from this code. |
| 12A | Wrong complete line is a difference, even if later run is incomplete; no agreement. E224 “each whole line ... must be that of the expected record, and a line that differs is a difference.” |
| 12B | No agreement, just ten individually matching whole lines; E224 “An incomplete run never counts as agreement.” |
| 12C | Prior complete lines individually agree, no whole-run agreement. The partial line isn't a whole line to compare; E224 explicitly checks each whole line and says incomplete runs write neither their unmakeable line nor later ones. A deliberately emitted partial line is not authorized; torn output owing to abrupt exhaustion is not separately specified as a comparison category. |
| 13A | Work refusal precedes result-length limit at same event. E224 “comes after every refusal”; use ordinary refusal record, not incomplete result-length outcome if other record/storage limits permit. |
| 13B | Stop at hold takes precedence over a result-length cap: E224 explicit order; E217 FullHold then HostStop and Release; no Stage/Commit. |
| 13C | Result-length cap takes precedence over stop at commit (E224); incomplete, no paid commit-stop line/projection. |
| 14A | Release WorkHold; incomplete run, not an allowance refusal. E226 “after the WorkHold, when c isn't known yet ... hold is released and the run is incomplete.” |
| 14B | Buffer absence may come before construction refusal even if C in fact insufficient, because c not known before first pass; release and incomplete. E226 “can come before a refusal for construction”. |
| 14C | Buffer absence may come before scheduled hold stop, which would require FullHold; release WorkHold and incomplete. E226, E217 “after FullHold.” |
| 15A | Outside the record report the specific limit met and site and visit. Omit offending and later lines and exit nonzero, not 2 if able to choose. E224 “It says outside the record which limit it met, and at which site and visit if it stands at an event.” |
| 15B | The diagnostic obligation is literally stated even here; no explicit exception for inability to output diagnostic, no fallback destination or substitute. Exit may still be any nonzero including 2 if storage ran out before choosing; no document-refusal inference without document message. E224. Distinguish this unresolved reporting feasibility from the express exit exception. |
| 15C | Not permitted. E224 “A limit is never told as a refusal for work or construction.” Physical limits are not edition rules and cannot become reference allowances. |

## Residual points

The page separates input member traversal from serialized record order (3A/B), and fixes the bound diagnostic source without providing its bytes in this packet (1B). Storage exhaustion with no diagnostic capacity (15B) leaves no explicit diagnostic exception or fallback. The complete-prefix comparison rule is clear for 12C but does not itself license intentionally publishing a partial line. All other answers follow directly from the page's intended proposed rules.
