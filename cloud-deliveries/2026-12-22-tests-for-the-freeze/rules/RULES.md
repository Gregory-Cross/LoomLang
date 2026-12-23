# The sentences of EDITION.md and the documents that test them

Made by tools/build_set.py. L69.3 is the third sentence of line 69 of compiler/m2/editions/E3/EDITION.md (the file at commit 724fd4f). A document tests a sentence if it notices a planted fault that breaks it, or, marked *, if it was written for it and no fault could be planted. At most five documents are named. Where none is named, the reason stands there.

425 sentences: 284 tested, 141 can't be tested by a document.

The reasons:

- WORD: explains a word, a table head or how to read the page; it demands nothing of a run (20 sentences)
- SOURCE: names a source; what it demands is said by other sentences (11 sentences)
- OTHER: speaks of other editions, which this set doesn't run (the suites of run.py do) (5 sentences)
- BOUND: speaks of the descriptor file, which is bound outside the document; no start document holds it (7 sentences)
- FRAME: speaks of the image's frame, of its transport or of storage; the evaluator has none of these, and a document can't cause such a fault (10 sentences)
- INSIDE: orders steps inside one event that no canonical record shows; only a probe or the image's live record could (19 sentences)
- GUARD: asks for a check of the evaluator on itself; a sound evaluator never fails it, so no document can bring the case about (5 sentences)
- JUDGE: tells the reader of evidence what to bind or compare; it demands nothing of a run (30 sentences)
- FILES: speaks of named files of the edition; checked once by tools/facts.py, not by the set (30 sentences)
- PAST: historical text that another sentence replaces (4 sentences)


