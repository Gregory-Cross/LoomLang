# 0486 independent page-only reader — frozen predictions

Read only the corrected 0430 `page/EDITION.md` (E4-a, b, c, d, e, g particularly), `page/MEMBERS.md` (line framing, pre-entry and public projection), `page/DIVISION-PRICE.md` (price and schedule), and `reference/ocaml/PROGRAM-INPUT.md` (document, reports, E3 specialization and transport). No author corpus, source implementation, or execution outputs consulted. These are predictions about the proposed E4 page, not adopted compiler behavior. E3-d is inherited but not directly provided in my reader inputs; use the exposed PROGRAM-INPUT account of that inheritance, and mark uncertainty when it does not settle a question.

## Shared baseline

Use this plain complete document unless modified. Command key `reader0486/baseline`; update start name and command key together for each test (unless a key mismatch is the test). Run separately under ordinary and linked-exact. Use complete profile support, adequate physical capacity, no accidental second ground. Natural widths are binary and zero has width one.

```json
{"batch":"reader0486","start":"baseline","context":{"admission":"A","admission_map":"AM","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"two":2,"three":3},"admissions":{"h":"two"},"offered":["h"],"grant":{"W":1000,"C":100},"declarations":{},"builtin_pool":[],"program":{"entry":"d","definitions":{"d":{"parameters":["x"],"sites":{"l":["local","d.x"],"r":["literal","three"],"m":["prim","mul",["l","r"]]},"root":"m"}}},"selection":["d","m",1]}
```

For this baseline: THREE preceding events (entry and two reads), then multiplication. a=b=2, R=4, p=4, T=32, gamma=16, w=56, c=3. Taken means executable purchase, not necessarily return: allowance cuts and scheduled interruption are still completed runs with a projection. Reported means single established pre-entry ground, one canonical line and no event or projection. Refused means invalid document/tool error, exit 2 and zero canonical lines in these pre-execution tests. Exit 0 is expected for taken/report (successful delivery assumed). Unknown means no justified precise disposition from page-only evidence. Do not substitute unknown with failure or a guessed ground.

## Twenty independently selected alterations (each starts afresh from baseline)

