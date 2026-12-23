# The set

Made by tools/build_set.py; measured on the evaluator of today. W and C are paid; events counts the priced events, the last one included if it was refused or stopped; paid counts the committed ones. The sample is that of linked-exact: selected debit, then what is available. Where the observers differ in more than the sample, both are given. The digest is the start of the SHA-256 of the whole record; whole digests are in EXPECTED.jsonl.

| Document | Sentences, the main one first | Bytes | Ending | Result | W | C | Events | Paid | Sample | Record today: ordinary, linked-exact | Under the decided rule |
|---|---|--:|---|---|--:|--:|--:|--:|---|---|---|
| [a-balance-falls-from-three-digits-to-one](a-balance-falls-from-three-digits-to-one.json) | L124.1 L110.4 | 586 | return | truth.1(633825300114114700748351602688) | 104 | 2 | 3 | 3 | [1, 0], [108, 4] | 0d44a02a9067, 3b681694661d | 5130f5f13b65, e3b557852197 |
| [a-bare-none-argument-names-its-subjects-payment](a-bare-none-argument-names-its-subjects-payment.json) | L65.3 L65.5 L65.10 L65.4 L26 | 713 | return | option.0(⟨⟩) | 5 | 0 | 5 | 5 | [1, 0], [98, 99] | 73c2a4b93d55, 151d732bcaad | the same |
| [a-call-has-no-argument-too-many](a-call-has-no-argument-too-many.json) | L15.4 | 603 | document error |  |  |  |  |  |  | none | the same |
| [a-choice-name-may-be-empty](a-choice-name-may-be-empty.json) | L15.19 L106.4 | 488 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [7, 2] | bbf2294b43dc, 7d06e2923414 | the same |
| [a-definition-has-no-root-beside-rules](a-definition-has-no-root-beside-rules.json) | L15.1 | 495 | document error |  |  |  |  |  |  | none | the same |
| [a-failure-ends-everything-without-a-cut](a-failure-ends-everything-without-a-cut.json) | L69.11 L69.12 L42 L116.14 | 828 | failure | ['f', [1]] | 4 | 0 | 4 | 4 | [1, 0], [98, 99] | f42d87a3538a, 278f01fec307 | the same |
| [a-head-tests-every-tag-below-the-first](a-head-tests-every-tag-below-the-first.json) | L69.4 | 1013 | return | 9 | 4 | 0 | 4 | 4 | [1, 0], [98, 99] | fed438ecbee4, 01c4fbe7ccd1 | the same |
| [a-head-without-child-asks-for-the-empty-tuple](a-head-without-child-asks-for-the-empty-tuple.json) | L69.5 L15.8 L59.3 | 978 | return | ⟨a.0(1),a.0(⟨1⟩),1⟩ | 17 | 4 | 11 | 11 | [1, 0], [98, 99] | 1f7255316ac0, b1ab31f012e5 | b67884bbb16b, 1f4bc24bf75f |
| [a-head-without-child-takes-a-formed-empty-tuple](a-head-without-child-takes-a-formed-empty-tuple.json) | L69.5 | 754 | return | 1 | 7 | 3 | 5 | 5 | [1, 0], [7, 3] | d9ae7807db1d, ca3b4f42d7b2 | b728ff8934d2, 59d096c2888d |
| [a-local-fits-one-binder-only](a-local-fits-one-binder-only.json) | L106.11 L15.4 | 672 | document error |  |  |  |  |  |  | none | the same |
| [a-loop-that-ends](a-loop-that-ends.json) | L71.2 L71.4 L3.5 L26 L67.1 L3.4 … | 849 | return | ⟨4⟩ | 19 | 2 | 15 | 15 | [1, 0], [88, 99] | be5c0b865a1a, a1267003e790 | 14c056b53bdd, 3131a4b6b691 |
| [a-none-from-a-bare-none-names-its-own-analysis](a-none-from-a-bare-none-names-its-own-analysis.json) | L65.4 L65.5 L67.4 | 666 | return | ⟨option.0(⟨⟩)⟩ | 5 | 2 | 3 | 3 | [1, 0], [98, 99] | 1a8d67f1105a, 46d780c9b423 | 6c90925ab805, 4c0a57bb8cb1 |
| [a-pattern-has-at-most-one-child](a-pattern-has-at-most-one-child.json) | L15.8 | 620 | document error |  |  |  |  |  |  | none | the same |
| [a-pattern-variable-has-no-dot](a-pattern-variable-has-no-dot.json) | L15.15 | 589 | document error |  |  |  |  |  |  | none | the same |
| [a-refused-call-with-rules-tries-none](a-refused-call-with-rules-tries-none.json) | L69.2 L122.11 | 654 | cut work |  | 2 | 0 | 3 | 2 | [1, 0], [1, 99] | 55af7049d62d, 90f10ff12cc7 | the same |
| [a-rejected-head-leaves-no-binding](a-rejected-head-leaves-no-binding.json) | L69.6 | 889 | return | a.1(7) | 5 | 0 | 5 | 5 | [1, 0], [31, 8] | 4e2fc5040543, aca4b81e8e2f | the same |
| [a-rule-body-does-not-see-the-parameters](a-rule-body-does-not-see-the-parameters.json) | L15.9 | 593 | document error |  |  |  |  |  |  | none | the same |
| [a-selection-has-no-fourth-part](a-selection-has-no-fourth-part.json) | L11.13 | 492 | document error |  |  |  |  |  |  | none | the same |
| [a-self-call-that-is-no-jump](a-self-call-that-is-no-jump.json) | L71.2 L71.4 L71.5 L67.1 L3.4 | 947 | return | ⟨⟨⟨⟨⟨⟨option.0(⟨⟩)⟩⟩⟩⟩⟩⟩ | 47 | 12 | 35 | 35 | [3, 2], [64, 95] | 6063a1c87fd7, 5409a88dc808 | 436629d74c59, 2be8dd31fbdd |
| [a-stop-before-quote-precedes-refusal-and-closes-subjects](a-stop-before-quote-precedes-refusal-and-closes-subjects.json) | L122.2 L122.4 L122.10 L65.13 L128.3 L69.13 … | 818 | stop before-quote | host-stop(memory) | 2 | 0 | 3 | 2 | [0, 0], [0, 0] | 32f9f7769218, 5f05dbd99fb4 | the same |
| [a-stop-phase-is-one-of-three](a-stop-phase-is-one-of-three.json) | L122.1 L120.6 | 517 | document error |  |  |  |  |  |  | none | the same |
| [a-stop-target-is-found-in-its-own-definition](a-stop-target-is-found-in-its-own-definition.json) | L120.4 L120.5 L120.6 | 586 | document error |  |  |  |  |  |  | none | the same |
| [a-stop-visit-is-positive](a-stop-visit-is-positive.json) | L120.5 L120.6 | 501 | document error |  |  |  |  |  |  | none | the same |
| [a3a-runs-its-twelve-forms](a3a-runs-its-twelve-forms.json) | L9.4 L9.7 L9.8 L100.1 L28 L49.9 … | 967 | return | ⟨option.0(⟨⟩),9,order.2(⟨⟩)⟩ | 153 | 16 | 19 | 19 | [1, 0], [199, 99] | 24c97bde602a, 86aa4dcd21b2 | 466da908e877, 0e83925829dc |
| [an-unmapped-number-runs-else](an-unmapped-number-runs-else.json) | L67.3 L67.5 | 635 | return | 6 | 3 | 0 | 3 | 3 | [1, 0], [2, 0] | aa2c2770a0e9, fdf52d141e56 | the same |
| [an-unoffered-handle-maps-into-the-pool-too](an-unoffered-handle-maps-into-the-pool-too.json) | L102.4 L75.2 | 498 | document error |  |  |  |  |  |  | none | the same |
| [analysis-of-an-empty-choice-is-covered](analysis-of-an-empty-choice-is-covered.json) | L106.4 L106.5 | 565 | return | option.0(⟨⟩) | 2 | 0 | 2 | 2 | [1, 0], [1, 0] | 7ff1af5cac71, e9f6513d91bd | the same |
| [another-choice-over-the-empty-tuple-is-not-none](another-choice-over-the-empty-tuple-is-not-none.json) | L49.10 L59.3 L13.6 | 697 | return | ⟨option.0(⟨⟩),a.0(⟨⟩),a.0(⟨⟩)⟩ | 16 | 7 | 7 | 7 | [1, 0], [98, 99] | 67512bd2da02, 7b8480f9c719 | fbc4b4382ad4, 3d019a204f48 |
| [binary-has-w-digits](binary-has-w-digits.json) | L13.1 L13.2 | 526 | document error |  |  |  |  |  |  | none | the same |
| [binary-two-digits-high-digit-is-one](binary-two-digits-high-digit-is-one.json) | L13.2 | 542 | document error |  |  |  |  |  |  | none | the same |
| [builtin-pool-is-required](builtin-pool-is-required.json) | L11.15 | 466 | document error |  |  |  |  |  |  | none | the same |
| [canonical-is-K0](canonical-is-K0.json) | L11.8 | 505 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [98, 99] | d962514a4368, 8cdb1712dac0 | document error |
| [case-numbers-are-compared-as-numbers](case-numbers-are-compared-as-numbers.json) | L106.1 L89 L28 L67.2 L106.13 | 638 | return | 5 | 8 | 2 | 4 | 4 | [1, 0], [98, 99] | 1cf9c5c84bf6, 5b61b83cc6bf | 958971f4b851, 9e75b2913da7 |
| [child-names-a-site](child-names-a-site.json) | L15.2 L15.4 | 508 | document error |  |  |  |  |  |  | none | the same |
| [choice-name-has-no-closing-bracket](choice-name-has-no-closing-bracket.json) | L15.20 L15.21 | 534 | document error |  |  |  |  |  |  | none | the same |
| [contents-that-differ-in-one-point](contents-that-differ-in-one-point.json) | L13.4 L13.8 | 856 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [1, 0] | c852be5eab19, d47077c5b2a1 | the same |
| [context-names-choices-in-byte-order](context-names-choices-in-byte-order.json) | L126.1 L110.3 L116.8 L104.4 | 555 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [1, 0] | f792f1e7f578, 2fdc8a2b81b6 | the same |
| [coverage-asks-for-any-head-of-variables](coverage-asks-for-any-head-of-variables.json) | L126.3 | 711 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [1, 0] | a3e8e1f978b2, 783f303303da | the same |
| [cut-of-construction-gives-the-work-back](cut-of-construction-gives-the-work-back.json) | L53.10 L53.11 L51.3 L116.6 L116.13 | 579 | cut construction |  | 3 | 0 | 4 | 3 | [0, 0], [29, 0] | 4ca6d32ca21e, e7991014c9a5 | the same |
| [cut-of-work-and-construction-in-compare-names-work](cut-of-work-and-construction-in-compare-names-work.json) | L51.1 | 593 | cut work |  | 3 | 0 | 4 | 3 | [0, 0], [2, 0] | a72cbd1f7be1, 9e6b978c5b94 | the same |
| [cut-of-work-and-construction-names-work](cut-of-work-and-construction-names-work.json) | L51.1 L51.2 | 571 | cut work |  | 3 | 0 | 4 | 3 | [1, 0], [5, 1] | e6af668e4db6, e35bb4b7464f | the same |
| [cut-of-work-in-sub-equal-widths](cut-of-work-in-sub-equal-widths.json) | L53.2 L53.3 L53.5 L53.7 L53.8 | 575 | cut work |  | 3 | 0 | 4 | 3 | [1, 0], [19, 1] | 010490c722d1, eb8c4ec0e615 | the same |
| [cut-of-work-in-sub-one-wider](cut-of-work-in-sub-one-wider.json) | L53.2 L53.3 L53.5 L53.7 L53.8 | 572 | cut work |  | 3 | 0 | 4 | 3 | [1, 0], [19, 0] | 68b15559e76d, 5bd2e03f3fcc | the same |
| [cuts-close-open-subjects-inside-out](cuts-close-open-subjects-inside-out.json) | L69.13 L49.3 L49.5 L53.4 L53.8 L128.3 | 729 | cut work |  | 3 | 0 | 4 | 3 | [1, 0], [2, 99] | 987363db25e5, 0bdcac8d7ba2 | the same |
| [equal-tuples-in-the-pool-are-refused](equal-tuples-in-the-pool-are-refused.json) | L13.4 | 519 | document error |  |  |  |  |  |  | none | the same |
| [every-builtin-pool-label-resolves](every-builtin-pool-label-resolves.json) | L11.16 | 535 | document error |  |  |  |  |  |  | none | the same |
| [five-grounds-in-declarations](five-grounds-in-declarations.json) | L104.1 L13.9 L86 | 567 | 5 grounds |  |  |  |  |  |  | none | the same |
| [four-grounds-below-a-reserved-root](four-grounds-below-a-reserved-root.json) | L104.7 L13.5 L87 L13.7 L104.5 | 576 | 4 grounds |  |  |  |  |  |  | none | the same |
| [four-grounds-of-three-kinds](four-grounds-of-three-kinds.json) | L75.3 L75.4 L108.1 L102.1 L81 | 588 | 4 grounds |  |  |  |  |  |  | none | the same |
| [get-inside-and-outside](get-inside-and-outside.json) | L33 L34 L51.4 L51.5 L51.6 L19.6 | 947 | return | ⟨2,4,option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩)⟩ | 44 | 6 | 17 | 17 | [1, 0], [98, 99] | fbdb0ab9d481, a9513e082018 | 871af2a467fd, 7bf4f7f3855d |
| [grounds-come-before-the-screen](grounds-come-before-the-screen.json) | L75.7 L108.2 L108.3 L75.5 L102.5 L85 … | 594 | report | category "admission", cause "unadmitted-handle", locus {"admission_map": "M", "kind": "handle", "offered": ["k"]} |  |  |  |  |  | 2b9f6fbc46b3, 37ac872cf804 | the same |
| [hash-is-H0](hash-is-H0.json) | L11.8 | 500 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [98, 99] | 7ab9d1f33685, 5729fd4d2e5f | document error |
| [names-of-a-length-the-document-has](names-of-a-length-the-document-has.json) | L59.9 L36 | 640 | return | ⟨2,2⟩ | 16 | 7 | 6 | 6 | [1, 0], [98, 99] | a2da13c1d41a, ff8eff6c5c4b | fa912d7b589d, 1733be1a3e2e |
| [names-of-formed-values-in-analysis-and-rules](names-of-formed-values-in-analysis-and-rules.json) | L59.7 L59.9 L59.8 L11.25 L13.6 L69.3 … | 1107 | failure | ['f', ['⟨1⟩', '⟨1⟩']] | 20 | 8 | 12 | 12 | [1, 0], [98, 99] | 771e5cd810df, bf88cc7e6d0a | 034295db3341, 29de76cec714 |
| [names-of-tuples-with-the-same-parts-in-another-order](names-of-tuples-with-the-same-parts-in-another-order.json) | L59.8 | 688 | return | ⟨⟨1,2⟩,⟨2,1⟩⟩ | 22 | 9 | 8 | 8 | [1, 0], [98, 99] | b2c32eb06961, 25f2f3a8177f | 0e73cd5846c2, 36198b28f0ad |
| [names-of-values-in-the-document](names-of-values-in-the-document.json) | L59.2 L59.3 L59.5 L59.10 L11.25 | 916 | return | ⟨0,⟨2⟩,⟨⟩,option.0(⟨⟩),4⟩ | 85 | 16 | 13 | 13 | [29, 3], [228, 89] | 4d36bf385ddf, 40f13fccbdd4 | d0cc1aefdac4, 284c2b463671 |
| [no-other-member-in-the-definition](no-other-member-in-the-definition.json) | L11.21 L11.23 | 533 | document error |  |  |  |  |  |  | none | the same |
| [no-other-member-in-the-program](no-other-member-in-the-program.json) | L11.21 L11.23 | 530 | document error |  |  |  |  |  |  | none | the same |
| [no-site-is-called-entry](no-site-is-called-entry.json) | L15.14 | 492 | document error |  |  |  |  |  |  | none | the same |
| [no-site-stands-apart](no-site-stands-apart.json) | L15.13 | 504 | document error |  |  |  |  |  |  | none | the same |
| [no-unknown-member-at-the-top](no-unknown-member-at-the-top.json) | L11.21 L11.23 | 496 | document error |  |  |  |  |  |  | none | the same |
| [one-site-at-both-places-of-a-prim](one-site-at-both-places-of-a-prim.json) | L15.5 L15.11 L15.12 L65.9 L65.7 | 618 | return | 12 | 103 | 10 | 10 | 10 | [1, 0], [165, 96] | d6c663f48f2f, 710c3009042f | 2130401a9986, 66067b98e840 |
| [only-one-handle-is-offered](only-one-handle-is-offered.json) | L11.7 | 502 | document error |  |  |  |  |  |  | none | the same |
| [operand-call-of-an-analysis-is-no-analysis](operand-call-of-an-analysis-is-no-analysis.json) | L112.6 | 725 | return | option.0(⟨⟩) | 8 | 0 | 6 | 6 | [1, 0], [98, 99] | a2793cd10849, ca9b606b757c | the same |
| [operand-in-a-called-definition-is-an-analysis](operand-in-a-called-definition-is-an-analysis.json) | L112.2 L112.4 | 787 | analysis as operand |  |  |  |  |  |  | none | the same |
| [operand-in-the-first-rule-of-variables-is-an-analysis](operand-in-the-first-rule-of-variables-is-an-analysis.json) | L112.3 | 827 | analysis as operand |  |  |  |  |  |  | none | the same |
| [operand-of-add-ends-in-an-analysis-through-lets](operand-of-add-ends-in-an-analysis-through-lets.json) | L112.4 L112.5 | 719 | analysis as operand |  |  |  |  |  |  | none | the same |
| [operand-of-compare-is-an-analysis](operand-of-compare-is-an-analysis.json) | L112.4 | 631 | analysis as operand |  |  |  |  |  |  | none | the same |
| [operand-of-sub-is-an-analysis](operand-of-sub-is-an-analysis.json) | L112.4 | 623 | analysis as operand |  |  |  |  |  |  | none | the same |
| [ordinary-ignores-what-linked-exact-counts-twice](ordinary-ignores-what-linked-exact-counts-twice.json) | L102.6 L102.7 L75.3 | 480 | return; linked-exact: 2 grounds | 1 | 2 | 0 | 2 | 2 |  | 7b0108f91c37, refused | the same |
| [parameter-is-not-entry](parameter-is-not-entry.json) | L15.17 L15.18 | 582 | document error |  |  |  |  |  |  | none | the same |
| [parameters-are-distinct-with-rules](parameters-are-distinct-with-rules.json) | L15.17 L15.18 | 643 | document error |  |  |  |  |  |  | none | the same |
| [pool-numeral-and-binary-are-one-content](pool-numeral-and-binary-are-one-content.json) | L13.4 | 553 | document error |  |  |  |  |  |  | none | the same |
| [prices-of-compare](prices-of-compare.json) | L30 L31 L49.11 L49.12 L49.13 L59.8 … | 965 | return | ⟨order.0(⟨⟩),order.2(⟨⟩),order.1(⟨⟩),order.0(⟨⟩),order.2(⟨⟩)⟩ | 178 | 16 | 17 | 17 | [1, 0], [199, 99] | 1ff0d3ee98ef, 7ad692454127 | 1aeee4041572, 25a0d8a2a027 |
| [prices-of-length](prices-of-length.json) | L36 L37 | 759 | return | ⟨0,3,option.0(⟨⟩),option.0(⟨⟩)⟩ | 26 | 8 | 10 | 10 | [1, 0], [98, 99] | 5ec08f85bf55, 49f0acc2e6dc | a96d79445532, dc9c9199e076 |
| [prices-of-sub](prices-of-sub.json) | L44 | 848 | return | ⟨0,0,5,2⟩ | 159 | 12 | 14 | 14 | [1, 0], [199, 99] | 265f73c067a9, 02a8448bb7dd | f71bee7848ad, ec2e0c84707c |
| [reader-no-escapes](reader-no-escapes.json) | L11.12 | 512 | document error |  |  |  |  |  |  | none | the same |
| [records-write-every-character-but-two-literally](records-write-every-character-but-two-literally.json) | L110.4 L110.5 | 601 | return | é  .0(1) | 2 | 0 | 2 | 2 | [1, 0], [1, 0] | 91a695803111, 8228a521a653 | the same |
| [report-a-missing-analysis-row](report-a-missing-analysis-row.json) | L98 L106.15 L9.12 | 572 | report; linked-exact: 2 grounds | category "profile", cause "missing-operation-row", locus {"definition": "d", "kind": "occurrence", "occurrence": "x"}, operation "analysis", profile "a3a-pair" |  |  |  |  |  | dbe97abd6704, refused | the same |
| [report-a-visit-of-zero](report-a-visit-of-zero.json) | L82 L77.1 L77.2 L126.1 L116.8 | 576 | return; linked-exact: report | 0 | 2 | 0 | 2 | 2 |  | 1f0dfa973a78, c9d4760e4ab3 | the same |
| [report-an-empty-rule-list](report-an-empty-rule-list.json) | L93 L106.6 | 531 | 2 grounds |  |  |  |  |  |  | none | the same |
| [report-choice-of-another-count-in-a-literal](report-choice-of-another-count-in-a-literal.json) | L87 L104.4 L104.9 L104.8 | 565 | report | alternative 1, catalogue_reference "c", category "admission", cause "choice-descriptor-outside-program", choice "a", count 3, locus {"definition": "d", "kind": "literal", "occurrence": "x", "reference": "c", "site": "d.x"}, path ["c"] |  |  |  |  |  | 14d1e3d9c0f2, f5fc3ec87304 | the same |
| [report-choice-outside-the-program-in-the-input](report-choice-outside-the-program-in-the-input.json) | L87 L104.8 L110.7 L110.8 | 585 | report | alternative 1, catalogue_reference "c", category "admission", cause "choice-descriptor-outside-program", choice "z", count 2, locus {"handle": "h", "kind": "input", "reference": "o"}, path ["o", "c"] |  |  |  |  |  | 8a3c3c94cc02, 0414650313d0 | the same |
| [report-constructor-in-an-unselectable-rule](report-constructor-in-an-unselectable-rule.json) | L15.10 L28 L88 L89 | 723 | report | alternative 5, category "admission", cause "case-number-out-of-range", choice "a", count 2, locus {"definition": "f", "kind": "constructor", "occurrence": "w"} |  |  |  |  |  | 8a47ef2e7d5b, 3d3649cbc8dd | the same |
| [report-constructor-number-out-of-range](report-constructor-number-out-of-range.json) | L89 L106.1 | 558 | report | alternative 2, category "admission", cause "case-number-out-of-range", choice "a", count 2, locus {"definition": "d", "kind": "constructor", "occurrence": "x"} |  |  |  |  |  | 934223a5cf39, 00f3d864683b | the same |
| [report-head-arity](report-head-arity.json) | L94 L106.13 L15.10 L106.8 | 680 | report | category "admission", cause "rule-head-arity", expected 1, locus {"definition": "f", "kind": "rule-head", "rule": 1}, observed 2 |  |  |  |  |  | 13d3e6d609c9, 88cae7d545b6 | the same |
| [report-no-grant-at-all](report-no-grant-at-all.json) | L81 L102.1 L75.5 | 499 | report | category "configuration", cause "missing-required-grant", locus {"export": "b", "kind": "export"} |  |  |  |  |  | 7567a051fafe, 6e8f412493fd | the same |
| [report-position-in-declarations-written-as-an-object](report-position-in-declarations-written-as-an-object.json) | L110.6 L11.12 L106.13 | 558 | report | category "admission", cause "built-in-choice-redeclared", choice "option", locus {"declaration_position": 1, "kind": "declaration"} |  |  |  |  |  | 2da31af33b39, b8b7be909f84 | the same |
| [report-redeclared-choice-resolves-to-nothing](report-redeclared-choice-resolves-to-nothing.json) | L104.2 L104.3 L86 | 572 | report | category "admission", cause "built-in-choice-redeclared", choice "order", locus {"declaration_position": 0, "kind": "declaration"} |  |  |  |  |  | d731a3ab4c52, 7fd10d189e8a | the same |
| [report-repeated-branch-number-apart](report-repeated-branch-number-apart.json) | L106.2 L91 | 647 | report | alternative 1, category "admission", cause "duplicate-branch-number", choice "a", count 2, locus {"definition": "d", "kind": "occurrence", "occurrence": "x"}, position 2 |  |  |  |  |  | 94198d47db85, d4cefa8aa33d | the same |
| [report-repeated-pattern-variable](report-repeated-pattern-variable.json) | L95 L106.8 L106.9 L106.10 L106.12 | 740 | report | category "admission", cause "duplicate-pattern-variable", locus {"definition": "f", "kind": "rule-head", "parameter_position": 2, "payload_depth": 1, "rule": 0}, variable "y" |  |  |  |  |  | 3a7bab797ade, bc64531cb46a | the same |
| [report-selected-inner-entry-is-structural](report-selected-inner-entry-is-structural.json) | L84 L102.9 L102.10 | 620 | return; linked-exact: report | 1 | 4 | 0 | 4 | 4 |  | 10529b0675ba, 22e4711639b0 | the same |
| [report-shared-operand-is-one-site](report-shared-operand-is-one-site.json) | L15.12 L15.11 | 586 | report | alternative 5, category "admission", cause "case-number-out-of-range", choice "a", count 2, locus {"definition": "d", "kind": "constructor", "occurrence": "y"} |  |  |  |  |  | 05b839af38b3, 492a57cde0ff | the same |
| [report-uncovered-analysis](report-uncovered-analysis.json) | L92 L106.3 L77.5 | 581 | report | category "admission", cause "incomplete-case-coverage", locus {"definition": "d", "kind": "occurrence", "occurrence": "x"} |  |  |  |  |  | fba6b7052002, a5b31f3b614b | the same |
| [report-undeclared-choice-in-a-pattern](report-undeclared-choice-in-a-pattern.json) | L96 L77.7 | 669 | report | category "admission", cause "undeclared-pattern-choice", choice "z", locus {"definition": "f", "kind": "rule-head", "parameter_position": 1, "payload_depth": 1, "rule": 0} |  |  |  |  |  | c0763f5398ca, 744a0b499279 | the same |
| [report-unknown-site](report-unknown-site.json) | L83 L102.8 | 505 | return; linked-exact: report | 1 | 2 | 0 | 2 | 2 |  | 6e98729105a7, 2851cf7fc6da | the same |
| [report-writes-names-literally](report-writes-names-literally.json) | L110.4 L77.4 L88 | 543 | report | alternative 0, category "admission", cause "undeclared-choice", choice "é", locus {"definition": "d", "kind": "constructor", "occurrence": "x"} |  |  |  |  |  | 24722875a8a2, f7d7b963e871 | the same |
| [reserved-labels-allow-no-shared-site](reserved-labels-allow-no-shared-site.json) | L11.17 L15.11 L15.13 | 510 | document error |  |  |  |  |  |  | none | the same |
| [root-walk-has-a-bound](root-walk-has-a-bound.json) | L104.10 L75.2 | 1020 | document error |  |  |  |  |  |  | none | the same |
| [root-walk-of-exactly-100000-entries](root-walk-of-exactly-100000-entries.json) | L104.10 | 1041 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [1, 0] | fc4a096d8ca2, 9db96215e91c | the same |
| [screen-leaves-out-an-uncalled-definition](screen-leaves-out-an-uncalled-definition.json) | L112.1 L112.2 | 668 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [1, 0] | 0ab9a00d882e, c356eee465ff | the same |
| [selected-site-in-an-unselectable-rule](selected-site-in-an-unselectable-rule.json) | L102.11 | 682 | return | 1 | 2 | 0 | 2 | 2 | [0, 0], [0, 0] | 27d3fd4ad265, 2cc87f279380 | the same |
| [seven-grounds-in-heads](seven-grounds-in-heads.json) | L106.7 L106.8 L106.12 L104.1 L94 L75.3 | 748 | 7 grounds |  |  |  |  |  |  | none | the same |
| [site-key-is-not-empty](site-key-is-not-empty.json) | L15.16 L15.18 | 509 | document error |  |  |  |  |  |  | none | the same |
| [start-label-with-an-at@sign](start-label-with-an-at%40sign.json) | L11.18 L15.19 | 515 | return | 1 | 2 | 0 | 2 | 2 | [1, 0], [1, 0] | 50307a2ef537, 6e630670d56b | the same |
| [stop-before-quote-at-an-add](stop-before-quote-at-an-add.json) | L120.7 L122.1 L122.2 L122.3 L122.4 L124.4 … | 655 | stop before-quote | power-loss | 4 | 0 | 5 | 4 | [0, 0], [95, 99] | b93e2687e74a, 3030634c5427 | the same |
| [stop-commit-at-an-add-with-its-exact-price](stop-commit-at-an-add-with-its-exact-price.json) | L122.7 L122.8 L124.9 L51.2 L53.12 L124.13 … | 763 | stop commit | timer | 27 | 1 | 4 | 4 | [24, 1], [0, 0] | 1aba8c3787ef, 935b908d8e13 | ca798c08e962, a016a0dc4520 |
| [stop-commit-at-the-second-visit](stop-commit-at-the-second-visit.json) | L120.4 L3.4 L122.3 L25 L124.5 L124.14 … | 706 | stop commit | power-loss | 15 | 6 | 9 | 9 | [3, 2], [92, 97] | 58bb7631de03, 9a398142aec9 | 87e7fed120f1, 31db60da1bf8 |
| [stop-hold-at-an-add](stop-hold-at-an-add.json) | L120.7 L122.1 L122.2 L122.3 L122.5 L122.6 … | 639 | stop hold | power-loss | 4 | 0 | 5 | 4 | [0, 0], [95, 99] | e39d1af907b2, c52c104bffca | the same |
| [stop-hold-at-the-entry](stop-hold-at-the-entry.json) | L120.5 L120.7 L122.5 L122.6 L124.7 L124.8 … | 551 | stop hold | power-loss | 0 | 0 | 1 | 0 | [0, 0], [99, 99] | 215579aba3d4, b77c7291c18f | the same |
| [stop-target-is-not-a-let](stop-target-is-not-a-let.json) | L120.6 L102.9 L84 L120.5 | 591 | document error |  |  |  |  |  |  | none | the same |
| [the-context-names-a-build](the-context-names-a-build.json) | L11.14 | 477 | document error |  |  |  |  |  |  | none | the same |
| [the-else-does-not-see-the-arm-binding](the-else-does-not-see-the-arm-binding.json) | L15.7 | 576 | document error |  |  |  |  |  |  | none | the same |
| [the-index-of-get-is-no-analysis](the-index-of-get-is-no-analysis.json) | L112.4 | 586 | analysis as operand |  |  |  |  |  |  | none | the same |
| [the-reader-refuses-a-repeated-member](the-reader-refuses-a-repeated-member.json) | L11.12 | 496 | document error |  |  |  |  |  |  | none | the same |
| [the-schedule-word-is-exact](the-schedule-word-is-exact.json) | L120.1 | 465 | document error |  |  |  |  |  |  | none | the same |
| [the-screen-ends-after-the-first-head-of-variables](the-screen-ends-after-the-first-head-of-variables.json) | L112.3 | 752 | return | 1 | 4 | 0 | 4 | 4 | [1, 0], [399, 400] | 695fcc0de0ac, de9e1f742f86 | the same |
| [there-is-no-admission-mode](there-is-no-admission-mode.json) | L11.10 L11.19 L11.20 L11.22 | 505 | document error |  |  |  |  |  |  | none | the same |
| [there-is-no-call-without-arguments](there-is-no-call-without-arguments.json) | L11.10 L15.4 L26 | 545 | document error |  |  |  |  |  |  | none | the same |
| [there-is-no-divmod](there-is-no-divmod.json) | L11.10 L15.3 | 516 | document error |  |  |  |  |  |  | none | the same |
| [there-is-no-fixture-key](there-is-no-fixture-key.json) | L11.19 L11.20 | 502 | document error |  |  |  |  |  |  | none | the same |
| [three-grounds-a-repeated-number-out-of-range](three-grounds-a-repeated-number-out-of-range.json) | L106.2 | 647 | 3 grounds |  |  |  |  |  |  | none | the same |
| [tuple-of-get-is-an-analysis](tuple-of-get-is-an-analysis.json) | L112.4 | 612 | analysis as operand |  |  |  |  |  |  | none | the same |
| [two-grounds-a-number-out-of-range-covers-nothing](two-grounds-a-number-out-of-range-covers-nothing.json) | L106.3 L106.2 L92 | 632 | 2 grounds |  |  |  |  |  |  | none | the same |
| [two-grounds-a-repeated-branch-of-no-choice](two-grounds-a-repeated-branch-of-no-choice.json) | L106.2 L90 | 595 | 3 grounds |  |  |  |  |  |  | none | the same |
| [two-grounds-an-analysis-in-a-rule-body](two-grounds-an-analysis-in-a-rule-body.json) | L106.14 L98 L9.12 | 689 | 2 grounds |  |  |  |  |  |  | none | the same |
| [two-grounds-below-a-number-out-of-range](two-grounds-below-a-number-out-of-range.json) | L104.6 L104.5 L13.7 | 586 | 2 grounds |  |  |  |  |  |  | none | the same |
| [two-grounds-two-analyses-in-one-definition](two-grounds-two-analyses-in-one-definition.json) | L106.14 | 642 | 2 grounds |  |  |  |  |  |  | none | the same |
| [wide-numbers](wide-numbers.json) | L19.6 L59.8 L23 L44 | 932 | return | ⟨18446744073709551616,18446744073709551615,order.2(⟨⟩),1000000000000000007⟩ | 1359 | 196 | 14 | 14 | [1, 0], [1999, 300] | 1cb1ac99ecdc, 7946f4284042 | 434219011a5a, 663b02d8beca |
| [wrong-kinds-in-compare](wrong-kinds-in-compare.json) | L32 L49.8 L49.9 L49.10 | 811 | return | ⟨option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩)⟩ | 27 | 4 | 11 | 11 | [1, 0], [98, 99] | 7b883321df42, 04d1fba43053 | 8fbbceacffc0, 3bb5cec67b7f |
| [wrong-kinds-in-get](wrong-kinds-in-get.json) | L35 | 768 | return | ⟨option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩)⟩ | 29 | 4 | 11 | 11 | [1, 0], [98, 99] | 198be2c35c06, 135ada270262 | af2265626bbb, 42b29d89b89e |
| [wrong-kinds-in-sub](wrong-kinds-in-sub.json) | L45 L49.8 L49.9 L49.10 L24 | 795 | return | ⟨option.0(⟨⟩),option.0(⟨⟩),option.0(⟨⟩)⟩ | 27 | 4 | 11 | 11 | [1, 0], [98, 99] | f285c1d517a1, 1fd52d585aed | d46089e5bb10, a385b53094fd |