| Sentence | Text | Tested by, or why not | Faults |
|---|---|---|--:|
| L3.1 | **PROPOSED · Draft for review.** An edition pairs a set of starts with their execution and observation rules. | WORD |  |
| L3.2 | A descriptor is the finite data naming those rules. | WORD |  |
| L3.3 | A site is a written expression within a definition. | WORD |  |
| L3.4 | A visit counts reaches of one site across the run. | a-head-without-child-asks-for-the-empty-tuple, a-loop-that-ends, a-self-call-that-is-no-jump, a3a-runs-its-twelve-forms, names-of-values-in-the-document and 2 more | 3 |
| L3.5 | An activation is one invocation, including a replacement at a jump. | a-loop-that-ends, a-self-call-that-is-no-jump, names-of-formed-values-in-analysis-and-rules | 1 |
| L3.6 | A ticket distinguishes one live owner of a value. | INSIDE |  |
| L3.7 | A Commit publishes payment and its effect together. | WORD |  |
| L3.8 | A purchase fixes a start and one observer. | WORD |  |
| L3.9 | A projection is its terminal observation. | WORD |  |
| L7.1 | SOURCE · S3 R3 A01–05, B01–04 and B14 govern. | SOURCE |  |
| L7.2 | The descriptor's contract keys are line numbers in SPEC-A3-R3.md. | SOURCE |  |
| L7.3 | Read them with the corresponding tables there. | SOURCE |  |
| L7.4 | The old names, transports, modes, profiles, diagnostics and captures keep their domains. | OTHER |  |
| L7.5 | Reusing a program here creates another purchase. | WORD |  |
| L7.6 | E3 never reinterprets a legacy stream. | OTHER |  |
| L9.1 | PROPOSED · Use descriptor.json exactly as supplied, SHA-256 `e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e`. | BOUND |  |
| L9.2 | Its JSON uses UTF-8, sorted object keys, no spaces outside strings and one final LF. | BOUND |  |
| L9.3 | Bind this digest independently. | BOUND |  |
| L9.4 | Require the closed rule case-contribution-one. | a3a-runs-its-twelve-forms | 1 |
| L9.5 | Reject an absent, extra or changed row, unknown rule, changed condition, prerequisite or edition digest at the binding check, even at identical prices. | BOUND |  |
| L9.6 | For each name take exactly the union of prerequisites of its listed forms. | BOUND |  |
| L9.7 | Both names cover entry, literal, local, let, call, tuple, case, add, sub, compare, length and get. | a3a-runs-its-twelve-forms * |  |
| L9.8 | **a3a-pair** has 22 rows. | a3a-runs-its-twelve-forms * |  |
| L9.9 | **a3b-pair** adds analysis and rule-selection, bringing in choice.analysis, match.heads and match.unmatched for 25. | operand-in-the-first-rule-of-variables-is-an-analysis, the-screen-ends-after-the-first-head-of-variables | 1 |
| L9.10 | Include ruled coverage and possible failure only in the latter meaning manifest. | report-a-visit-of-zero, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-loop-that-ends, a-none-from-a-bare-none-names-its-own-analysis and 38 more | 1 |
| L9.11 | An installed descriptor disagreement invalidates replay. | BOUND |  |
| L9.12 | A program asking for a missing operation receives E3-d. | two-grounds-an-analysis-in-a-rule-body, report-a-missing-analysis-row | 1 |
| L11.1 | One M2-offer-1 document per file, as in mixed/MixA.json and MixB.json. | WORD |  |
| L11.2 | Use the image child framing from E2, nonempty UTF-8 JSON followed by LF and EOF, at most 8,000,000 bytes including LF. | FRAME |  |
| L11.3 | A non-LF after 7,999,999 payload bytes ends intake incomplete (3). | FRAME |  |
| L11.4 | Empty, missing LF within bounds or trailing data is invalid (2). | FRAME |  |
| L11.5 | Preserve independent transport and storage faults. | FRAME |  |
| L11.6 | No corresponding new reference limit. | FRAME |  |
| L11.7 | Bind batch/start, one serial-root context, export b, one admission map, one offered handle, a required grant object containing any subset of W and C with natural values, one plain unary entry, descriptors and schedule. | only-one-handle-is-offered | 1 |
| L11.8 | K0 and H0 are labels. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 80 more | 1 |
| L11.9 | The receipt binds actual bytes. | JUDGE |  |
| L11.10 | Reject admission_mode, rule_mode, guard_mode, reading, loop, divmod, guards, nullary calls and answer adapters. | there-is-no-divmod, there-is-no-admission-mode, there-is-no-call-without-arguments | 3 |
| L11.11 | Resolve both profiles' entire documents before checking rows. | pool-numeral-and-binary-are-one-content, equal-tuples-in-the-pool-are-refused | 1 |
| L11.12 | Apply PI 15’s reader rules and preserve written member order. | reader-no-escapes, report-position-in-declarations-written-as-an-object, the-reader-refuses-a-repeated-member | 3 |
| L11.13 | Require selection [definition,occurrence,visit] with two strings and a natural, for both observers. | a-selection-has-no-fourth-part | 1 |
| L11.14 | Retain the ordinary document and context fields of the examples. | the-context-names-a-build | 1 |
| L11.15 | Require builtin_pool as a list of reserved catalogue labels, possibly empty. | builtin-pool-is-required | 1 |
| L11.16 | Every label must resolve. | every-builtin-pool-label-resolves | 1 |
| L11.17 | This list does not select the B8 reader. | reserved-labels-allow-no-shared-site | 1 |
| L11.18 | Use the bare batch/start key. | start-label-with-an-at@sign | 1 |
| L11.19 | Omit fixture_key, statement and result_maps as well as the three mode fields and reading. | there-is-no-admission-mode, there-is-no-fixture-key | 1 |
| L11.20 | Reject their presence. | there-is-no-admission-mode, there-is-no-fixture-key | 1 |
| L11.21 | In the start document the top-level object, its context, descriptors, grant and program, each definition and each rule admit only the members that this edition names or keeps from PI 15 and 19–31. | no-other-member-in-the-definition, no-other-member-in-the-program, no-unknown-member-at-the-top | 3 |
| L11.22 | This edition's exclusions still apply. | there-is-no-admission-mode | 1 |
| L11.23 | Any other member is a document error. | no-other-member-in-the-definition, no-other-member-in-the-program, no-unknown-member-at-the-top | 3 |
| L11.24 | The image offer keeps its own framing and fields. | FRAME |  |
| L11.25 | Reuse rooted constants first, then install any absent constant under E3-c. | names-of-formed-values-in-analysis-and-rules, names-of-values-in-the-document | 1 |
| L11.26 | The descriptor digest is bound outside the purchase key. | BOUND |  |
| L13.1 | Use a pool map from unique labels to numeral, ["natural",w,s], ["tuple",[labels…]] or ["case",name,count,j,label]. | binary-has-w-digits * |  |
| L13.2 | Binary s has exactly w positive-length low-bit-first digits, high digit one except single zero. | binary-has-w-digits, binary-two-digits-high-digit-is-one | 2 |
| L13.3 | Freeze spelling. | WORD |  |
| L13.4 | Require all references, acyclicity and unique content even off root. | a-loop-that-ends, a-self-call-that-is-no-jump, contents-that-differ-in-one-point, get-inside-and-outside, names-of-values-in-the-document and 4 more | 15 |
| L13.5 | Check each offered and literal path and each builtin_pool path as A04, retaining path multiplicity. | four-grounds-below-a-reserved-root, four-grounds-of-three-kinds, root-walk-has-a-bound | 3 |
| L13.6 | Reserve empty tuple and option.0(empty). | another-choice-over-the-empty-tuple-is-not-none, names-of-formed-values-in-analysis-and-rules | 1 |
| L13.7 | Check stored range independently of program agreement even under an erroneous outer case. | four-grounds-below-a-reserved-root, two-grounds-below-a-number-out-of-range | 2 |
| L13.8 | No unrooted choice ground. | contents-that-differ-in-one-point | 1 |
| L13.9 | Use ordered declaration pairs for repeats. | five-grounds-in-declarations | 1 |
| L13.10 | Resolve option/2, order/3, truth/2 then unique declarations in UTF-8 byte order, indices from zero. | INSIDE |  |
| L13.11 | Bind by resolved identity thereafter. | INSIDE |  |
| L13.12 | Keep inverse names for evidence. | INSIDE |  |
| L15.1 | Definitions give parameters, sites and either root or ordered rules with patterns and body. | a-definition-has-no-root-beside-rules | 1 |
| L15.2 | Child names are local occurrence IDs. | child-names-a-site * |  |
| L15.3 | Use ["local",binder], ["literal",label], ["let",init,body], ["call",definition,[args…]], ["tuple",[fields…]], ["case",name,j,payload], ["case_of",subject,name,[[j,body]…],elseOrNull], ["prim",op,[left,right]] for add, sub and compare, ["length",t], ["get",t,i]. | there-is-no-divmod | 1 |
| L15.4 | Check scope, unique resolution, tree shape and positive matching call arity. | child-names-a-site, a-call-has-no-argument-too-many, there-is-no-call-without-arguments, a-local-fits-one-binder-only | 3 |
| L15.5 | Repeated primitive positions evaluate anew. | a3a-runs-its-twelve-forms, names-of-values-in-the-document, one-site-at-both-places-of-a-prim | 1 |
| L15.6 | Bind d.p for a parameter, d.l for a let, d.s.b0 for the first written arm and f.r0.x for rule zero's variable. | case-numbers-are-compared-as-numbers, a-stop-before-quote-precedes-refusal-and-closes-subjects | 1 |
| L15.7 | Subjects and else do not see the arm binding. | the-else-does-not-see-the-arm-binding | 1 |
| L15.8 | Patterns ["var",x] and ["con",name,j,children] permit zero or one child for a constructor. | a-head-without-child-asks-for-the-empty-tuple, a-pattern-has-at-most-one-child | 1 |
| L15.9 | Hide parameters in ruled bodies. | a-rule-body-does-not-see-the-parameters | 1 |
| L15.10 | Resolve every head, body and constructor, including dead ones. | report-constructor-in-an-unselectable-rule, report-head-arity | 2 |
| L15.11 | Keep PI 53’s tree and scope rule except that the two positions of one prim argument list may name the same child. | a3a-runs-its-twelve-forms, names-of-values-in-the-document, one-site-at-both-places-of-a-prim, report-shared-operand-is-one-site, reserved-labels-allow-no-shared-site | 3 |
| L15.12 | Check that subtree in its written scope, count each written site once for admission and evaluate each reached position separately. | one-site-at-both-places-of-a-prim, report-shared-operand-is-one-site | 2 |
| L15.13 | Do not prune a disconnected site or enable arbitrary sharing. | reserved-labels-allow-no-shared-site, no-site-stands-apart | 2 |
| L15.14 | Reserve occurrence entry for the top entry event. | no-site-is-called-entry | 1 |
| L15.15 | Preserve PI’s name restrictions. | a-pattern-variable-has-no-dot | 1 |
| L15.16 | Definition keys, site keys, parameter names and pattern variable names are not empty. | site-key-is-not-empty | 2 |
| L15.17 | The parameters of one definition have distinct names, none of them `entry`, also in a ruled definition and also when no local reads them. | parameter-is-not-entry, parameters-are-distinct-with-rules | 2 |
| L15.18 | A breach is a document error. | parameter-is-not-entry, parameters-are-distinct-with-rules, site-key-is-not-empty | 1 |
| L15.19 | A choice name, pool label, handle, batch or start may be any string that PI 15 accepts, including the empty one. | four-grounds-of-three-kinds, report-constructor-in-an-unselectable-rule, report-constructor-number-out-of-range, report-position-in-declarations-written-as-an-object, report-redeclared-choice-resolves-to-nothing and 5 more | 2 |
| L15.20 | As an exception for declared choice names only, a declared choice name must contain none of the marks `.`, `(`, `)`, `,`, `⟨` and `⟩`. | choice-name-has-no-closing-bracket | 2 |
| L15.21 | A breach is a document error. | choice-name-has-no-closing-bracket | 1 |
| L15.22 | This rule serves the printed form, in which two values could otherwise read alike. | WORD |  |
| L15.23 | It may be loosened once such names are printed in quotes. | WORD |  |
| L19.1 | SOURCE · D695 PRICE.md and row-audit.json give the 18 pairs. | SOURCE |  |
| L19.2 | S3 A09–12 supplies the timing. | SOURCE |  |
| L19.3 | For natural x let bits(x) be binary length with bits(0)=1. | stop-commit-at-an-add-with-its-exact-price, get-inside-and-outside, prices-of-length | 1 |
| L19.4 | Write a,b for operand widths, m=max(a,b), p=bits(2(a+b+2)), h for natural width or one on every tuple and every case. j counts tuple positions and s sums h with repetitions. | stop-commit-at-an-add-with-its-exact-price, a3a-runs-its-twelve-forms, cut-of-work-and-construction-in-compare-names-work, cut-of-work-and-construction-names-work, cut-of-work-in-sub-equal-widths and 10 more | 7 |
| L19.5 | Each pair below is work / construction. | WORD |  |
| L19.6 | Exact arithmetic only. | get-inside-and-outside, wide-numbers | 5 |
| L23 | \| add.natural \| a+b+(m+1)+4p+2(m+1) / bits(x+y) \| Two obtained naturals x,y. Reserve R=m+1 and T=4p in work. Size and emit x+y. \| | stop-commit-at-an-add-with-its-exact-price, a3a-runs-its-twelve-forms, cut-of-work-in-sub-equal-widths, cuts-close-open-subjects-inside-out, one-site-at-both-places-of-a-prim and 3 more | 5 |
| L24 | \| add.wrong-kind \| h(x)+h(y)+1 / 0 \| At least one non-natural. Retain admitted none. Every case contributes one. \| | operand-call-of-an-analysis-is-no-analysis, wrong-kinds-in-compare, wrong-kinds-in-sub | 3 |
| L25 | \| arguments.order \| structural \| Evaluate left to right once per reach. Concatenate paid prefixes. A child stop suppresses later arguments and the enclosing quote. \| | stop-commit-at-the-second-visit | 1 |
| L26 | \| call.ordinary \| 1 / 0 \| One committed written call after obtaining all k arguments, k ≥ 1. Includes callee entry. Each quoted position needs a distinct earlier paid event across the run, including at a refused quote. \| | a-bare-none-argument-names-its-subjects-payment, a-loop-that-ends, a-self-call-that-is-no-jump, names-of-formed-values-in-analysis-and-rules, a-rejected-head-leaves-no-binding and 1 more | 4 |
| L27 | \| case.form \| h(v)+2 / 2 \| Stage resolved tag and one slot even on a hit. \| | a-balance-falls-from-three-digits-to-one, a-head-without-child-takes-a-formed-empty-tuple, a3a-runs-its-twelve-forms, another-choice-over-the-empty-tuple-is-not-none, case-numbers-are-compared-as-numbers and 3 more | 3 |
| L28 | \| choice.admission \| pre-entry \| Resolve declarations, written forms and all root paths before entry. \| | a3a-runs-its-twelve-forms, case-numbers-are-compared-as-numbers, four-grounds-below-a-reserved-root, four-grounds-of-three-kinds, report-choice-outside-the-program-in-the-input and 2 more | 4 |
| L29 | \| choice.analysis \| structural \| Reading A, one subject and only the selected continuation. Outside yields structural none. \| | a-bare-none-argument-names-its-subjects-payment, a-none-from-a-bare-none-names-its-own-analysis, a-self-call-that-is-no-jump, operand-call-of-an-analysis-is-no-analysis | 1 |
| L30 | \| compare.different-width \| a+b+3+4p+1 / 2 \| Unequal widths decide by header. Single order formation. \| | a3a-runs-its-twelve-forms, cut-of-work-and-construction-in-compare-names-work, prices-of-compare, wide-numbers | 2 |
| L31 | \| compare.same-width \| a+b+3+4p+1+2m / 2 \| Equal widths. Scan paired bits down to first difference or through zero. Single order formation. \| | a3a-runs-its-twelve-forms, cut-of-work-and-construction-in-compare-names-work, prices-of-compare, wide-numbers | 7 |
| L32 | \| compare.wrong-kind \| h(x)+h(y)+1 / 0 \| At least one non-natural. Retain admitted none. Every case contributes one. \| | operand-call-of-an-analysis-is-no-analysis, wrong-kinds-in-compare, wrong-kinds-in-sub | 2 |
| L33 | \| get.inside \| 2+bits(i) / 0 \| Tuple t with natural i < j. Select zero-based field i after the funded position check. G1. \| | get-inside-and-outside, names-of-a-length-the-document-has, prices-of-length, wrong-kinds-in-get | 2 |
| L34 | \| get.outside \| h(t)+h(i)+1 / 0 \| Tuple t with natural i ≥ j. Check position under hold and select none without reading a field. \| | a3a-runs-its-twelve-forms, another-choice-over-the-empty-tuple-is-not-none, get-inside-and-outside, names-of-a-length-the-document-has, prices-of-length and 1 more | 5 |
| L35 | \| get.wrong-kind \| h(t)+h(i)+1 / 0 \| Natural or case subject, or tuple with non-natural index. Retain none without a position test. \| | wrong-kinds-in-get | 2 |
| L36 | \| length.tuple \| 1+bits(j) / bits(j) \| Count j positions, including aliases. Construct natural j even at j=0. L1. \| | names-of-a-length-the-document-has, prices-of-length | 2 |
| L37 | \| length.wrong-kind \| h(t)+1 / 0 \| Natural or any case. Retain none. \| | a3a-runs-its-twelve-forms, another-choice-over-the-empty-tuple-is-not-none, get-inside-and-outside, prices-of-length, wrong-kinds-in-get | 3 |
| L38 | \| let \| structural \| Evaluate initializer once, extend the same activation, evaluate the body, discharge and forward. A body read pays separately. For an argument use the body witness. \| | a-loop-that-ends, a3a-runs-its-twelve-forms, one-site-at-both-places-of-a-prim | 1 |
| L39 | \| literal.read \| 1 / 0 \| Each reached written literal selects its pooled reference. \| | a3a-runs-its-twelve-forms, names-of-values-in-the-document | 1 |
| L40 | \| local.read \| 1 / 0 \| Each reached written local selects its resolved binding, including repeated reads. \| | a-loop-that-ends, a-self-call-that-is-no-jump, case-numbers-are-compared-as-numbers, names-of-formed-values-in-analysis-and-rules | 1 |
| L41 | \| match.heads \| structural \| Inspect complete heads in order after paid transfer, install the first complete substitution. \| | a-head-tests-every-tag-below-the-first, a-head-without-child-asks-for-the-empty-tuple, a-head-without-child-takes-a-formed-empty-tuple, names-of-formed-values-in-analysis-and-rules, the-screen-ends-after-the-first-head-of-variables and 1 more | 1 |
| L42 | \| match.unmatched \| structural \| Preserve committed call and ordered arguments of nearest failure with empty semantic held set. \| | a-failure-ends-everything-without-a-cut, names-of-formed-values-in-analysis-and-rules | 2 |
| L43 | \| return.transfer.propagate \| structural \| Transfer into paid body, forward an obtained return or propagate the original stop with its prefix. No second entry. \| | a-head-without-child-asks-for-the-empty-tuple, a-loop-that-ends, a-self-call-that-is-no-jump, a3a-runs-its-twelve-forms, operand-call-of-an-analysis-is-no-analysis and 1 more | 1 |
| L44 | \| sub.natural \| a+b+a+4p+2(m+1) / bits(max(x−y,0)) \| Two obtained naturals in order. R=a and T=4p. Size and emit the truncated difference. \| | cut-of-work-in-sub-equal-widths, cut-of-work-in-sub-one-wider, cuts-close-open-subjects-inside-out, one-site-at-both-places-of-a-prim, prices-of-sub and 1 more | 5 |
| L45 | \| sub.wrong-kind \| h(x)+h(y)+1 / 0 \| At least one non-natural. Retain admitted none. Every case contributes one. \| | operand-call-of-an-analysis-is-no-analysis, wrong-kinds-in-compare, wrong-kinds-in-sub | 2 |
| L46 | \| top.entry \| 1 / 0 \| First event of the admitted unary entry. Bind the input once at Commit. \| | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 53 more | 1 |
| L47 | \| tuple.form \| s+j+1 / j+1 \| j obtained positions in written order, repetitions included. Stage a header and j slots even when content is shared. Empty tuple costs (1,1). \| | a-head-without-child-takes-a-formed-empty-tuple, another-choice-over-the-empty-tuple-is-not-none, cut-of-work-and-construction-names-work, get-inside-and-outside, names-of-a-length-the-document-has and 8 more | 5 |
| L49.1 | Obtain children in written order. | a3a-runs-its-twelve-forms, cut-of-work-and-construction-in-compare-names-work, prices-of-compare, wide-numbers, wrong-kinds-in-compare | 1 |
| L49.2 | On receipt each field or payload saves its reference, actual origin and one contribution read. | a-balance-falls-from-three-digits-to-one, a-head-without-child-asks-for-the-empty-tuple, a-head-without-child-takes-a-formed-empty-tuple, a-loop-that-ends, a-none-from-a-bare-none-names-its-own-analysis and 20 more | 2 |
| L49.3 | A stopped child contributes nothing. | a-balance-falls-from-three-digits-to-one, a-failure-ends-everything-without-a-cut, a-head-without-child-asks-for-the-empty-tuple, a-head-without-child-takes-a-formed-empty-tuple, a-loop-that-ends and 22 more | 1 |
| L49.4 | Binary Add, Sub and Compare wait until both values and the before-quote boundary have passed, then read both headers at Quote. | INSIDE |  |
| L49.5 | A stop inside operand two retains operand one's origin without its amount. | stop-commit-at-an-add-with-its-exact-price, a-failure-ends-everything-without-a-cut, a3a-runs-its-twelve-forms, cut-of-construction-gives-the-work-back, cut-of-work-in-sub-equal-widths and 10 more | 1 |
| L49.6 | Close the child frame when both return. | INSIDE |  |
| L49.7 | Never reconstruct absent reads. | INSIDE |  |
| L49.8 | Omit builtin_none from mixed case contributions. | a3a-runs-its-twelve-forms, another-choice-over-the-empty-tuple-is-not-none, prices-of-length, wrong-kinds-in-compare, wrong-kinds-in-get and 1 more | 1 |
| L49.9 | No payload or tag discrimination for h. | a3a-runs-its-twelve-forms, wrong-kinds-in-compare, wrong-kinds-in-sub | 2 |
| L49.10 | Wrong kind returns the admitted none on payment. | a3a-runs-its-twelve-forms, another-choice-over-the-empty-tuple-is-not-none, get-inside-and-outside, operand-call-of-an-analysis-is-no-analysis, prices-of-length and 3 more | 3 |
| L49.11 | Compare uses R=3 and T=4p, pays construction 2 once and produces order.0, .1 or .2 over admitted empty for less, equal or greater. | a3a-runs-its-twelve-forms, prices-of-compare, wide-numbers | 2 |
| L49.12 | Equal widths scan from m−1 down through the first difference or bit zero. | prices-of-compare, wide-numbers | 3 |
| L49.13 | Unequal widths read no digits. | a3a-runs-its-twelve-forms, prices-of-compare | 1 |
| L51.1 | For a known request (w,c) preserve both positive parts of (w−W,c−C), work first. | cut-of-work-and-construction-in-compare-names-work, cut-of-work-and-construction-names-work | 2 |
| L51.2 | Check pairs before holding, or work alone for work-only events. | stop-commit-at-an-add-with-its-exact-price, a-refused-call-with-rules-tries-none, an-unmapped-number-runs-else, analysis-of-an-empty-choice-is-covered, contents-that-differ-in-one-point and 10 more | 2 |
| L51.3 | Failure pays nothing. | cut-of-construction-gives-the-work-back | 1 |
| L51.4 | For get, fund the common request before deciding the position. | get-inside-and-outside | 1 |
| L51.5 | Skip the index body at j=0 or bits(i)>bits(j), otherwise test it under hold. | get-inside-and-outside | 2 |
| L51.6 | Only an inside hit reads a slot. | get-inside-and-outside | 1 |
| L51.7 | Retain results before releasing operands. | INSIDE |  |
| L53.1 | SOURCE · Natural arithmetic alone measures after work funding (E1-d, ADD 7–11, SUB 24–35, U 11). | SOURCE |  |
| L53.2 | Quote w from headers. | stop-commit-at-an-add-with-its-exact-price, cut-of-work-in-sub-equal-widths, cut-of-work-in-sub-one-wider, stop-hold-at-an-add, wide-numbers | 1 |
| L53.3 | If W<w retain w−W without digit access. | cut-of-work-in-sub-equal-widths, cut-of-work-in-sub-one-wider, cuts-close-open-subjects-inside-out | 1 |
| L53.4 | Possible construction widths S for Add are {a+1} if a=b≥2, otherwise {m,m+1}. | cuts-close-open-subjects-inside-out | 2 |
| L53.5 | For Sub use {1} if a<b, [1,max(1,a−1)] if equal, [1,a] if a=b+1 and {a−1,a} otherwise. | cut-of-work-in-sub-equal-widths, cut-of-work-in-sub-one-wider | 2 |
| L53.6 | Intervals are inclusive. | WORD |  |
| L53.7 | Keep D={max(0,s′−C) for s′ in S}, min D, sufficient if max D=0, short if min D>0, otherwise undetermined. | cut-of-work-in-sub-equal-widths, cut-of-work-in-sub-one-wider, cuts-close-open-subjects-inside-out | 3 |
| L53.8 | A singleton gives an exact deficit. | cut-of-work-in-sub-equal-widths, cut-of-work-in-sub-one-wider, cuts-close-open-subjects-inside-out | 1 |
| L53.9 | Bind the symbolic max(0,bits(result)−C) to descriptor, row, event, ordered operands and effective C. | JUDGE |  |
| L53.10 | Otherwise hold (w,0), measure exact c read-only even at C=0. | cut-of-construction-gives-the-work-back | 1 |
| L53.11 | If short, report (0,c−C) deficits and release without debit. | cut-of-construction-gives-the-work-back | 1 |
| L53.12 | Else complete the full hold, stage and commit. | stop-commit-at-an-add-with-its-exact-price | 1 |
| L55.1 | Apply S3 A09 within that sequence. | SOURCE |  |
| L55.2 | For formation, arithmetic, Compare, get and length prepare the complete stop line after successful checks and before full hold, with WorkHold still live if sizing occurred. | INSIDE |  |
| L55.3 | Storage failure releases that hold once, sends no event, runs O9 then checks zero at S1. | FRAME |  |
| L55.4 | Under full hold prepare Stage privately, including paid record and sample. | INSIDE |  |
| L55.5 | Fresh backing on formation hits too. | INSIDE |  |
| L55.6 | Preflight counts, destinations and tickets before joint publication. | GUARD |  |
| L55.7 | Discard private reservations without dropping borrowed slots. | INSIDE |  |
| L55.8 | On normal success drop operands in reverse. | INSIDE |  |
| L59.1 | SOURCE · A06–08. | SOURCE |  |
| L59.2 | Seed every catalogue natural and the rooted compound closure. | contents-that-differ-in-one-point, names-of-values-in-the-document, wide-numbers | 2 |
| L59.3 | Reuse equal rooted constants first. | a-head-without-child-asks-for-the-empty-tuple, another-choice-over-the-empty-tuple-is-not-none, names-of-values-in-the-document, wide-numbers | 4 |
| L59.4 | Name other installed constants ["builtin","empty-tuple"] and ["builtin","none"]. | a-bare-none-argument-names-its-subjects-payment, a-head-without-child-takes-a-formed-empty-tuple, a-none-from-a-bare-none-names-its-own-analysis, a-self-call-that-is-no-jump, a3a-runs-its-twelve-forms and 7 more | 1 |
| L59.5 | Use pool labels except that any catalogue zero has only ["canonical","natural-zero"], including inside compound keys. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, contents-that-differ-in-one-point, get-inside-and-outside, names-of-values-in-the-document | 2 |
| L59.6 | With no such seed the first computed zero takes ["formed",k] like any miss. | a3a-runs-its-twelve-forms, prices-of-sub | 1 |
| L59.7 | One counter from 1 advances only on committed misses. | stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-head-without-child-asks-for-the-empty-tuple, a-head-without-child-takes-a-formed-empty-tuple, a-loop-that-ends and 21 more | 9 |
| L59.8 | Keep exact natural digits, ordered child names and resolved case tag plus payload name as disjoint durable keys. | names-of-formed-values-in-analysis-and-rules, names-of-tuples-with-the-same-parts-in-another-order, prices-of-compare, wide-numbers | 3 |
| L59.9 | A hit keeps the name and records interned true. | stop-commit-at-an-add-with-its-exact-price, names-of-a-length-the-document-has, names-of-formed-values-in-analysis-and-rules, names-of-values-in-the-document, wide-numbers | 2 |
| L59.10 | One case slot means one edge even for empty payload. | a-head-without-child-takes-a-formed-empty-tuple, another-choice-over-the-empty-tuple-is-not-none, names-of-values-in-the-document | 1 |
| L61.1 | SOURCE · LINE69, historical text before B04 and B14. | PAST |  |
| L63.1 | Under a descriptor specifying [case contribution one](../../docs/spec/evaluator/CASE.md#case-contribution-one), a tuple field and a case payload are outside this check as well. | PAST |  |
| L63.2 | Each takes the reference, the contribution and the producing origin that its operand returned, and a bare none keeps its structural origin. | a-head-without-child-asks-for-the-empty-tuple, a-loop-that-ends, a-self-call-that-is-no-jump, a3a-runs-its-twelve-forms, operand-call-of-an-analysis-is-no-analysis and 1 more | 1 |
| L63.3 | A written call argument stays inside the check. | PAST |  |
| L63.4 | For the operand of a primitive, use the rule that the edition states. | PAST |  |
| L65.1 | PROPOSED · Retain its field and payload sentence. | WORD |  |
| L65.2 | Replace the call sentence for E3 by the following rule from S3 R3. | WORD |  |
| L65.3 | Accept bare none in fields, payloads, subjects and written call arguments. | a-bare-none-argument-names-its-subjects-payment | 1 |
| L65.4 | Preserve structural origin. | a-bare-none-argument-names-its-subjects-payment, a-none-from-a-bare-none-names-its-own-analysis | 3 |
| L65.5 | For an outside subject keep its supplying payment. | a-bare-none-argument-names-its-subjects-payment, a-none-from-a-bare-none-names-its-own-analysis | 3 |
| L65.6 | A chosen body supplies its own last producer instead. | names-of-formed-values-in-analysis-and-rules | 1 |
| L65.7 | Follow let bodies. | one-site-at-both-places-of-a-prim | 1 |
| L65.8 | A nested call supplies its caller-site Commit, even through jumps. | a-head-without-child-asks-for-the-empty-tuple, a-loop-that-ends, a-self-call-that-is-no-jump, a3a-runs-its-twelve-forms, operand-call-of-an-analysis-is-no-analysis and 1 more | 2 |
| L65.9 | No initializer or callee-body payment substitutes. | a-self-call-that-is-no-jump, one-site-at-both-places-of-a-prim, operand-call-of-an-analysis-is-no-analysis | 2 |
| L65.10 | At each ready quote, including a refused call, verify the actual cells and tickets against independently written position producers in B04 order. | GUARD |  |
| L65.11 | Check distinctness across positions and prevent reuse across the run. | GUARD |  |
| L65.12 | Mark only after all checks. | GUARD |  |
| L65.13 | A before-quote stop assigns nothing. | a-stop-before-quote-precedes-refusal-and-closes-subjects | 1 |
| L67.1 | Enter analysis once per reach with a run-wide checked visit. | a-loop-that-ends, a-self-call-that-is-no-jump, operand-call-of-an-analysis-is-no-analysis | 2 |
| L67.2 | On the same choice and a mapped ordinal, read one slot and bind by written position. | case-numbers-are-compared-as-numbers | 2 |
| L67.3 | An unmapped ordinal of that choice runs else without reading the slot. | a-bare-none-argument-names-its-subjects-payment, a-none-from-a-bare-none-names-its-own-analysis, a-self-call-that-is-no-jump, an-unmapped-number-runs-else, operand-call-of-an-analysis-is-no-analysis | 3 |
| L67.4 | Any other subject yields structural none and skips else. | a-bare-none-argument-names-its-subjects-payment, a-none-from-a-bare-none-names-its-own-analysis, a-self-call-that-is-no-jump, operand-call-of-an-analysis-is-no-analysis | 4 |
| L67.5 | Record select before effect. | an-unmapped-number-runs-else | 1 |
| L67.6 | Release subject after acquisition. | INSIDE |  |
| L67.7 | A binder read pays anew. | a-loop-that-ends, a-self-call-that-is-no-jump, case-numbers-are-compared-as-numbers, names-of-formed-values-in-analysis-and-rules | 1 |
| L67.8 | Under B13 preflight, prepare, publish and send each structural line before applying its changes, including let-extension. | FRAME |  |
| L67.9 | Storage or send failure leaves source owners intact for cleanup, suppresses later output and is incomplete. | FRAME |  |
| L67.10 | Internal preflight faults go directly to S1 and backstop. | FRAME |  |
| L69.1 | Charge the call once before transfer. | a-loop-that-ends, a-self-call-that-is-no-jump, names-of-formed-values-in-analysis-and-rules | 1 |
| L69.2 | A refused ruled call reports unreached after its event. | a-refused-call-with-rules-tries-none | 1 |
| L69.3 | Try ordered complete heads from zero each activation, parameters from one, depth from zero. | a-head-tests-every-tag-below-the-first, a-head-without-child-asks-for-the-empty-tuple, a-head-without-child-takes-a-formed-empty-tuple, names-of-formed-values-in-analysis-and-rules, the-screen-ends-after-the-first-head-of-variables and 1 more | 3 |
| L69.4 | Test kind and full tag before descent. | a-head-tests-every-tag-below-the-first | 2 |
| L69.5 | An empty child list requires empty tuple payload. | a-head-without-child-asks-for-the-empty-tuple, a-head-without-child-takes-a-formed-empty-tuple | 5 |
| L69.6 | Discard tentative substitutions on mismatch. | a-rejected-head-leaves-no-binding | 1 |
| L69.7 | Preflight grouped retains and install only the first complete match. | GUARD |  |
| L69.8 | Otherwise preserve the paid call and nearest failure, all ordered arguments including duplicates and held=[]. | names-of-formed-values-in-analysis-and-rules | 1 |
| L69.9 | Check the entire vector against this activation's incoming call before moving any position. | INSIDE |  |
| L69.10 | Keep it through projection. | INSIDE |  |
| L69.11 | Failure skips later children and enclosing quotes, including primitive quotes. | a-failure-ends-everything-without-a-cut | 1 |
| L69.12 | No subject-cut on failure. | a-failure-ends-everything-without-a-cut | 1 |
| L69.13 | Real cuts close pending subjects inside out. | a-loop-that-ends, a-self-call-that-is-no-jump, cuts-close-open-subjects-inside-out, operand-call-of-an-analysis-is-no-analysis, a-stop-before-quote-precedes-refusal-and-closes-subjects | 3 |
| L71.1 | S3 B09–12 applies unchanged. | SOURCE |  |
| L71.2 | Jump only to self in whole-result position through roots, let bodies and selected continuations with no residual action. | a-loop-that-ends, a-self-call-that-is-no-jump | 1 |
| L71.3 | Stage all arguments, release nested binders then parameters in reverse, check all moves before the first write, replace activation and keep depth. | INSIDE |  |
| L71.4 | Ordinary calls increase depth. | a-loop-that-ends, a-self-call-that-is-no-jump | 1 |
| L71.5 | Preserve the creator for return and latest incoming call for failure. | a-loop-that-ends, a-self-call-that-is-no-jump, names-of-formed-values-in-analysis-and-rules | 2 |
| L71.6 | Check visits, frame and ticket bounds separately. | INSIDE |  |
| L71.7 | No inferred capacity claim. | WORD |  |
| L75.1 | SOURCE · A05 and B14. | SOURCE |  |
| L75.2 | Validate document first, including syntax, references, scope, arity and walk limits. | root-walk-has-a-bound, an-unoffered-handle-maps-into-the-pool-too | 2 |
| L75.3 | Then count all independent grounds. | four-grounds-of-three-kinds, seven-grounds-in-heads, ordinary-ignores-what-linked-exact-counts-twice | 2 |
| L75.4 | Several produce an exact-count diagnostic, exit 2, void prefix. | four-grounds-of-three-kinds | 1 |
| L75.5 | One yields only its report, no debit, sample or projection. | grounds-come-before-the-screen, report-no-grant-at-all | 1 |
| L75.6 | The image handles this before entry, never at compilation. | WORD |  |
| L75.7 | Only zero grounds proceeds to B14. | grounds-come-before-the-screen | 1 |
| L75.8 | No formation prediction, G28 exception, recursion diagnostic or old failure screen. | a-bare-none-argument-names-its-subjects-payment, names-of-formed-values-in-analysis-and-rules | 1 |
| L77.1 | With one ground emit exactly one line with keys batch, start, observer, kind and report. | report-a-visit-of-zero, grounds-come-before-the-screen, report-choice-of-another-count-in-a-literal, report-choice-outside-the-program-in-the-input, report-constructor-in-an-unselectable-rule and 13 more | 1 |
| L77.2 | Set kind to "pre-entry" and exit 0. | report-a-visit-of-zero, grounds-come-before-the-screen, report-choice-of-another-count-in-a-literal, report-choice-outside-the-program-in-the-input, report-constructor-in-an-unselectable-rule and 14 more | 1 |
| L77.3 | In report put category, cause, detail equal to cause, phase "pre-entry", subject {"kind":"program","program":P} where P is context.program, and locus. | report-a-visit-of-zero, grounds-come-before-the-screen, report-choice-of-another-count-in-a-literal, report-choice-outside-the-program-in-the-input, report-constructor-in-an-unselectable-rule and 14 more | 1 |
| L77.4 | In the table K(a,b) means {"kind":"K","a":a,"b":b} with the actual names and values. | grounds-come-before-the-screen, report-writes-names-literally | 1 |
| L77.5 | Put only the listed extras beside locus. | report-uncovered-analysis | 1 |
| L77.6 | Use JSON naturals for numbers. | report-constructor-in-an-unselectable-rule, report-constructor-number-out-of-range, report-shared-operand-is-one-site, report-writes-names-literally | 1 |
| L77.7 | Omit unavailable fields. | report-undeclared-choice-in-a-pattern | 1 |
| L77.8 | The observer names are "ordinary" and "linked-exact". | report-a-visit-of-zero, grounds-come-before-the-screen, report-choice-of-another-count-in-a-literal, report-choice-outside-the-program-in-the-input, report-constructor-in-an-unselectable-rule and 13 more | 1 |
| L81 | \| configuration \| missing-required-grant \| export(export) \| none \| | four-grounds-of-three-kinds, report-no-grant-at-all | 1 |
| L82 | \| configuration \| visit-zero \| selection(selection) \| none \| | report-a-visit-of-zero | 1 |
| L83 | \| configuration \| unknown-occurrence \| selection(selection) \| none \| | report-unknown-site | 1 |
| L84 | \| admission \| structural-selection \| selection(selection) \| none \| | report-selected-inner-entry-is-structural, stop-target-is-not-a-let | 1 |
| L85 | \| admission \| unadmitted-handle \| handle(admission_map,offered) \| none \| | grounds-come-before-the-screen | 2 |
| L86 | \| admission \| built-in-choice-redeclared or duplicate-choice-declaration \| declaration(declaration_position) \| choice \| | five-grounds-in-declarations, report-position-in-declarations-written-as-an-object, report-redeclared-choice-resolves-to-nothing | 2 |
| L87 | \| admission \| choice-descriptor-outside-program or root-case-number-out-of-range \| input(handle,reference), literal(definition,occurrence,reference,site) or builtin(reference) \| alternative, catalogue_reference, choice, count, path \| | four-grounds-below-a-reserved-root, report-choice-of-another-count-in-a-literal, report-choice-outside-the-program-in-the-input | 2 |
| L88 | \| admission \| undeclared-choice \| constructor(definition,occurrence) \| choice, alternative \| | report-constructor-in-an-unselectable-rule, report-writes-names-literally | 1 |
| L89 | \| admission \| case-number-out-of-range \| constructor(definition,occurrence) \| choice, alternative, count \| | case-numbers-are-compared-as-numbers, report-constructor-in-an-unselectable-rule, report-constructor-number-out-of-range, report-shared-operand-is-one-site, report-writes-names-literally | 4 |
| L90 | \| admission \| undeclared-analysis-choice \| occurrence(definition,occurrence) \| choice \| | two-grounds-a-repeated-branch-of-no-choice | 1 |
| L91 | \| admission \| duplicate-branch-number or branch-number-out-of-range \| occurrence(definition,occurrence) \| choice, position, alternative, count when resolved \| | report-repeated-branch-number-apart | 2 |
| L92 | \| admission \| incomplete-case-coverage \| occurrence(definition,occurrence) \| none \| | report-uncovered-analysis, two-grounds-a-number-out-of-range-covers-nothing | 2 |
| L93 | \| admission \| empty-rule-definition \| definition(definition) \| none \| | report-an-empty-rule-list | 1 |
| L94 | \| admission \| rule-head-arity \| rule-head(definition,rule) \| expected, observed \| | report-head-arity, seven-grounds-in-heads | 1 |
| L95 | \| admission \| duplicate-pattern-variable \| rule-head(definition,rule,parameter_position,payload_depth) \| variable \| | a-head-tests-every-tag-below-the-first, coverage-asks-for-any-head-of-variables, names-of-formed-values-in-analysis-and-rules, operand-in-the-first-rule-of-variables-is-an-analysis, report-constructor-in-an-unselectable-rule and 4 more | 2 |
| L96 | \| admission \| undeclared-pattern-choice \| rule-head(definition,rule,parameter_position,payload_depth) \| choice \| | report-undeclared-choice-in-a-pattern | 1 |
| L97 | \| admission \| pattern-alternative-out-of-range \| rule-head(definition,rule,parameter_position,payload_depth) \| choice, alternative, count \| | report-repeated-pattern-variable, report-undeclared-choice-in-a-pattern | 1 |
| L98 | \| profile \| missing-operation-row \| occurrence(definition,occurrence) for analysis or definition(definition) for rule-selection \| operation, profile \| | two-grounds-an-analysis-in-a-rule-body, report-a-missing-analysis-row | 2 |
| L100.1 | Neither E3 name has an unknown-profile ground. | a3a-runs-its-twelve-forms * |  |
| L100.2 | Dispatch all other names on their original routes, preserving document priority and the existing flat unknown-profile or located unresolvable-profile as applicable. | OTHER |  |
| L100.3 | Infer no E3 rows on that basis. | OTHER |  |
| L102.1 | Count absence of W, C or both once. | four-grounds-of-three-kinds, report-no-grant-at-all | 2 |
| L102.2 | Zero is present. | report-a-visit-of-zero, an-unmapped-number-runs-else, analysis-of-an-empty-choice-is-covered, contents-that-differ-in-one-point, context-names-choices-in-byte-order and 11 more | 1 |
| L102.3 | A missing offered mapping gives one handle ground. | grounds-come-before-the-screen | 1 |
| L102.4 | A dangling mapping is malformed. | an-unoffered-handle-maps-into-the-pool-too | 1 |
| L102.5 | Use context.export, context.admission_map, the whole offered vector and the exact selection triple. | grounds-come-before-the-screen | 1 |
| L102.6 | Ordinary ignores selection faults after syntax. | report-a-visit-of-zero, report-a-missing-analysis-row, ordinary-ignores-what-linked-exact-counts-twice | 1 |
| L102.7 | Linked-exact counts a zero visit independently of the occurrence. | ordinary-ignores-what-linked-exact-counts-twice | 1 |
| L102.8 | An absent definition or site is unknown. | report-unknown-site | 1 |
| L102.9 | A known let, analysis or non-entry definition’s entry is structural. | report-selected-inner-entry-is-structural, stop-target-is-not-a-let, a-stop-target-is-found-in-its-own-definition | 3 |
| L102.10 | Only the top entry is priced as entry. | report-selected-inner-entry-is-structural, a-stop-target-is-found-in-its-own-definition | 2 |
| L102.11 | A valid site need never be reached. | selected-site-in-an-unselectable-rule | 1 |
| L104.1 | Count each built-in redeclaration and each declaration repeating an earlier name separately. | five-grounds-in-declarations, seven-grounds-in-heads | 2 |
| L104.2 | A missing declaration and a name with no unique resolution differ. | report-redeclared-choice-resolves-to-nothing | 2 |
| L104.3 | The latter gives no missing-name or resolved-count fault. | report-redeclared-choice-resolves-to-nothing | 2 |
| L104.4 | For each root path, a missing declaration or unequal resolved count gives one descriptor ground. | context-names-choices-in-byte-order, report-choice-of-another-count-in-a-literal | 2 |
| L104.5 | Independently test the ordinal against the stored count. | four-grounds-below-a-reserved-root, two-grounds-below-a-number-out-of-range | 2 |
| L104.6 | Continue through all children. | two-grounds-below-a-number-out-of-range | 2 |
| L104.7 | Count every path, including identical label paths through repeated slots. | four-grounds-below-a-reserved-root, four-grounds-of-three-kinds, root-walk-has-a-bound | 3 |
| L104.8 | Use the root label as reference, the faulty label as catalogue_reference, the inclusive label list as path and the stored count as count. | report-choice-of-another-count-in-a-literal, report-choice-outside-the-program-in-the-input | 3 |
| L104.9 | For a literal, site is definition, a dot and occurrence joined in that order. | report-choice-of-another-count-in-a-literal | 1 |
| L104.10 | Apply A04’s three walk bounds and exact total. | root-walk-has-a-bound, root-walk-of-exactly-100000-entries | 2 |
| L106.1 | For written tags use the resolved count. | case-numbers-are-compared-as-numbers, report-constructor-number-out-of-range | 2 |
| L106.2 | Count each branch number after its first occurrence, and each resolved range fault independently. | report-repeated-branch-number-apart, three-grounds-a-repeated-number-out-of-range, two-grounds-a-number-out-of-range-covers-nothing, two-grounds-a-repeated-branch-of-no-choice | 3 |
| L106.3 | If resolved and without else, count one incomplete coverage ground when the distinct valid numbers do not cover the choice. | report-uncovered-analysis, two-grounds-a-number-out-of-range-covers-nothing | 2 |
| L106.4 | A declared count may be zero. | analysis-of-an-empty-choice-is-covered, context-names-choices-in-byte-order, a-choice-name-may-be-empty | 2 |
| L106.5 | For a choice resolved to count zero, an analysis with no branch and no else is covered, and every constructor, branch or constructor pattern checked against that resolved count has a number out of range. | analysis-of-an-empty-choice-is-covered, context-names-choices-in-byte-order, a-choice-name-may-be-empty | 3 |
| L106.6 | Count empty rules once per definition. | report-an-empty-rule-list | 1 |
| L106.7 | Count a head arity mismatch once per head independently of faults in all its written patterns. | seven-grounds-in-heads | 1 |
| L106.8 | In parameter order and outer-to-inner pattern order count each occurrence of a variable after its first within that head. | report-head-arity, report-repeated-pattern-variable, seven-grounds-in-heads | 2 |
| L106.9 | Repeated occurrences of one variable in one head denote one binder. | report-repeated-pattern-variable | 1 |
| L106.10 | A local that resolves uniquely to that binder adds no fault for the repetition. | report-repeated-pattern-variable | 1 |
| L106.11 | A spelling shared with another binder in scope still fails unique resolution. | a-local-fits-one-binder-only | 1 |
| L106.12 | Restart at the next head. | a-head-tests-every-tag-below-the-first, coverage-asks-for-any-head-of-variables, names-of-formed-values-in-analysis-and-rules, operand-in-the-first-rule-of-variables-is-an-analysis, report-constructor-in-an-unselectable-rule and 4 more | 1 |
| L106.13 | Count declaration_position, branch position, rule and payload_depth from zero and parameter_position from one. | case-numbers-are-compared-as-numbers, report-head-arity, report-position-in-declarations-written-as-an-object, report-redeclared-choice-resolves-to-nothing, report-repeated-pattern-variable and 1 more | 3 |
| L106.14 | In a3a-pair count one missing row at each written analysis and one at each ruled definition, even when unused. | operand-in-the-first-rule-of-variables-is-an-analysis, two-grounds-an-analysis-in-a-rule-body, two-grounds-two-analyses-in-one-definition, the-screen-ends-after-the-first-head-of-variables | 3 |
| L106.15 | The operation is "analysis" or "rule-selection" respectively. | report-a-missing-analysis-row | 1 |
| L108.1 | Several grounds use the existing exact-count diagnostic with exit 2 and no records. | four-grounds-of-three-kinds | 1 |
| L108.2 | One ground ends the purchase with its report. | grounds-come-before-the-screen | 1 |
| L108.3 | Only zero grounds permit the following screen. | grounds-come-before-the-screen | 1 |
| L110.1 | PROPOSED · Byte convention for E3-d and E3-e. | WORD |  |
| L110.2 | Use REF 74's obj order for output objects at every depth, including reconstructed schedule and context objects. | stop-commit-at-an-add-with-its-exact-price, a3a-runs-its-twelve-forms, context-names-choices-in-byte-order, cut-of-construction-gives-the-work-back, cut-of-work-and-construction-in-compare-names-work and 12 more | 1 |
| L110.3 | Sort keys by their UTF-8 bytes, keep array order, use compact UTF-8 without BOM or extra spaces and end each record with one LF. | stop-commit-at-an-add-with-its-exact-price, a-loop-that-ends, a-self-call-that-is-no-jump, a3a-runs-its-twelve-forms, an-unmapped-number-runs-else and 19 more | 3 |
| L110.4 | Use decimal naturals without leading zeroes, emit allowed scalar values literally, escape only double quote and backslash in allowed strings with a preceding backslash. | a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-head-without-child-asks-for-the-empty-tuple, a-loop-that-ends, a-none-from-a-bare-none-names-its-own-analysis and 27 more | 5 |
| L110.5 | Preserve normalization. | records-write-every-character-but-two-literally * |  |
| L110.6 | The input's written order still governs all positions. | report-position-in-declarations-written-as-an-object | 1 |
| L110.7 | Table alternatives separated by “or” are separate cause strings. | report-choice-outside-the-program-in-the-input * |  |
| L110.8 | Use exactly one listed locus kind. | report-choice-outside-the-program-in-the-input * |  |
| L110.9 | See BYTE-CASES.md and byte-cases.json. | SOURCE |  |
| L112.1 | B14 starts at entry. | screen-leaves-out-an-uncalled-definition | 2 |
| L112.2 | Follow calls at live sites to a fixed point. | operand-in-a-called-definition-is-an-analysis, screen-leaves-out-an-uncalled-definition | 3 |
| L112.3 | Within reached definitions visit the plain tree or all rule bodies through the first all-variable head inclusive, including alternatives regardless of predicted outcomes. | operand-in-the-first-rule-of-variables-is-an-analysis, the-screen-ends-after-the-first-head-of-variables | 2 |
| L112.4 | At each live Add, Sub, Compare and get inspect both operands, and at each live length inspect its operand, peeling any sequence of let bodies. | a-bare-none-argument-names-its-subjects-payment, names-of-formed-values-in-analysis-and-rules, operand-in-a-called-definition-is-an-analysis, operand-in-the-first-rule-of-variables-is-an-analysis, operand-of-add-ends-in-an-analysis-through-lets and 4 more | 16 |
| L112.5 | A resulting analysis gives exit 2 and no records even with zero work. | operand-of-add-ends-in-an-analysis-through-lets | 1 |
| L112.6 | Do not look through calls for this test. | operand-call-of-an-analysis-is-no-analysis | 1 |
| L112.7 | Keep earlier profiles unchanged. | OTHER |  |
| L116.1 | PROPOSED · Bind source, exact offer, conversion, descriptor, required rows, program and map identities, image, build, variant, observer, schedule and expected bytes separately on both receipts. | JUDGE |  |
| L116.2 | Require exact canonical record bytes including terminal LF and successful completion for each recorded comparison. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 53 more | 1 |
| L116.3 | Keep private events, pending frames and accesses per A12, independent cleanup evidence, then projection with every repeated path expanded. | a-head-without-child-asks-for-the-empty-tuple, a-loop-that-ends, a-self-call-that-is-no-jump, a3a-runs-its-twelve-forms, another-choice-over-the-empty-tuple-is-not-none and 12 more | 2 |
| L116.4 | Ordinary has no sample. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 53 more | 1 |
| L116.5 | Linked-exact adds the selected Commit debit and availability immediately after it, or zero debit and final availability if it never committed. | a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-loop-that-ends, a-none-from-a-bare-none-names-its-own-analysis, a-self-call-that-is-no-jump and 34 more | 3 |
| L116.6 | Preserve cut axis, interruption cause or full failure vector. | cut-of-construction-gives-the-work-back | 1 |
| L116.7 | No reader here. | a-refused-call-with-rules-tries-none, cut-of-construction-gives-the-work-back, cut-of-work-and-construction-in-compare-names-work, cut-of-work-and-construction-names-work, cut-of-work-in-sub-equal-widths and 2 more | 1 |
| L116.8 | Copy the context with offered, selection, choices, entry, grant and admitted_input once each. | report-a-visit-of-zero, context-names-choices-in-byte-order | 1 |
| L116.9 | Include canonical_zero only for a zero seeded from the catalogue and meaning_manifest only for a3b-pair. | a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut, a-head-tests-every-tag-below-the-first, a-head-without-child-asks-for-the-empty-tuple and 50 more | 2 |
| L116.10 | Include no reading. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 53 more | 1 |
| L116.11 | Use REF 5275–79’s public-projection envelope with private_projection_accesses beside projection. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 53 more | 1 |
| L116.12 | Retain public_actions [] and later_readable_state {}. | stop-commit-at-an-add-with-its-exact-price, a-failure-ends-everything-without-a-cut, a-refused-call-with-rules-tries-none, cut-of-construction-gives-the-work-back, cut-of-work-and-construction-in-compare-names-work and 10 more | 1 |
| L116.13 | Use result for returned content, stop with axis for a cut or cause for interruption, or failure with held [] and payload containing definition and arguments in order. | cut-of-construction-gives-the-work-back, stop-commit-at-the-second-visit | 2 |
| L116.14 | Render a top-level natural or natural failure argument as a JSON number. | a-failure-ends-everything-without-a-cut | 1 |
| L116.15 | Render tuples and cases as full text following REF 5221–46. | a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-head-without-child-asks-for-the-empty-tuple, a-none-from-a-bare-none-names-its-own-analysis, a-self-call-that-is-no-jump and 14 more | 1 |
| L116.16 | Preserve every repeated access, marking each access for a failure argument with its one-based failure_argument. | a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-head-without-child-asks-for-the-empty-tuple, a-loop-that-ends, a-none-from-a-bare-none-names-its-own-analysis and 17 more | 2 |
| L116.17 | Only the linked projection adds selected_debit and available. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 53 more | 2 |
| L118.1 | For E3 events written by `event_with_check`, including entry, reads, calls and tuple formation, emit `FullHold` without `replaces` where E2’s `a2-pair` emits `Hold`, include `construction_affordable` in `PairCheck` even when work fails (E2 omits it then), and omit `builtin_none` from case contribution headers as specified in E3-b’s contribution rule. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 52 more | 2 |
| L120.1 | In context.schedule use the string "no-external-interruption" or the object {"selection":[d,o,v],"after":a,"cause":c} with just these fields. | stop-commit-at-the-second-visit, the-schedule-word-is-exact | 2 |
| L120.2 | Use the supplied physical cause string c. | stop-hold-at-an-add, stop-hold-at-the-entry | 1 |
| L120.3 | Echo the schedule in start_context. | stop-commit-at-the-second-visit | 1 |
| L120.4 | This target is separate from the observer selection. | stop-commit-at-the-second-visit, a-stop-target-is-found-in-its-own-definition | 3 |
| L120.5 | Require a known priced definition and occurrence, including the actual top entry, and a positive natural visit. | stop-commit-at-the-second-visit, stop-hold-at-the-entry, stop-target-is-not-a-let, a-stop-target-is-found-in-its-own-definition, a-stop-visit-is-positive | 5 |
| L120.6 | Reject an unknown or structural target, zero visit, unsupported phase or unavailable hook as a document error before entry. | stop-target-is-not-a-let, a-stop-phase-is-one-of-three, a-stop-target-is-found-in-its-own-definition, a-stop-visit-is-positive | 7 |
| L120.7 | Bind all three hooks for each priced event. | stop-commit-at-an-add-with-its-exact-price, stop-before-quote-at-an-add, stop-hold-at-an-add, stop-hold-at-the-entry | 2 |
| L120.8 | A legal target or phase never reached causes no stop. | stop-commit-at-the-second-visit | 1 |
| L122.1 | The exact after strings are "before-quote", "hold" and "commit". | stop-commit-at-an-add-with-its-exact-price, stop-before-quote-at-an-add, stop-commit-at-the-second-visit, stop-hold-at-an-add, a-stop-phase-is-one-of-three | 1 |
| L122.2 | These denote before Quote, after full hold and after Commit respectively. | stop-before-quote-at-an-add, stop-hold-at-an-add, a-stop-before-quote-precedes-refusal-and-closes-subjects | 1 |
| L122.3 | Preserve the same after in terminal.stop with phase "HostStop", cause, site, definition, occurrence, visit, committed_prefix, committed_pair and outstanding_at_stop. | stop-commit-at-an-add-with-its-exact-price, stop-before-quote-at-an-add, stop-commit-at-the-second-visit, stop-hold-at-an-add, stop-hold-at-the-entry | 3 |
| L122.4 | For "before-quote" omit scheduled_stage, keep pending frames, use no fragments and no request, assignment, hold or debit. | stop-before-quote-at-an-add, a-stop-before-quote-precedes-refusal-and-closes-subjects | 3 |
| L122.5 | For "hold" use scheduled_stage "after_full_hold", record the outstanding full pair and release it exactly once. | stop-hold-at-an-add, stop-hold-at-the-entry | 2 |
| L122.6 | No Stage or Commit is published. | stop-hold-at-an-add, stop-hold-at-the-entry | 1 |
| L122.7 | For "commit" use scheduled_stage "after_commit" and place stop beside commit in the same paid terminal. | stop-commit-at-an-add-with-its-exact-price, stop-commit-at-the-second-visit | 1 |
| L122.8 | Preserve the publication, debit and sample with no outstanding hold. | stop-commit-at-an-add-with-its-exact-price | 1 |
| L122.9 | Interrupt before normal drops or transfer. | a-stop-before-quote-precedes-refusal-and-closes-subjects | 1 |
| L122.10 | A ruled call interrupted at any of these boundaries gives no matcher line. | a-stop-before-quote-precedes-refusal-and-closes-subjects | 1 |
| L122.11 | A WorkCheck refusal of a ruled call still emits unreached under B13. | a-refused-call-with-rules-tries-none | 1 |
| L122.12 | Unwind only the holders live at the boundary under O9. | INSIDE |  |
| L122.13 | Apply B08 below. | WORD |  |
| L124.1 | PROPOSED · Use [work,construction] for all pairs. | a-balance-falls-from-three-digits-to-one, stop-hold-at-an-add, stop-hold-at-the-entry | 2 |
| L124.2 | A site joins definition and occurrence with a dot. committed_prefix counts committed events through the boundary, committed_pair sums their debits. outstanding_at_stop is the reservation before any release. | stop-commit-at-an-add-with-its-exact-price, stop-commit-at-the-second-visit | 2 |
| L124.3 | Copy the exact cause string. | stop-hold-at-an-add, stop-hold-at-the-entry | 1 |
| L124.4 | For before-quote use REF 3655–3688's null requested and attempted_debit, false debit_attempted, empty request_prefix, fragments and hold lists and zero event_debit. | stop-before-quote-at-an-add, a-stop-before-quote-precedes-refusal-and-closes-subjects | 1 |
| L124.5 | Keep the applicable pending stacks. | a-loop-that-ends, a-self-call-that-is-no-jump, a3a-runs-its-twelve-forms, operand-call-of-an-analysis-is-no-analysis, stop-before-quote-at-an-add and 1 more | 3 |
| L124.6 | For hold retain the normal funded prefix through full hold, including arithmetic work hold and sizing where applicable. | stop-hold-at-an-add | 1 |
| L124.7 | Append exactly the HostStop and Release fragments of REF 3812–3816 with the full pair, once. | stop-hold-at-an-add, stop-hold-at-the-entry | 1 |
| L124.8 | Report zero final outstanding. | stop-hold-at-an-add, stop-hold-at-the-entry | 1 |
| L124.9 | For commit retain the ordinary paid fragments and commit object unchanged and add only the sibling terminal.stop (REF 3838–3844). | stop-commit-at-an-add-with-its-exact-price, stop-commit-at-the-second-visit | 1 |
| L124.10 | Neither earlier phase has a terminal.commit. | stop-hold-at-an-add, stop-hold-at-the-entry | 1 |
| L124.11 | No separate stop event. | stop-commit-at-an-add-with-its-exact-price, stop-commit-at-the-second-visit | 1 |
| L124.12 | The public interrupted projection has only cause within stop, no result or failure, and no value accesses. | stop-commit-at-an-add-with-its-exact-price, stop-before-quote-at-an-add, stop-commit-at-the-second-visit, stop-hold-at-an-add, stop-hold-at-the-entry and 1 more | 2 |
| L124.13 | Sample immediately after the selected Commit, otherwise use zero and final availability after release if no selected Commit occurred. | stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-loop-that-ends, a-none-from-a-bare-none-names-its-own-analysis and 30 more | 2 |
| L124.14 | A different observer selection keeps its own sample. | stop-commit-at-the-second-visit | 1 |
| L126.1 | PROPOSED · In start_context use offered and selection arrays, entry name, grant object, choices as a name-to-count object including all three built-ins, and admitted_input as its translated logical name. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut and 53 more | 3 |
| L126.2 | Use ["canonical","natural-zero"] for seeded canonical_zero. | report-a-visit-of-zero, stop-commit-at-an-add-with-its-exact-price, contents-that-differ-in-one-point, get-inside-and-outside, names-of-values-in-the-document | 2 |
| L126.3 | For a3b-pair use REF 3534–3546,3565–3569's unguarded meaning_manifest with head_coverage mapping ruled definitions to "all-variable-head" if any head consists solely of variables, else "coverage-unestablished". possible_effects is ["unmatched-call"] if any coverage is unestablished and [] otherwise. | coverage-asks-for-any-head-of-variables | 1 |
| L126.4 | No guard members. | report-a-visit-of-zero, a-balance-falls-from-three-digits-to-one, a-bare-none-argument-names-its-subjects-payment, a-failure-ends-everything-without-a-cut, a-head-tests-every-tag-below-the-first and 49 more | 1 |
| L128.1 | **B08 comparer.** Match enter and select using site, visit and activation from the verified prefix. | JUDGE |  |
| L128.2 | At stop let n be the remaining open subjects. | WORD |  |
| L128.3 | Accept exactly their n cuts in reverse nesting order, one interrupted projection and one reader iff the original purchase has reading. | a-refused-call-with-rules-tries-none, cut-of-construction-gives-the-work-back, cut-of-work-and-construction-in-compare-names-work, cut-of-work-and-construction-names-work, cut-of-work-in-sub-equal-widths and 3 more | 4 |
| L128.4 | The ceiling n+2 never authorizes a missing cut or extra line. | JUDGE |  |
| L128.5 | Only proven output failure permits a strict prefix, always incomplete. | JUDGE |  |
| L128.6 | Verify storage or transport at the next record, actual bytes, complete publications and separate cleanup. | JUDGE |  |
| L128.7 | Preserve the failed send even when publication preceded it. | JUDGE |  |
| L128.8 | Never turn incomplete into return. | JUDGE |  |
| L128.9 | CMP 262–284 and 321–333 need this before A-3b. | JUDGE |  |
| L128.10 | Use the same rule if the stop record itself matched the expected bytes. | JUDGE |  |
| L128.11 | A failed send may leave a partial next line and counts its prior private publication. | JUDGE |  |
| L128.12 | A failed storage attempt publishes no such line. | JUDGE |  |
| L132.1 | INFERENCE · checks.json indexes 180 exact files (138 original and 42 B611 gap starts). | JUDGE |  |
| L132.2 | Amounts are [W,C], paid is the cumulative debit, linked is [selected debit,available]. | JUDGE |  |
| L132.3 | Textual compound results denote expanded values. | JUDGE |  |
| L132.4 | Null result on a cut means no returned value. | JUDGE |  |
| L132.5 | Tool errors and pre-entry reports have no linked projection. | JUDGE |  |
| L132.6 | Each witness names the final row, prefix, request, discriminating premise and starts. | JUDGE |  |
| L132.7 | F funds exactly. | JUDGE |  |
| L132.8 | W, C and WC remove one on the named axes where legal. | JUDGE |  |
| L132.9 | A refusal pays only the prefix. | JUDGE |  |
| L132.10 | S_interval gives inclusive endpoints on arithmetic work refusal. | JUDGE |  |
| L132.11 | Repeated positions pay twice. | JUDGE |  |
| L132.12 | The unit controls pair first refusal with a paid occurrence. | JUDGE |  |
| L132.13 | Compare private requests even when the final result is unchanged. | JUDGE |  |
| L132.14 | For gaps/ use gap_coverage and the exact funded grant. | JUDGE |  |
| L132.15 | The selected call precedes the last local in Gap10 and Gap11. | JUDGE |  |
| L132.16 | A list in a gap result denotes ordered fields, or [choice,alternative,payload] for a case. | JUDGE |  |
| L132.17 | See BYTE-CASES.md for separate report and interruption trials. | JUDGE |  |
| L134.1 | MixA pays (56,4), including (24,2) to form fresh 2 and (28,2) for less. | FILES |  |
| L134.2 | MixB pays (43,6), matching a.1, wrapping 7 and reading arm position zero before adding 1. | FILES |  |
| L134.3 | ZeroSeed and ZeroNew separate the two zero names and subsequent ordinals. | FILES |  |
| L134.4 | G28 variants distinguish nested case cost from payload width. | FILES |  |
| L134.5 | BareArg separates structural origin from its payment. | FILES |  |
| L134.6 | Direct and ThroughLet exercise B14. | FILES |  |
| L134.7 | NoRules and NoAnalysis test whole-document grounds. | FILES |  |
| L134.8 | Fail and CallShort separate paid failure from a work cut. | FILES |  |
| L136.1 | SST-map.json binds the indexed ZIP members and reproduces S3 §7 gate and comparison for each. | FILES |  |
| L136.2 | Now retains the current route, E needs reviewed E3 support, X also needs pending-failure repair. | FILES |  |
| L136.3 | For each of the twenty mixed candidates start from the exact indexed ZIP member. | FILES |  |
| L136.4 | Preserve the written member order at every depth. | FILES |  |
| L136.5 | Delete admission_mode and rule_mode, replace the profile in place by a3b-pair and append builtin_pool containing the empty and none labels in that order. | FILES |  |
| L136.6 | Reuse existing equal entries. | FILES |  |
| L136.7 | Append any missing entries to pool, empty before none, using the collision-free labels of the corresponding candidate. | FILES |  |
| L136.8 | Change no other field, array or program order. | FILES |  |
| L136.9 | Use compact UTF-8 with one final LF. | FILES |  |
| L136.10 | Bind each result independently. | FILES |  |
| L136.11 | Scope local labels by the new file and descriptor digests. | FILES |  |
| L136.12 | Regenerate receipts and expected streams before use. | FILES |  |
| L136.13 | No ledger transfers. | FILES |  |
| L136.14 | T9 is program only. | FILES |  |
| L136.15 | See S3 213–253 for plant and derivative conditions. | FILES |  |
| L140.1 | SOURCE · Preserve previous populations. | FILES |  |
| L140.2 | A-3a adds 30 starts and A-3b adds 82 as enumerated in descriptor.populations. | FILES |  |
| L140.3 | E3 closes before A-3a only with reviewed descriptor, reference support and frozen mixed reference records. | FILES |  |
| L140.4 | A-3a also needs A-2m, S3 and P5 for G21. | FILES |  |
| L140.5 | Compare each image at the first admitting piece's exit. | FILES |  |
| L140.6 | A-3b follows its own gates. | FILES |  |
| L140.7 | No freeze, execution, qualification or advancement here. | FILES |  |
