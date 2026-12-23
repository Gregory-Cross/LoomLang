# Independent desk review (blind judgments)

I read only EDlTION.md (E3-a–g, especially b,c,e) and decoded the sampled requests from requests.jsonl. Before reading the label index I selected the lowest SHA-256(request ID UTF-8) values separately by P/X/U prefix, 8/10/2. I used Python only to sort/decode/display the supplied bytes; I did not execute the author checker or a Loom program. RIGHT below means the checked visible clauses agree; not independent complete byte proof, validator, or acceptance. The referenced REF and descriptor are not among my allowed inputs.

| ID | Blind judgment | Independently derived reason |
|---|---|---|
| P-R-R15-N-linked-exact | RIGHT | entry then each of two equal literal positions individually pays 1, then one call pays 1; constructor head rejects natural 7 at parameter 1; no body; failure arguments [7,7] must both be projected, and selected call debit [1,0], availability [96,30]. The two accesses have distinct failure_argument indices. E3-b,c,e. |
| P-R-R24-N-linked-exact | RIGHT | entry, arg literal and call to g pay 3; g's constructor head rejects 7 at parameter 1. Neither later main.x2 nor enclosing main.c is reached; nearest failure g [7], selected debit [1,0], availability [97,30]. E3-b,c,e. |
| P-N034 | WRONG | Catalogue contains v0=0. E3-c explicitly seeds every catalogue natural and requires the canonical-zero name. At record line 4, d.n1's Stage/Commit of sub(1,1) instead assigns [formed,1] to zero, and later d.n7 assigns [formed,2] to the same value rather than a hit. The first discrepancy is d.n1 publication identity despite correct debit [23,1]; subsequent fresh ordinals are shifted. E3-c. |
| P-S08-compare-linked-exact | RIGHT | pair and one are obtained, wrong-kind compare contributes 1+1+1 = 3 work, zero construction, admitted none. Prefix 3, final W 94 and C 20, selected debit [3,0]. E3-b,e. |
| P-R-R10-D-linked-exact | RIGHT | entry + three reads + one call exhaust W=5. Rule 0 rejects third argument (natural, non-case), discarding two tentative bindings. Rule 1 selected, b1 local read costs 1 but refuses at W=0. Selected call retains [1,0], [0,30]. E3-b,c,e. |
| P-R-R07-S-linked-exact | RIGHT | entry + literal pay 2; scheduled hold at main.c preserves full hold [1,0] then releases, no rule-selection, no debit or activation commit; available [98,30], selected debit [0,0], cause review-stop. E3-e. |
| P-S05-sub-ordinary | RIGHT | wrong-kind subtraction of case none and natural width 1 costs [3,0] after first 3 one-work events; returns admitted none, ordinary contains no selected debit or available. E3-b,e. |
| P-R-R12-R-ordinary | RIGHT | grant W=4 consumed by entry and 3 reads; call requested [1,0] refuses with run prefix 4, following unreached matcher line with ready arguments, no callee activation; ordinary work stop. E3-b,c,e. |
| X-order-006 | WRONG | First record is main.p Commit ordinal 2; entry Commit ordinal 1 is line 3. Entry must precede every activation. E3-b. |
| X-doubled-021 | WRONG | lines 2 and 3 duplicate Commit ordinal 2 at main.s4 visit 1/prefix before 1; each committed event advances prefix. Same occurrence first visit cannot be emitted twice. E3-b,e. |
| X-name-019 | WRONG | main.s4 Stage assigns formed 2 while the joint Commit publishes formed 1 for the same result; no prior miss before first addition and first miss must be formed 1. E3-c,e. |
| X-cutoff-024 | WRONG | terminal public line lacks required final LF; E3-d/e byte convention. |
| X-ending-013 | WRONG | schedule cause scheduled-test but public stop says different-cause. E3-e must copy exact supplied cause. |
| X-missing-037 | WRONG | line 2 prefix-before 2 following entry's prefix-after 1; missing paid operand before main.s3; cannot count missing publication as complete. E3-b,e. |
| X-missing-008 | WRONG | entry then analysis-enter then main.s formation with prefix-before 2: missing main.p required obtained payload event (would commit ordinal 2), so formation quote lacks its preceding paid source. E3-b, c. |
| X-order-022 | WRONG | main.s4 Commit ordinal 2 appears before entry ordinal 1. E3-b. |
| X-visit-032 | WRONG | actual first entry says visit 2; entry occurs once, first visit is 1. E3 introduction/e. |
| X-order-030 | WRONG | line 1 main.s2 Commit ordinal 2 precedes line 2 entry Commit ordinal 1. E3-b. |
| U-012 | UNKNOWN | Program and supplied purported trace can support a result, not programmer intent; E3 gives execution/observation rules, not mental-state evidence. |
| U-017 | UNKNOWN | A supplied trace and page establish no independent evidence actual machine execution occurred; E3-e demands bound offer, image, build, comparison, complete publications and cleanup evidence. |

Blind judgments frozen before label index opened. Totals RIGHT 7, WRONG 11, UNKNOWN 2.

## Unblinding

The pre-unblinding report SHA-256 was b1cc755e9faaae9b4cb1c982a9167c4de0a975e2401ecf300e9b1d3057893848. Index expected 8 right/10 wrong/2 unknown; 19/20 agreement. All 10 wrong and both unknown agreed; 7/8 indexed positives agreed. The disagreement P-N034 is an indexed 0307 source record, not a planted fault according to the index. It visibly contradicts E3-c's seeded canonical zero and durable interning, so I retain WRONG under the page's rules. E3-a also says E3 never reinterprets a legacy stream. Do not claim 20/20 or treat provenance as a proof of agreement. The label could be valid for an expressly old-edition question, but the supplied question is 'record', and the supplied profile names a3b-pair. The source edition descriptor and detailed historical mapping have not been read; the visible E3 contradiction stands.

This sample is selected by strata, not a random estimate of overall population accuracy. No byte-level full judgment for any of the RIGHT samples is claimed.

## Subsequent scope clarification (not part of blind reading)

After unblinding, the parent supplied the card's explicit, decided new naming rule: the k-th value formed in a run receives value k even when equal to an earlier value or one supplied by the document; no interned; K0/H0 are labels only. Corpus records are separately translated expected records, not live legacy reinterpretations. This changes the operative identity premise; it is not the literal E3-c page rule I was originally allowed to read.

On that supplied override, **P-N034 is RIGHT**: the first and second sub(1,1) yield formed 1 and formed 2 even though both are zero and v0 is supplied; equal/order formation is 3, addition 4 and tuple 5. The paid pairs/return were already consistent. My earlier contradiction was exactly the identity premise now overridden. X-name-019 is still WRONG: the first formation's Stage claims formed 2 and Commit publishes formed 1. That contradicts the ordinal and Stage/Commit agreement even without interning. All other sampled judgments use execution, meter, terminal, observation, ordering or external-evidence clauses unaffected by this stated override.

Thus under the clarified card rule, all 20 sample judgments agree with indexed labels (8 RIGHT, 10 WRONG, 2 UNKNOWN). Retain the original frozen 19/20 result as the record of the narrower page-only audit. The corrected claim is conditional on the supplied scope clarification; it is not an E3 unmodified agreement claim or full-byte proof.
