SOURCE (peer tree plus repair A, before candidate; paths under compiler/m2/runtime). The table records explicit detection, not text recognition.
| Site | Kind | Owner | Test |
|---|---|---|---|
| a4_event.h:222 stage a4_printable | record-byte capacity (number cannot fit) | event node/assigned visit | record-bytes/second-visit |
| a4_event.h:248,253 reckon price | quote capacity | event | large shift |
| a4_event.h:257 reckon addition to spent | account capacity | event | account-limit |
| a4_event.h:270 division scratch allocation | division buffer | event | source mapping; allocation failure NOT RUN |
| a1_runtime.c:1278 retain_none;1300,1305,1308 arith | quote/account | e.i | source only |
| a1_runtime.c:1349 a1_space/size arithmetic | number width | e.i | source only |
| a1_runtime.c:1436,1439,1441 form;1469,1492,1497 compare and measured operations | quote/account | e.i | source only |
| a1_runtime.c:1620 entry/local/call charge | account | i | source only |
| a1_records.c:18 append, a1_record at 622 | record bytes | line binds event e.i and visits[e.i] before writes | record cap control |
| a1_analysis.h:21 subject_line (enter, select, cut) | record bytes | immutable open_subject site/visit | reduced outer-cut control |
| a1_rules.h:76 search_line | record bytes | caller site/assigned visit | source only |

INFERENCE: event_step increments FIRST(im,i) then copies assigned visit to visits[i], so line carries the assigned visit at construction, including repeated/shared counters. Open subject lines carry the saved visit, not current node. First limit latch fires at append overflow before any later fault or failed write. No text comparisons used. Run/line members conditional LOOM_A4 only, and capture still requires edition==4.

Excluded: pre-entry report and projection/reader output do not belong to a priced event; projection-depth/access bounds unrelated. Let extension has no visit or price; no synthetic visit assigned. Stack guard is controlled stop; schedule, refusal and pure WriteFile failure are not build limits. Allocation/realloc/holder/table/ordinal/generation/activation/formed/name/root/catalogue/parse bounds are not price/number/record-byte limits here; division scratch is the expressly requested exception. No attempt to classify failure by English string. Resource/fault/transport status logic unchanged. No generalized runtime diagnostic or changes to older profile structures.

UNSURE: full correspondence of every structural record to priced event needs review; rule search line's call visit used before body. No actual failed OS write combined with a limit, no allocation failure injection, no physical memory plants. Price/result-width overflow paths not comprehensively reached. In particular projection bytes and start record are omitted by narrowed priced-event scope; no claim their diagnostics satisfy a broader page interpretation.
