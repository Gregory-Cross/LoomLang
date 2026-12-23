# Documents worth keeping as tests of edition 3

Made by `list.py` from KEEP-ALL-*.jsonl, which has each whole document, the full answer and the SHA-256 of both observers' output. Every line was measured on the reference evaluator here.
W and C are what is paid, paid is the number of paid events. A place is definition.site, visit.

| Card | Name | Ending | Result, message or cause | W | C | Paid | Place and point |
|---|---|---|---|---:|---:|---:|---|
| 0284 | add-carry-into-second-limb | return | 4294967296 | 163 | 33 | 4 |  |
| 0284 | add-carry-through-three-limbs | return | 79228162514264337593543950336 | 423 | 97 | 4 |  |
| 0284 | add-equal-wide | return | 158456325028528675187087900670 | 522 | 97 | 4 |  |
| 0284 | add-wide-no-carry | return | 6442450944 | 202 | 33 | 4 |  |
| 0284 | add-wide-short-of-work | cut work |  | 3 | 0 | 3 | d.s0, 1 |
| 0284 | add-wide-short-of-construction | cut construction |  | 3 | 0 | 3 | d.s0, 1 |
| 0284 | sub-borrow-through-zero-limbs | return | 79228162514264337593543950335 | 426 | 96 | 4 |  |
| 0284 | sub-three-limbs-to-one | return | 1 | 365 | 1 | 4 |  |
| 0284 | sub-equal-width-to-low-limb | return | 1 | 361 | 1 | 4 |  |
| 0284 | sub-wide-floor | return | 0 | 524 | 1 | 4 |  |
| 0284 | sub-wide-short-of-construction | cut construction |  | 3 | 0 | 3 | d.s0, 1 |
| 0284 | compare-last-digit-of-97 | return | order.0(⟨⟩) | 431 | 2 | 4 |  |
| 0284 | compare-middle-limb | return | order.2(⟨⟩) | 303 | 2 | 4 |  |
| 0284 | compare-width-decides-at-limb | return | order.0(⟨⟩) | 104 | 2 | 4 |  |
| 0284 | compare-equal-wide | return | order.1(⟨⟩) | 427 | 2 | 4 |  |
| 0284 | length-of-wide-natural | return | option.0(⟨⟩) | 100 | 0 | 3 |  |
| 0284 | get-index-2^32 | return | option.0(⟨⟩) | 38 | 0 | 4 |  |
| 0284 | get-index-2^64 | return | option.0(⟨⟩) | 70 | 0 | 4 |  |
| 0284 | tuple-of-wide-naturals | return | ⟨79228162514264337593543950336,4294967296,79228162514264337593543950336⟩ | 235 | 4 | 5 |  |
| 0284 | case-of-wide-natural | return | option.1(79228162514264337593543950336) | 101 | 2 | 3 |  |
| 0284 | binary-spelling-33 | return | 4294967297 | 167 | 33 | 4 |  |
| 0284 | width-loop-2^64 | return | 65 | 25017 | 2672 | 713 |  |
| 0284 | list-walk-8 | return | list.1(⟨0,list.1(⟨1,list.1(⟨2,list.1(⟨3,list.1(⟨4,list.1(⟨5,list.1(⟨6,list.1(⟨7,list.0(⟨⟩)⟩)⟩)⟩)⟩)⟩)⟩)⟩)⟩) | 173 | 40 | 83 |  |
| 0284 | table-walk-3 | return | list.1(⟨0,list.1(⟨1,list.1(⟨2,list.0(⟨⟩)⟩)⟩)⟩) | 50 | 15 | 20 |  |
| 0285 | duplicate-member | refused | program: start document: repeated member batch at byte 19 (/batch) |  |  |  |  |
| 0285 | leading-zero | refused | program: start document: noncanonical natural at byte 251 (/pool/n) |  |  |  |  |
| 0285 | fraction | refused | program: start document: expected ',' or '}' at byte 251 (/pool/n) |  |  |  |  |
| 0285 | negative | refused | program: start document: unexpected byte at byte 250 (/pool/n) |  |  |  |  |
| 0285 | escape | refused | program: start document: escape sequences are not accepted at byte 10 (/batch) |  |  |  |  |
| 0285 | control | refused | program: start document: control byte in a string at byte 10 (/batch) |  |  |  |  |
| 0285 | invalid-utf8 | refused | program: start document: invalid UTF-8 at byte 10 (/batch) |  |  |  |  |
| 0285 | trailing-file-data | refused | program: start document: trailing bytes at byte 485 (<document>) |  |  |  |  |
| 0285 | excluded-admission_mode | refused | program: field outside a3a-pair at /admission_mode |  |  |  |  |
| 0285 | excluded-rule_mode | refused | program: field outside a3a-pair at /rule_mode |  |  |  |  |
| 0285 | excluded-guard_mode | refused | program: field outside a3a-pair at /guard_mode |  |  |  |  |
| 0285 | excluded-reading | refused | program: a start has the B8 pool or a B13 reading, not both at /reading |  |  |  |  |
| 0285 | excluded-fixture_key | refused | program: field outside a3a-pair at /fixture_key |  |  |  |  |
| 0285 | excluded-statement | refused | program: statement belongs to a start with a reading at /statement |  |  |  |  |
| 0285 | excluded-result_maps | refused | program: field outside a3a-pair at /result_maps |  |  |  |  |
| 0285 | excluded-unknown | refused | program: unknown member unknown at /unknown |  |  |  |  |
| 0285 | missing-batch | refused | program: missing member batch at /batch |  |  |  |  |
| 0285 | missing-context | refused | program: missing member context at /context |  |  |  |  |
| 0285 | missing-pool | refused | program: missing member pool at /pool |  |  |  |  |
| 0285 | missing-admissions | refused | program: missing member admissions at /admissions |  |  |  |  |
| 0285 | missing-offered | refused | program: missing member offered at /offered |  |  |  |  |
| 0285 | missing-grant | refused | program: missing member grant at /grant |  |  |  |  |
| 0285 | missing-declarations | refused | program: missing member declarations at /declarations |  |  |  |  |
| 0285 | missing-program | refused | program: missing member program at /program |  |  |  |  |
| 0285 | missing-selection | refused | program: missing member selection at /selection |  |  |  |  |
| 0285 | missing-builtin_pool | refused | program: expected reserved roots at /builtin_pool |  |  |  |  |
| 0285 | unknown-context | refused | program: unknown member z at /context/z |  |  |  |  |
| 0285 | missing-context-scope | refused | program: missing member scope at /context/scope |  |  |  |  |
| 0285 | unknown-descriptor | refused | program: unknown member z at /context/descriptors/z |  |  |  |  |
| 0285 | unknown-grant-member | refused | program: unknown member z at /grant/z |  |  |  |  |
| 0285 | unknown-program-member | refused | program: unknown member z at /program/z |  |  |  |  |
| 0285 | unknown-definition-member | refused | program: unknown member z at /program/definitions/d/z |  |  |  |  |
| 0285 | batch-type | refused | program: expected a string at /batch |  |  |  |  |
| 0285 | context-type | refused | program: expected a string at /context/program |  |  |  |  |
| 0285 | descriptor-type | refused | program: expected a string at /context/descriptors/hash |  |  |  |  |
| 0285 | export | refused | program: this increment defines export b only at /context/export |  |  |  |  |
| 0285 | scope | refused | program: this increment defines the serial root scope only at /context/scope |  |  |  |  |
| 0285 | grant-type | refused | program: expected a natural at /grant/W |  |  |  |  |
| 0285 | selection-shape | refused | program: expected 3 elements, found 2 at /selection/2 |  |  |  |  |
| 0285 | selection-visit-type | refused | program: expected a natural at /selection/2 |  |  |  |  |
| 0285 | offered-count | refused | program: this increment defines a unary entry with one offered handle only at /offered |  |  |  |  |
| 0285 | admissions-shape | refused | program: expected a string at /admissions/h |  |  |  |  |
| 0285 | reserved-shape | refused | program: expected an array at /builtin_pool |  |  |  |  |
| 0285 | dangling-admission | refused | program: admission to an unknown pool reference z at /admissions/h |  |  |  |  |
| 0285 | dangling-reserved | refused | program: unknown reserved root z at /builtin_pool/0 |  |  |  |  |
| 0285 | pool-shape | refused | program: expected an object at /pool |  |  |  |  |
| 0285 | pool-entry | refused | program: unknown pool entry form at /pool/n |  |  |  |  |
| 0285 | binary-zero-width | refused | program: empty natural backing at /pool/n/2 |  |  |  |  |
| 0285 | binary-length | refused | program: width differs from the supplied digit extent at /pool/n/1 |  |  |  |  |
| 0285 | binary-digit | refused | program: expected a binary digit at /pool/n/2/0 |  |  |  |  |
| 0285 | binary-high-zero | refused | program: noncanonical high zero at /pool/n/2/1 |  |  |  |  |
| 0285 | offroot-reference | refused | program: unknown pool reference q at /pool/z/1/0 |  |  |  |  |
| 0285 | offroot-cycle | refused | program: pool reference z holds itself at /pool/z/1/0 |  |  |  |  |
| 0285 | duplicate-content | refused | program: two pool references hold one natural: the pool is interned by content at /pool/z |  |  |  |  |
| 0285 | stored-case-shape | refused | program: expected a natural at /pool/z/3 |  |  |  |  |
| 0285 | declarations-container | refused | program: declarations is an object or a list of pairs at /declarations |  |  |  |  |
| 0285 | declaration-count | refused | program: expected a natural at /declarations/a |  |  |  |  |
| 0285 | choice-name-mark | refused | program: choice name a. has a mark of the printed form, one of . ( ) , ⟨ ⟩ at /declarations/a. |  |  |  |  |
| 0285 | entry-missing | refused | program: unknown definition z at /program/entry |  |  |  |  |
| 0285 | entry-nullary | refused | program: this increment defines a unary entry with one offered handle only at /program/definitions/d/parameter... |  |  |  |  |
| 0285 | definition-dot | refused | program: definition name "." at /program/definitions/. |  |  |  |  |
| 0285 | definition-empty | refused | program: definition name "" at /program/definitions/ |  |  |  |  |
| 0285 | both-root-rules | refused | program: definition d has either a root site or a list of rules at /program/definitions/d/root and /program/de... |  |  |  |  |
| 0285 | param-empty | refused | program: parameter name "" in d at /program/definitions/d/parameters/0 |  |  |  |  |
| 0285 | param-a.b | refused | program: parameter name "a.b" in d at /program/definitions/d/parameters/0 |  |  |  |  |
| 0285 | param-entry | refused | program: parameter name "entry" in d at /program/definitions/d/parameters/0 |  |  |  |  |
| 0285 | duplicate-params-unused | refused | program: repeated parameter in f at /program/definitions/f/parameters/1 |  |  |  |  |
| 0285 | site-entry | refused | program: site name "entry" in d at /program/definitions/d/sites/entry |  |  |  |  |
| 0285 | site-empty | refused | program: site name "" in d at /program/definitions/d/sites/ |  |  |  |  |
| 0285 | site-a.b | refused | program: site name "a.b" in d at /program/definitions/d/sites/a.b |  |  |  |  |
| 0285 | bad-root | refused | program: unknown site d.z at /program/definitions/d/sites/z |  |  |  |  |
| 0285 | site-cycle | refused | program: site d.x has two parents at /program/definitions/d/sites/x |  |  |  |  |
| 0285 | disconnected-site | refused | program: unreachable site in d at /program/definitions/d/sites/y |  |  |  |  |
| 0285 | unresolved-local | refused | program: unbound local d.q at d.x at /program/definitions/d/sites/x/1 |  |  |  |  |
| 0285 | missing-literal | refused | program: literal outside the pool at d.x at /program/definitions/d/sites/x/1 |  |  |  |  |
| 0285 | nullary-call | refused | program: argument count at d.x at /program/definitions/d/sites/x/2 |  |  |  |  |
| 0285 | unknown-node | refused | program: unknown site form at /program/definitions/d/sites/x/0 |  |  |  |  |
| 0285 | divmod | refused | program: unknown E3 primitive at /program/definitions/d/sites/x/1 |  |  |  |  |
| 0285 | wrong-node-arity | refused | program: expected 2 elements, found 1 at /program/definitions/d/sites/x/1 |  |  |  |  |
| 0285 | too-many-pattern-children | refused | program: a constructor pattern in f holds more than one subpattern at /program/definitions/f/rules/0/patterns/... |  |  |  |  |
| 0285 | pattern-name-dot | refused | program: pattern variable name "a.b" in f at /program/definitions/f/rules/0/patterns/0/1 |  |  |  |  |
| 0285 | schedule-unknown | refused | program: no priced event at d.z at /context/schedule/selection/1 |  |  |  |  |
| 0285 | schedule-visit-zero | refused | program: a scheduled visit is positive at /context/schedule/selection/2 |  |  |  |  |
| 0285 | schedule-phase | refused | program: expected before-quote, hold or commit at /context/schedule/after |  |  |  |  |
| 0285 | schedule-cause | refused | program: expected a string at /context/schedule/cause |  |  |  |  |
| 0285 | analysis-unknown-choice | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | analysis-duplicate | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | analysis-range | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | analysis-coverage | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | empty-rule-list | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | rule-head-arity | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | rule-duplicate-var | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | rule-undeclared-choice | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | rule-alternative-range | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-01 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-02 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-03 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-04 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-05 | refused | program: the start has 3 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-06 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-07 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-08 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-09 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-10 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-11 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-12 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-13 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-14 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-15 | refused | program: the start has 3 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-16 | refused | program: the start has 3 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-17 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-21 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-22 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-23 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | ordinary-ignored-selection | return | 1 | 2 | 0 | 2 |  |
| 0285 | offroot-bad-choice-and-range | return | 1 | 2 | 0 | 2 |  |
| 0285 | empty-choice-name-zero-count | return | 1 | 2 | 0 | 2 |  |
| 0285 | unreached-schedule | return | 1 | 2 | 0 | 2 |  |
| 0285 | label-not-digest | return | 1 | 2 | 0 | 2 |  |
| 0285 | double-24 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | double-25 | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | object-order-preserved | return | 1 | 2 | 0 | 2 |  |
| 0285 | ambiguous-count-but-stored-range | refused | program: the start has 2 pre-entry faults; the pages fix no order among them, so no report is defined |  |  |  |  |
| 0285 | text/text cut in a string | refused | program: start document: unterminated string at byte 10 (/batch) |  |  |  |  |
| 0285 | text/member without colon | refused | program: start document: expected ':' at byte 9 (/batch) |  |  |  |  |
| 0285 | text/trailing comma | refused | program: start document: expected '"' at byte 485 (<document>) |  |  |  |  |
| 0285 | text/array without comma | refused | program: start document: expected ',' or ']' at byte 456 (/selection/0) |  |  |  |  |
| 0285 | text/half a null | refused | program: start document: expected null at byte 253 (/pool/n) |  |  |  |  |
| 0285 | text/65 open containers | refused | program: start document: nesting bound reached (reader tool limit) at byte 64 (/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/... |  |  |  |  |
| 0285 | text/context an array | refused | program: expected an object at /context |  |  |  |  |
| 0285 | text/no start | refused | program: missing member start at /start |  |  |  |  |
| 0285 | text/empty site | refused | program: missing form at /program/definitions/d/sites/x/0 |  |  |  |  |
| 0285 | text/else a number | refused | program: an else is a site or null at /program/definitions/d/sites/x/4 |  |  |  |  |
| 0285 | text/a rule without a body | refused | program: missing member body at /program/definitions/f/rules/0/body |  |  |  |  |
| 0285 | text/two equal tuples in the pool | refused | program: two pool references hold one value: the pool is interned by content at /pool/b |  |  |  |  |
| 0285 | text/no definitions | refused | program: no definition at /program/definitions |  |  |  |  |
| 0285 | text/the entry by rules | refused | program: the entry must be a definition with a root, not one by rules at /program/definitions/d/rules |  |  |  |  |
| 0285 | text/one handle offered twice | refused | program: a handle is offered twice at /offered/1 |  |  |  |  |
| 0285 | text/a call to a definition without parameters | refused | program: nullary call at d.x is outside the priced trial at /program/definitions/d/sites/x/2 |  |  |  |  |
| 0285 | text/two binders with one spelling | refused | program: the local f.r0.b0 at f.w is the written name of two binders in scope, a branch binder and a rule vari... |  |  |  |  |
| 0285 | text/schedule a list | refused | program: expected a schedule string or intervention at /context/schedule |  |  |  |  |
| 0285 | text/schedule another word | refused | program: this increment defines the schedule with no external interruption only at /context/schedule |  |  |  |  |
| 0285 | text/schedule with a member more | refused | program: unknown member z at /context/schedule/z |  |  |  |  |
| 0285 | text/schedule without a cause | refused | program: missing member cause at /context/schedule/cause |  |  |  |  |
| 0285 | text/a declaration of three | refused | program: expected 2 elements, found 3 at /declarations/0/2 |  |  |  |  |
| 0285 | near/a shared operand | return | ⟨2⟩ | 31 | 4 | 5 |  |
| 0285 | near/a mark that only looks like one | return | 1 | 2 | 0 | 2 |  |
| 0285 | near/a helper without parameters that nothing calls | return | 1 | 2 | 0 | 2 |  |
| 0285 | screen/add | refused | program: analysis as a live primitive operand at /program/definitions/d/sites/x |  |  |  |  |
| 0287 | LATER-add.wrong-kind-before-quote | stop |  | 12 | 0 | 10 | f.op, 2 before-quote |
| 0287 | LATER-add.wrong-kind-hold | stop |  | 12 | 0 | 10 | f.op, 2 hold |
| 0287 | LATER-add.wrong-kind-commit | stop |  | 15 | 0 | 11 | f.op, 2 commit |
| 0287 | LATER-sub.wrong-kind-before-quote | stop |  | 12 | 0 | 10 | f.op, 2 before-quote |
| 0287 | LATER-sub.wrong-kind-hold | stop |  | 12 | 0 | 10 | f.op, 2 hold |
| 0287 | LATER-sub.wrong-kind-commit | stop |  | 15 | 0 | 11 | f.op, 2 commit |
| 0287 | LATER-compare.wrong-kind-before-quote | stop |  | 12 | 0 | 10 | f.op, 2 before-quote |
| 0287 | LATER-compare.wrong-kind-hold | stop |  | 12 | 0 | 10 | f.op, 2 hold |
| 0287 | LATER-compare.wrong-kind-commit | stop |  | 15 | 0 | 11 | f.op, 2 commit |
| 0287 | LATER-case.form-before-quote | stop |  | 10 | 2 | 8 | f.op, 2 before-quote |
| 0287 | LATER-case.form-hold | stop |  | 10 | 2 | 8 | f.op, 2 hold |
| 0287 | LATER-case.form-commit | stop |  | 13 | 4 | 9 | f.op, 2 commit |
| 0287 | LATER-tuple.form-before-quote | stop |  | 10 | 2 | 8 | f.op, 2 before-quote |
| 0287 | LATER-tuple.form-hold | stop |  | 10 | 2 | 8 | f.op, 2 hold |
| 0287 | LATER-tuple.form-commit | stop |  | 13 | 4 | 9 | f.op, 2 commit |
| 0287 | LATER-get.inside-before-quote | stop |  | 12 | 0 | 10 | f.op, 2 before-quote |
| 0287 | LATER-get.inside-hold | stop |  | 12 | 0 | 10 | f.op, 2 hold |
| 0287 | LATER-get.inside-commit | stop |  | 15 | 0 | 11 | f.op, 2 commit |
| 0287 | LATER-get.outside-before-quote | stop |  | 12 | 0 | 10 | f.op, 2 before-quote |
| 0287 | LATER-get.outside-hold | stop |  | 12 | 0 | 10 | f.op, 2 hold |
| 0287 | LATER-get.outside-commit | stop |  | 15 | 0 | 11 | f.op, 2 commit |
| 0287 | LATER-get.wrong-kind-before-quote | stop |  | 14 | 0 | 10 | f.op, 2 before-quote |
| 0287 | LATER-get.wrong-kind-hold | stop |  | 14 | 0 | 10 | f.op, 2 hold |
| 0287 | LATER-get.wrong-kind-commit | stop |  | 19 | 0 | 11 | f.op, 2 commit |
| 0287 | LATER-length.tuple-before-quote | stop |  | 9 | 1 | 8 | f.op, 2 before-quote |
| 0287 | LATER-length.tuple-hold | stop |  | 9 | 1 | 8 | f.op, 2 hold |
| 0287 | LATER-length.tuple-commit | stop |  | 11 | 2 | 9 | f.op, 2 commit |
| 0287 | LATER-length.wrong-kind-before-quote | stop |  | 10 | 0 | 8 | f.op, 2 before-quote |
| 0287 | LATER-length.wrong-kind-hold | stop |  | 10 | 0 | 8 | f.op, 2 hold |
| 0287 | LATER-length.wrong-kind-commit | stop |  | 13 | 0 | 9 | f.op, 2 commit |
| 0287 | OPEN1-before-quote | stop |  | 4 | 0 | 4 | f.op, 1 before-quote |
| 0287 | OPEN1-hold | stop |  | 4 | 0 | 4 | f.op, 1 hold |
| 0287 | OPEN1-commit | stop |  | 7 | 2 | 5 | f.op, 1 commit |
| 0287 | OPEN2-before-quote | stop |  | 6 | 0 | 6 | g.op, 1 before-quote |
| 0287 | OPEN2-hold | stop |  | 6 | 0 | 6 | g.op, 1 hold |
| 0287 | OPEN2-commit | stop |  | 9 | 2 | 7 | g.op, 1 commit |
| 0287 | OPEN3-before-quote | stop |  | 137 | 8 | 21 | f.op, 1 before-quote |
| 0287 | OPEN3-hold | stop |  | 137 | 8 | 21 | f.op, 1 hold |
| 0287 | OPEN3-commit | stop |  | 140 | 10 | 22 | f.op, 1 commit |
| 0287 | OPEN4-before-quote | stop |  | 82 | 5 | 14 | f.op, 1 before-quote |
| 0287 | OPEN4-hold | stop |  | 82 | 5 | 14 | f.op, 1 hold |
| 0287 | OPEN4-commit | stop |  | 85 | 7 | 15 | f.op, 1 commit |
| 0287 | NORULE-unscheduled | failure | {"held": [], "payload": {"arguments": [1], "definition": "r"}} | 3 | 0 | 3 |  |
| 0287 | NORULE-short-before-quote | stop |  | 2 | 0 | 2 | main.c, 1 before-quote |
| 0287 | NORULE-short-hold | cut work |  | 2 | 0 | 2 | main.c, 1 |
| 0287 | NORULE-short-commit | cut work |  | 2 | 0 | 2 | main.c, 1 |
| 0287 | NORULE-SUBJECT-before-quote | stop |  | 2 | 0 | 2 | main.c, 1 before-quote |
| 0287 | NORULE-SUBJECT-hold | stop |  | 2 | 0 | 2 | main.c, 1 hold |
| 0287 | NORULE-SUBJECT-commit | stop |  | 3 | 0 | 3 | main.c, 1 commit |
| 0287 | NORULE-SUBJECT-unscheduled | failure | {"held": [], "payload": {"arguments": [1], "definition": "r"}} | 3 | 0 | 3 |  |
| 0287 | NORULE-SUBJECT-short-before-quote | stop |  | 2 | 0 | 2 | main.c, 1 before-quote |
| 0287 | NORULE-SUBJECT-short-hold | cut work |  | 2 | 0 | 2 | main.c, 1 |
| 0287 | NORULE-SUBJECT-short-commit | cut work |  | 2 | 0 | 2 | main.c, 1 |
| 0287 | NORULE-SUBJECT-last-commit | stop |  | 3 | 0 | 3 | main.c, 1 commit |
| 0287 | M001 | stop |  | 3 | 0 | 3 | main.addA, 1 before-quote |
| 0287 | M002 | stop |  | 1430 | 211 | 63 | loop.stepA, 2 before-quote |
| 0287 | M004 | stop |  | 3 | 0 | 3 | main.addA, 1 hold |
| 0287 | M005 | stop |  | 1430 | 211 | 63 | loop.stepA, 2 hold |
| 0287 | M007 | stop |  | 299 | 65 | 4 | main.addA, 1 commit |
| 0287 | M008 | stop |  | 1726 | 276 | 64 | loop.stepA, 2 commit |
| 0287 | M010 | stop |  | 992 | 140 | 25 | main.wrong_add, 1 before-quote |
| 0287 | M013 | stop |  | 992 | 140 | 25 | main.wrong_add, 1 hold |
| 0287 | M016 | stop |  | 995 | 140 | 26 | main.wrong_add, 1 commit |
| 0287 | M019 | stop |  | 1046 | 142 | 45 | main.startLoop, 1 before-quote |
| 0287 | M020 | stop |  | 1754 | 278 | 69 | loop.jump, 2 before-quote |
| 0287 | M022 | stop |  | 1046 | 142 | 45 | main.startLoop, 1 hold |
| 0287 | M023 | stop |  | 1754 | 278 | 69 | loop.jump, 2 hold |
| 0287 | M025 | stop |  | 1047 | 142 | 46 | main.startLoop, 1 commit |
| 0287 | M026 | stop |  | 1755 | 278 | 70 | loop.jump, 2 commit |
| 0287 | M028 | stop |  | 984 | 138 | 20 | main.caseG, 1 before-quote |
| 0287 | M031 | stop |  | 984 | 138 | 20 | main.caseG, 1 hold |
| 0287 | M034 | stop |  | 988 | 140 | 21 | main.caseG, 1 commit |
| 0287 | M037 | stop |  | 1021 | 140 | 42 | main.initialOrder, 1 before-quote |
| 0287 | M038 | stop |  | 1738 | 278 | 66 | loop.nextMode, 2 before-quote |
| 0287 | M040 | stop |  | 1021 | 140 | 42 | main.initialOrder, 1 hold |
| 0287 | M041 | stop |  | 1738 | 278 | 66 | loop.nextMode, 2 hold |
| 0287 | M043 | stop |  | 1044 | 142 | 43 | main.initialOrder, 1 commit |
| 0287 | M044 | stop |  | 1761 | 280 | 67 | loop.nextMode, 2 commit |
| 0287 | M046 | stop |  | 598 | 130 | 9 | main.cmpC, 1 before-quote |
| 0287 | M047 | stop |  | 1728 | 276 | 66 | loop.nextMode, 2 before-quote |
| 0287 | M049 | stop |  | 598 | 130 | 9 | main.cmpC, 1 hold |
| 0287 | M050 | stop |  | 1728 | 276 | 66 | loop.nextMode, 2 hold |
| 0287 | M052 | stop |  | 898 | 132 | 10 | main.cmpC, 1 commit |
| 0287 | M053 | stop |  | 1752 | 278 | 67 | loop.nextMode, 2 commit |
| 0287 | M055 | stop |  | 1002 | 140 | 31 | main.wrong_compare, 1 before-quote |
| 0287 | M058 | stop |  | 1002 | 140 | 31 | main.wrong_compare, 1 hold |
| 0287 | M061 | stop |  | 1005 | 140 | 32 | main.wrong_compare, 1 commit |
| 0287 | M064 | stop |  | 979 | 138 | 18 | main.getF, 1 before-quote |
| 0287 | M067 | stop |  | 979 | 138 | 18 | main.getF, 1 hold |
| 0287 | M070 | stop |  | 983 | 138 | 19 | main.getF, 1 commit |
| 0287 | M073 | stop |  | 1015 | 140 | 39 | main.getOutside, 1 before-quote |
| 0287 | M076 | stop |  | 1015 | 140 | 39 | main.getOutside, 1 hold |
| 0287 | M079 | stop |  | 1019 | 140 | 40 | main.getOutside, 1 commit |
| 0287 | M082 | stop |  | 1007 | 140 | 34 | main.getWrong, 1 before-quote |
| 0287 | M085 | stop |  | 1007 | 140 | 34 | main.getWrong, 1 hold |
| 0287 | M088 | stop |  | 1010 | 140 | 35 | main.getWrong, 1 commit |
| 0287 | M091 | stop |  | 974 | 136 | 15 | main.lenE, 1 before-quote |
| 0287 | M094 | stop |  | 974 | 136 | 15 | main.lenE, 1 hold |
| 0287 | M097 | stop |  | 977 | 138 | 16 | main.lenE, 1 commit |
| 0287 | M100 | stop |  | 1011 | 140 | 36 | main.lenWrong, 1 before-quote |
| 0287 | M103 | stop |  | 1011 | 140 | 36 | main.lenWrong, 1 hold |
| 0287 | M106 | stop |  | 1013 | 140 | 37 | main.lenWrong, 1 commit |
| 0287 | M109 | stop |  | 2 | 0 | 2 | main.aone, 1 before-quote |
| 0287 | M110 | stop |  | 1404 | 210 | 59 | loop.oneN, 2 before-quote |
| 0287 | M112 | stop |  | 2 | 0 | 2 | main.aone, 1 hold |
| 0287 | M113 | stop |  | 1404 | 210 | 59 | loop.oneN, 2 hold |
| 0287 | M115 | stop |  | 3 | 0 | 3 | main.aone, 1 commit |
| 0287 | M116 | stop |  | 1405 | 210 | 60 | loop.oneN, 2 commit |
| 0287 | M118 | stop |  | 1 | 0 | 1 | main.ax, 1 before-quote |
| 0287 | M119 | stop |  | 1403 | 210 | 58 | loop.oldN, 2 before-quote |
| 0287 | M121 | stop |  | 1 | 0 | 1 | main.ax, 1 hold |
| 0287 | M122 | stop |  | 1403 | 210 | 58 | loop.oldN, 2 hold |
| 0287 | M124 | stop |  | 2 | 0 | 2 | main.ax, 1 commit |
| 0287 | M125 | stop |  | 1404 | 210 | 59 | loop.oldN, 2 commit |
| 0287 | M127 | stop |  | 301 | 65 | 6 | main.subB, 1 before-quote |
| 0287 | M128 | stop |  | 1405 | 210 | 60 | loop.stepN, 2 before-quote |
| 0287 | M130 | stop |  | 301 | 65 | 6 | main.subB, 1 hold |
| 0287 | M131 | stop |  | 1405 | 210 | 60 | loop.stepN, 2 hold |
| 0287 | M133 | stop |  | 596 | 130 | 7 | main.subB, 1 commit |
| 0287 | M134 | stop |  | 1428 | 211 | 61 | loop.stepN, 2 commit |
| 0287 | M136 | stop |  | 997 | 140 | 28 | main.wrong_sub, 1 before-quote |
| 0287 | M139 | stop |  | 997 | 140 | 28 | main.wrong_sub, 1 hold |
| 0287 | M142 | stop |  | 1000 | 140 | 29 | main.wrong_sub, 1 commit |
| 0287 | M145 | stop |  | 0 | 0 | 0 | main.entry, 1 before-quote |
| 0287 | M148 | stop |  | 0 | 0 | 0 | main.entry, 1 hold |
| 0287 | M151 | stop |  | 1 | 0 | 1 | main.entry, 1 commit |
| 0287 | M154 | stop |  | 901 | 132 | 13 | main.tupD, 1 before-quote |
| 0287 | M157 | stop |  | 901 | 132 | 13 | main.tupD, 1 hold |
| 0287 | M160 | stop |  | 973 | 136 | 14 | main.tupD, 1 commit |
| 0287 | M163 | stop |  | 988 | 140 | 21 | main.hg, 1 before-quote |
| 0287 | M166 | stop |  | 988 | 140 | 21 | main.hg, 1 hold |
| 0287 | M169 | stop |  | 989 | 140 | 22 | main.hg, 1 commit |
| 0287 | N01 | refused | program: unknown definition missing_definition at /program/definitions/missing_definition |  |  |  |  |
| 0287 | N06 | refused | program: no priced event at main.missing_occurrence at /context/schedule/selection/1 |  |  |  |  |
| 0287 | N11 | refused | program: no priced event at main.a at /context/schedule/selection/1 |  |  |  |  |
| 0287 | N16 | return | 18446744073709551619 | 1756 | 278 | 71 |  |
| 0291 | empty-tuple-taken-for-zero | report | {"observer": "ordinary", "report": {"category": "admission", "cause": "unadmitted-handle", "detail": "unadmitt... |  |  |  |  |
| 0291 | kind-ignored-case-tuple | return | 0 | 2 | 0 | 2 |  |
| 0291 | choice-ignored | return | 0 | 2 | 0 | 2 |  |
| 0291 | count-ignored | return | 0 | 2 | 0 | 2 |  |
| 0291 | number-ignored | return | 0 | 2 | 0 | 2 |  |
| 0291 | arity-ignored | report | {"observer": "ordinary", "report": {"category": "admission", "cause": "unadmitted-handle", "detail": "unadmitt... |  |  |  |  |
| 0291 | last-slot-ignored | return | 0 | 2 | 0 | 2 |  |
| 0291 | slots-as-a-set | return | 0 | 2 | 0 | 2 |  |
| 0291 | lowest-limb-only | report | {"observer": "ordinary", "report": {"category": "admission", "cause": "unadmitted-handle", "detail": "unadmitt... |  |  |  |  |
| 0291 | highest-limb-only | report | {"observer": "ordinary", "report": {"category": "admission", "cause": "unadmitted-handle", "detail": "unadmitt... |  |  |  |  |
| 0291 | binary-read-from-the-highest | refused | program: two pool references hold one natural: the pool is interned by content at /pool/b |  |  |  |  |
| 0291 | contents-after-all-walks | refused | program: two pool references hold one natural: the pool is interned by content at /pool/b |  |  |  |  |
| 0291 | values-before-cycles | refused | program: pool reference a holds itself at /pool/a/1/0 |  |  |  |  |
| 0291 | cycle-before-missing | refused | program: unknown pool reference z at /pool/a/1/0 |  |  |  |  |
| 0291 | shared-entry-taken-for-a-cycle | report | {"observer": "ordinary", "report": {"category": "admission", "cause": "unadmitted-handle", "detail": "unadmitt... |  |  |  |  |
| 0291 | offered-handle-required | report | {"observer": "ordinary", "report": {"category": "admission", "cause": "unadmitted-handle", "detail": "unadmitt... |  |  |  |  |
| 0291 | rotation-loses-a-child | return | 0 | 2 | 0 | 2 |  |
| 0291 | single-rotation-wrong-way | return | 0 | 2 | 0 | 2 |  |
| 0291 | find-goes-the-other-way | return | 0 | 2 | 0 | 2 |  |
| 0291 | labels-by-first-byte | return | 0 | 2 | 0 | 2 |  |
| 0291 | labels-by-signed-bytes | return | 0 | 2 | 0 | 2 |  |
| 0291 | missing-slot-then-cycle | refused | program: unknown pool reference z at /pool/a/1/0 |  |  |  |  |
| 0291 | cycle-then-missing-slot | refused | program: pool reference a holds itself at /pool/a/1/0 |  |  |  |  |
| 0291 | missing-slot-then-equal-values | refused | program: unknown pool reference z at /pool/a/1/0 |  |  |  |  |
| 0291 | equal-values-then-missing-slot | refused | program: two pool references hold one natural: the pool is interned by content at /pool/b |  |  |  |  |
| 0291 | cycle-then-equal-values | refused | program: pool reference a holds itself at /pool/a/1/0 |  |  |  |  |
| 0291 | equal-values-below-a-later-missing-slot | refused | program: two pool references hold one natural: the pool is interned by content at /pool/c |  |  |  |  |
| 0291 | equal-values-found-above-their-entry | refused | program: two pool references hold one value: the pool is interned by content at /pool/d |  |  |  |  |
| 0291 | shared-entry-by-two-ways | return | ⟨⟨0⟩,⟨0,0⟩⟩ | 2 | 0 | 2 |  |
| 0291 | equal-cases-off-every-root | refused | program: two pool references hold one value: the pool is interned by content at /pool/c |  |  |  |  |
| 0291 | sorted-labels-133 | return | 0 | 2 | 0 | 2 |  |
| 0292 | S015 | stop |  | 4 | 0 | 4 | main.inner, 1 commit |
| 0292 | S050 | stop |  | 9 | 0 | 9 | g.inner, 2 hold |
| 0292 | U017 | stop |  | 5 | 0 | 5 | f.again, 1 commit |
| 0292 | C001 | stop |  | 2 | 0 | 2 | main.use, 1 before-quote |
| 0292 | C005 | cut work |  | 2 | 0 | 2 | main.use, 1 |
| 0292 | RejectQ | stop |  | 5 | 0 | 5 | f.fv, 1 before-quote |
| 0292 | TwoK | stop |  | 3 | 0 | 3 | main.sub, 1 commit |
| 0292 | ArmInH | stop |  | 3 | 0 | 3 | main.arm, 1 hold |
| 0292 | JumpK | stop |  | 9 | 0 | 9 | f.again, 2 commit |
| 0292 | ArgSubH | stop |  | 2 | 0 | 2 | main.mk, 1 hold |
| 0292 | NestH | stop |  | 8 | 0 | 8 | f.t, 1 hold |
| 0292 | AddCH | cut construction |  | 5 | 0 | 5 | f.z, 1 |
