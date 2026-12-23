# Blind reader 1 — 45 situations
Read only reader-only/SITUATIONS.md and its four page files; all five listed SHA-256 checks passed. No external text consulted. These answers concern the proposed freeze, not adoption (EDITION.md 3: "Nothing here is adopted yet"). E3 and INPUT are cited but not included in reader-only; I do not infer their unquoted content.

| ID | Required behavior and operative passage |
|---|---|
| 1A | Use exactly frozen INPUT bytes, not the newer hyperlink target. E4-a 21–28: "Each counts with exactly the bytes named here, whatever stands under its path later"; INPUT row says "only which byte a refusal of a wrong text names" and identifies historical commit. |
| 1B | Check SHA-256 equals 628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3 and apply INPUT only to the byte of text/whitespace refusal. E4-a 28,67. Correct hash identifies edition bytes; does not itself decide which byte. |
| 1C | No. E4-a 21–28 exact bytes, not live path. Retrieve correct bytes or rule application unavailable; don't use differing file as authoritative. E4-a 32: report source differences. |
| 2A | Yes, for imported E3 rules subject to E4 changes. E4-a 36: "'both profiles' ... include a4-pair". |
| 2B | Interpret as neither of the original two nor a4-pair for the imported rules: E4-a 36 "'Neither E3 name' include a4-pair". |
| 2C | Yes: E4-a 36 "what E3 says for a3b-pair alone holds for a4-pair too"; E3-f and rest of E3-g remain E3-only. |
| 3A | Preserve z,a in written member order. E4-a 43: "The written order of members is preserved as before". Not assertion that output records preserve input order. |
| 3B | Sorting the two written input orders into a single order is not authorized by that reader rule; preserve each order. E4-a 43 same words. |
| 3C | Duplicate member is document error, exit 2, no line: E4-a 60 "No object has a member twice, at any depth"; 67 "A breach is a document error: exit 2, no line." INPUT fixes diagnostic byte for Text breaches. |
| 4A | Allowed if both names exist in pool (other start conditions aside). E4-a 63 "builtin_pool is a list of labels of the pool, whatever their values". |
| 4B | Allowed: E4-a 63 "a label may stand in it more than once". |
| 4C | Document error: 63 requires "labels of the pool"; 67 breach exit 2 no line. No missing label exception stated for builtin_pool. |
| 5A | Accepted by this grant-type check: E4-a 60 "A number is written in decimal without a sign, a fraction, an exponent or a leading zero"; 63 "W and C are numbers". |
| 5B | Null is JSON text allowed generally but not a number for W. E4-a 63 "W and C are numbers"; 67 breach document error, exit 2/no line. |
| 5C | W absent is a ground, not a document error. E4-a 62 "if one is missing, that is a ground (E3-d)"; 17 "exactly one gives a report and exit 0, several give exit 2." First check document E4-d 204. |
| 6A | Entry must have root, so document error. E4-a 65 "The entry has a root and exactly one parameter"; 67 exit 2/no line. |
| 6B | Document error for parameter count: same 65,67. Ordinary nonentry definitions can have more parameters but entry cannot. |
| 6C | Meets entry shape constraint (not whole-start admissibility), 65 "The entry has a root and exactly one parameter". |
| 7A | Not allowed, document error: E4-a 65 "Each site is written at one place only ... or as the child of one site"; exception only the two operands of one prim. 67. |
| 7B | Allowed: E4-a 65 "the two operands of one prim may be the same site"; E4-b 105 "evaluated and paid twice ... a visit of its own"; reading gives same name twice, formation gives two names. |
| 7C | Not allowed: E4-a 65 "as the body of one rule"; rule body reused as a second body breaches one place only. 67 exit 2/no line. |
| 8A | Short row because positive divisor and a<b; q=0,r=x. Three fresh values, quotient then remainder then tuple, even if r equals operand. E4-b 90; E4-c 194 "form them in one Commit"; 198 "There is no look-up of equal contents." |
| 8B | Both q=0,r=0 are separately formed zeros taking next two formed numbers; tuple third. E4-c 194 order; 198 "A formed zero is [formed,k], also if the pool has a zero." Standing zero only division *by zero*. |
| 8C | Each Commit advances formation counter 3; first k,k+1,k+2; second k+3,k+4,k+5 if no intervening formations. E4-c 194; 196 event without commit takes no number. |
| 9A | No claim of exact executed step count for short. E4-b 84 "for divmod.short and divmod.zero the price is more than they need"; DIVISION §3 same. Pay fixed w=a+b+3(a+4)+8p, c=a+4 (DIVISION §1). |
| 9B | Yes if allowance fits and no earlier stop. E4-b 103 zero mark decides for width1; row 89 w=a+b+4,c=3; paired row 113 Quote, PairCheck, FullHold, Stage, Commit. E4-b 117 insufficient allowance refusal; not zero cost. |
| 9C | For positive divisor a≥b funded row quote w from headers; WorkHold, first pass determines widths, then FullHold and second pass if c≤C. E4-b 91,111,119; DIVISION §1 "first finds the widths ... second ... only if c ≤ C". Reserve exactly N scheduled actions even skipped; §2 theorem 4 "Exactly 2B(K−ones(q)) ... are skipped". w also includes other positive terms; exact executed action count can be smaller. |
| 10A | Incomplete, no offending line/newer or whole projection, prior lines retained. E4-e 224 "writes neither the line that it can't make nor any later one"; report limit/site/visit, nonzero exit (not 2 if choose). Earlier agreeing lines not agreement. |
| 10B | Storage limit means incomplete, no whole projection, prior whole lines retain expectedness; E4-e 224 same. Nonzero exit, if can't choose also 2. If no room for diagnostic, see 15B. |
| 10C | Neither 0 nor 2: E4-e 224 "A build that can still choose it takes neither 0 nor 2." |
| 11A | Exit 2 possible if storage exhaustion before exit choice; no proper document message means this does not establish document refusal. E4-e 224 exactly: "an exit 2 without a message about the document doesn't show that the document was refused." Incomplete not agreement. |
| 11B | Document error exit 2 and no line as required E4-a 67; message must satisfy INPUT byte for Text/White space, other places/words not fixed. Exit 2 alone is not uniquely document error because grounds/screen/storage also possible. |
| 11C | Nonconforming exit choice: E4-e 224 "A build that can still choose it takes neither 0 nor 2." Known cap and choice available => choose other nonzero. |
| 12A | Whole wrong line counts as a difference even if run incomplete. E4-e 224: "each whole line ... must be that of the expected record, and a line that differs is a difference." |
| 12B | Ten agreeing complete lines are prefix corroboration only, no agreement of runs. E4-e 224 "An incomplete run never counts as agreement." |
| 12C | Incomplete, not agreement; earlier complete lines may match. E4-e 224 "each whole line" requirement; partial line not a whole-line discrepancy by that sentence. If partial bytes were emitted, text says write neither the line that cannot be made nor later one; it doesn't separately say whether an interrupted partial write is counted as difference or prohibited emission. Distinguish incomplete from successful byte equality. |
| 13A | Work refusal wins over result-length cap, E4-e 224 "A limit on the length of a result comes after every refusal"; normal refusal projection if available, exit 0 E4-e 222. |
| 13B | Hold stop wins over result-length cap. E4-e 224 limit "after ... a stop before the quote or at hold of the same event"; not general storage exhaustion priority. |
| 13C | Result-length cap wins over stop at commit, E4-e 224 "before a stop at its commit"; incomplete, no whole projection. |
| 14A | After WorkHold, release it; incomplete. E4-e 226 "when c isn't known yet ... the hold is released and the run is incomplete". No alternative tariff or refusal. |
| 14B | Buffer shortage can occur before construction refusal, so if it occurs at stated point release and incomplete; do not fabricate measured c/deficit. E4-e 226 "before a refusal for construction". |
| 14C | Buffer shortage can occur before stop at hold; in this situation before c known, release/incomplete. E4-e 226 "before a stop at hold of the same event." The result-length cap order isn't storage ordering. |
| 15A | Report outside record named limit and known site/visit; no unmade line or later line, no whole projection; nonzero exit unlike successful run. E4-e 224 "It says outside the record which limit it met, and at which site and visit if it stands at an event." |
| 15B | E4-e 224 explicitly allows exit 2 if storage runs out before choosing exit; incomplete, not agreement. However the outside-record diagnostic requirement has no explicit waiver for insufficient storage to emit it. Thus actual impossible-diagnostic behavior unresolved: do not claim missing message establishes document refusal, and do not infer waiver beyond exit rule. |
| 15C | Forbidden: E4-e 224 "A limit is never told as a refusal for work or construction." A build limit is not an edition rule. |

## Ambiguities
43 clear answers in their stated situations; 12C explicitly lacks treatment of classification of partial emitted bytes (incomplete status still clear); 15B exit clause clear but diagnostic-impossibility case not explicitly waived. E4 text/whitespace diagnostic byte specifics depend on INPUT not supplied in blind folder, but provenance questions 1A–C are fully answered without it. Division short/zero fixed tariff and funded schedule reservation read from E4 operative text and DIVISION §1; the opening remark about exact count is not an enacted claim that all three rows equal executed action count, expressly contradicted by §3. No additional source sought.