| ID | Alteration | Ordinary | Linked-exact | Reason / expected discriminating evidence |
|---|---|---|---|---|
| IR01 | Add top-level member `"divmod":null`. | Refused | Refused | E4-a explicitly excludes it; divmod is a prim operation, not a document field. |
| IR02 | Replace m by `["prim","mul",["l"]]`. | Refused | Refused | E4-a binary written form. Remove r site to avoid a separate unrooted-site violation. |
| IR03 | Replace m by `["prim","nand",["l","r"]]`. | Unknown | Unknown | E4-a lists exact seven operations, so cannot be taken; page-only account lacks exact distinction for entirely unknown prim name vs one well-formed missing-row report. |
| IR04 | Change profile to `a3b-pair`, retain mul. | Refused | Refused | E4-a directly says one of seven names under a3a/a3b stays a document error, not a normal missing-row report. |
| IR05 | Replace pool three by `["natural",3,"101"]`. | Taken; return 10 | Taken; return 10 | Exactly three low-to-high digits, high one, i.e. five. E3 natural encoding; E4 MEMBERS confirms orientation. |
| IR06 | Replace pool three by `["natural",3,"100"]`. | Refused | Refused | Width 3 claims high one but last character zero; the claimed natural is noncanonical. PROGRAM-INPUT E3. |
| IR07 | Replace pool three by `["natural",2,"111"]`. | Refused | Refused | Declared width is 2 but supplied length 3; reader/decoder error. |
| IR08 | Remove grant C alone (grant object only W=1000). | Reported | Reported | Missing required grant is one configuration ground; E3-d inherited. |
| IR09 | Change W to 0, keep C=100. | Taken; entry refusal | Taken; entry refusal | Zero is present, not a missing grant; entry costs one work, no construction; linked selection m uncommitted gives debit [0,0], available [0,100]. |
| IR10 | Selection only `["d","m",0]`. | Taken; 6 | Reported | Observer selection field is distinct from schedule. Linked zero visit alone is a configuration ground; ordinary ignores selection identity and visit. |
| IR11 | Selection only `["d","absent",0]`. | Taken; 6 | Refused | Unknown selected occurrence and zero visit are two independently counted grounds (PROGRAM-INPUT reports explicitly gives this example). |
| IR12 | Selection `["d","m",999999999999999999999999]`. | Taken; 6 | Taken; 6, selected debit [0,0], available [941,97] | Selection visit may exceed machine integer; never-reached valid positive visit buys zero. Baseline 1+1+1+56=59 work, 3 construction. Physical limitation reporting may make implementation incomplete but not a semantic ground. |
| IR13 | Schedule `{"selection":["d","m",0],"after":"hold","cause":"test"}`. | Refused | Refused | Unlike observer selection, E4-e explicitly treats schedule visit zero as document error. |
| IR14 | Schedule `{"selection":["d","m",2],"after":"hold","cause":"test"}`. | Taken; 6 | Taken; 6 | Valid positive visit not reached, so schedule has no effect. |
| IR15 | Schedule `{"selection":["d","m",1],"after":"stage","cause":"test"}`. | Refused | Refused | E4-e has exactly before-quote, hold, commit; Stage isn't one. |
| IR16 | Change m to `["prim","mul",["l","l"]]`; remove r. | Taken; 4 | Taken; 4 | E3 tree rule permits repeated child only inside a prim's two positions; E4-b each reach anew. l has visits 1 and 2, exactly two reads even though same input name. |
| IR17 | Change m to `["tuple",["l","l"]]`; remove r. | Refused | Refused | E3 tree rule despite reserved roots; sole sharing exception is two positions of one prim, not tuple. |
| IR18 | Change m to `["prim","divmod",["l","r"]]`; change pool three to 0 (no other zero). | Taken; tuple (0,2) | Taken; [7,3] selected debit | Divisor width 1, zero mark; zero row has w=a+b+4=7, construction 3. Form tuple only, use canonical zero and input ref in slots; Stage has no digit_ranges member. |
| IR19 | Change m to `["prim","divmod",["l","r"]]`; change pool three to 1; schedule hold at m visit 1. | Taken; interruption test | Taken; interruption test, selected debit [0,0], available [997,100] | Positive width-one divisor selects funded route. a=2,b=1, B=2,K=2,p=4,R=6,T=34,N=37, w=80,c=6 (q=2,r=0). WorkHold and FullHold then HostStop and Release full pair; no Stage/Commit/new names. Cause only in public stop. |
| IR20 | Add `"t":["tuple",["two"]]` to pool and set admissions h to t (keep m mul). | Taken; admitted none | Taken; [4,0] selected debit | E4 wrong kind isn't malformed arithmetic: tuple contribution one plus width(two? right three is 2) plus 1 gives 4; no digits read, no formed name. |

## Citations / limits

- E4-a, seven new names and exact old profile refusal; E4-b, operand order/prices/read ranges; E4-c, fresh names and canonical zero; E4-e, schedule and build limits.
- PROGRAM-INPUT, "What is a start, a report and a tool error" gives explicit one-ground vs many-ground split, ordinary selection behavior, zero visits, arity and tree restrictions; "E3 case formation and comparison" fixes plain unary entry, required builtin_pool, modes omitted, K0/H0, rooted compounds and unique content. "The document" says linked selection may exceed machine width.
- DIVISION-PRICE section 1 gives positive, short, zero prices; MEMBERS pre-entry and explicit nesting supplement fix wire shape; no exact fixture descriptor claimed.
- IR03 ambiguity is intentional. A candidate result of refused versus reported requires the missing exact syntax/ground clause or a documented interpretation. This document predicts classifications and limited discriminating fields only; not whole canonical records.

