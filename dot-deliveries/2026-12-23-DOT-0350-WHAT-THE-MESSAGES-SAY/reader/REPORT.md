# Frozen page-only reader 0350
Copied page and healthy example before reading; hashes were 4013077eb87bcb3f4fec36d985dcca8e1c00d3a4dcaa10729fae2af5c5ce2a3f and ac77b496705eaafa0769587d2133482c53cf64cdc6427af2231987fb1a68b6df respectively. Did not inspect author experiments or reports. PREDICTIONS.json and inputs frozen in PREDICTIONS.sha256 before evaluator output. Linux evaluator operated under flock on loom-workshop-r5/build.lock, 1 GiB RLIMIT_AS and per-child 5s timeout. Parent provided launch arguments after freeze (page lacks complete command); initial two CLI probes indicated missing argv[2]/argv[3] and were transport-only. Healthy control returned order.0(⟨⟩).

| Mistake | Actual outcome and exact diagnostic excluding newline | Page utility / prediction |
|---|---|---|
| offred typo | 2: program: unknown member offred at /offred | Family and path correct by analogy. |
| remove root | 2: program: definition d has either a root site or a list of rules at /program/definitions/d/root and /program/definitions/d/rules | Predicted missing member root, wrong family; still repaired by restoring root, and exact diagnostic explains alternative. |
| grant C string | 2: program: expected a natural at /grant/C | Correct from budget row. |
| negative C | 2: program: start document: unexpected byte at byte 329 (/grant/C) | Correct from grammar row. |
| leading zero C | 2: program: start document: noncanonical natural at byte 330 (/grant/C) | Correct from grammar row. |
| extra comma | 2: program: start document: expected '"' at byte 333 (/grant) | Correct family/path from other-families paragraph. |
| pool v3 string | 2: program: unknown pool entry form at /pool/v3 | Correct by analogy. |
| literal V3 instead of v3 | 2: program: literal outside the pool at d.n2 at /program/definitions/d/sites/n2/1 | Correct by analogy. |
| root n9 | 2: program: unknown site d.n9 at /program/definitions/d/sites/n9 | Correct meaning and named-missing-site path, not literal wording 'unknown root site'. |
| h9 offered | 0: pre-entry admission report cause and detail unadmitted-handle | Correct outcome from 'not a tool error'. Full record in RUNS.json. |

All ten repairs applied to the mutated input, verified JSON equal to the healthy template and executed separately; 10/10 exit 0 with identical result order.0(⟨⟩). One family prediction wrong, one exact diagnostic wording weaker than page's paraphrase. No timeout. Recommendation: add an actual root-versus-rules diagnostic, say 'unknown site d.n9' instead of 'unknown root site' in the existing note, and give complete launch command for the template including byte length. No human-user study or installed acceptance claimed.
