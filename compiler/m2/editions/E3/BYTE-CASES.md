# E3 R1 · Report and interruption trials

**INFERENCE · Desk checks only.** A locus identifies one fault position. A boundary is an instant at which an external cause may interrupt execution. byte-cases.json contains complete trial offers, the exact proposed single report lines, and for interrupted events the stop subobject, terminal key set, full-hold releases and exact linked projection lines. These are predictions for isolated differences. No private stream was captured. Extract each offer preserving member order and append LF.

## PROPOSED · Corrections to C839 after trying the cases

| Small case | Two possible readings | E3 clarification and basis |
|---|---|---|
| Report01 missing C | kind before export as in the table notation, or export first | Sort output keys recursively as REF 74 does. Use compact UTF-8 and one final LF as in REF emit. Keep PI 15 input order. |
| Repeated declaration and faulty case inside a literal tuple | A combined cause string, generic root, or an individual cause and literal locus | Use one actual cause and one locus kind. REF 2092–2103,2169–2188,2204–2210. The outer label and faulty label differ. |
| Stop01 before a plain call | Omit requested entirely or retain null, count the attempt as paid or leave the prefix unchanged | Keep REF 3655–3688 nulls and empty lists. Count Commits only. No assignment. |
| Stop05 at ruled hold | Outstanding zero after cleanup or full pair at the boundary, possibly an unreached line | Take the stop snapshot before release, release once, no matcher line. REF 3646–3651,3807–3817 and S3 B04/B08. |
| Stop08 at Add hold | Release work and construction separately or the full pair once | Preserve the funded sizing sequence, release only the final reservation. S3 A09 and B08. |
| Stop12 at tuple Commit | Separate interrupt event or sibling stop. Copy private stop into projection or only cause | One paid terminal, sample kept. Project cause alone. REF 3838–3844,5255–5279. |
| Stop04 with an uncovered ruled helper | Include plain definitions in coverage, include guard members or omit possible effects | Use the unguarded ruled-only manifest of REF 3534–3546,3565–3569. Reconstruct choices and logical labels under S3 A03/A07. |

## Reports

Each row has exactly one independently counted ground. Check the three selection faults under linked-exact. Ordinary ignores them. In the nested cases the path is [outer,bad]. The duplicate variable is inside the second parameter at depth one. The unused helper distinguishes a definition from an occurrence.

| Start | Observer | Cause | Locus |
|---|---|---|---|
| Report01 | ordinary | missing-required-grant | {"kind":"export","export":"b"} |
| Report02 | linked-exact | visit-zero | {"kind":"selection","selection":["d","n0",0]} |
| Report03 | linked-exact | unknown-occurrence | {"kind":"selection","selection":["d","absent",1]} |
| Report04 | linked-exact | structural-selection | {"kind":"selection","selection":["d","n0",1]} |
| Report05 | ordinary | unadmitted-handle | {"kind":"handle","admission_map":"MFail","offered":["h0"]} |
| Report06 | ordinary | built-in-choice-redeclared | {"kind":"declaration","declaration_position":1} |
| Report07 | ordinary | duplicate-choice-declaration | {"kind":"declaration","declaration_position":1} |
| Report08 | ordinary | choice-descriptor-outside-program | {"kind":"input","reference":"outer","handle":"h0"} |
| Report09 | ordinary | choice-descriptor-outside-program | {"kind":"literal","reference":"outer","definition":"d","occurrence":"n0","site":"d.n0"} |
| Report10 | ordinary | choice-descriptor-outside-program | {"kind":"builtin","reference":"outer"} |
| Report11 | ordinary | root-case-number-out-of-range | {"kind":"input","reference":"outer","handle":"h0"} |
| Report12 | ordinary | root-case-number-out-of-range | {"kind":"literal","reference":"outer","definition":"d","occurrence":"n0","site":"d.n0"} |
| Report13 | ordinary | root-case-number-out-of-range | {"kind":"builtin","reference":"outer"} |
| Report14 | ordinary | undeclared-choice | {"kind":"constructor","definition":"d","occurrence":"n0"} |
| Report15 | ordinary | case-number-out-of-range | {"kind":"constructor","definition":"d","occurrence":"n0"} |
| Report16 | ordinary | undeclared-analysis-choice | {"kind":"occurrence","definition":"d","occurrence":"n0"} |
| Report17 | ordinary | duplicate-branch-number | {"kind":"occurrence","definition":"d","occurrence":"n0"} |
| Report18 | ordinary | branch-number-out-of-range | {"kind":"occurrence","definition":"d","occurrence":"n0"} |
| Report19 | ordinary | incomplete-case-coverage | {"kind":"occurrence","definition":"d","occurrence":"n0"} |
| Report20 | ordinary | empty-rule-definition | {"kind":"definition","definition":"f"} |
| Report21 | ordinary | rule-head-arity | {"kind":"rule-head","definition":"f","rule":0} |
| Report22 | ordinary | duplicate-pattern-variable | {"kind":"rule-head","definition":"f","rule":0,"parameter_position":2,"payload_depth":1} |
| Report23 | ordinary | undeclared-pattern-choice | {"kind":"rule-head","definition":"f","rule":0,"parameter_position":1,"payload_depth":0} |
| Report24 | ordinary | pattern-alternative-out-of-range | {"kind":"rule-head","definition":"f","rule":0,"parameter_position":1,"payload_depth":0} |
| Report25 | ordinary | missing-operation-row | {"kind":"occurrence","definition":"d","occurrence":"n0"} |
| Report26 | ordinary | missing-operation-row | {"kind":"definition","definition":"f"} |

## Interruptions

All select d.n0 visit one, with no open subjects and no reading. The first two payments are entry and a read. Addition pays a second read. The plain call retains one unit for its skipped body. No ruled call reaches selection. At hold the reserved pair is restored before projecting. At commit the continuation does not execute.

| Start | Form | After | Commits | Paid | At stop outstanding | Selected | Available |
|---|---|---|---|---|---|---|---|
| Stop01 | plain | before-quote | 2 | [2, 0] | [0, 0] | [0, 0] | [2, 0] |
| Stop02 | plain | hold | 2 | [2, 0] | [1, 0] | [0, 0] | [2, 0] |
| Stop03 | plain | commit | 3 | [3, 0] | [0, 0] | [1, 0] | [1, 0] |
| Stop04 | ruled | before-quote | 2 | [2, 0] | [0, 0] | [0, 0] | [1, 0] |
| Stop05 | ruled | hold | 2 | [2, 0] | [1, 0] | [0, 0] | [1, 0] |
| Stop06 | ruled | commit | 3 | [3, 0] | [0, 0] | [1, 0] | [0, 0] |
| Stop07 | addition | before-quote | 3 | [3, 0] | [0, 0] | [0, 0] | [24, 1] |
| Stop08 | addition | hold | 3 | [3, 0] | [24, 1] | [0, 0] | [24, 1] |
| Stop09 | addition | commit | 4 | [27, 1] | [0, 0] | [24, 1] | [0, 0] |
| Stop10 | tuple | before-quote | 2 | [2, 0] | [0, 0] | [0, 0] | [3, 2] |
| Stop11 | tuple | hold | 2 | [2, 0] | [3, 2] | [0, 0] | [3, 2] |
| Stop12 | tuple | commit | 3 | [5, 2] | [0, 0] | [3, 2] | [0, 0] |
