# Each misreading and the starts that notice it

SOURCE: `trials.py`, from `trials.tsv`: each line of `mis.py` planted alone in `ev.py` and run against the 895 starts, both observers. The numbers are those of [LIST.md](LIST.md). A count of 10 means ten or more. A program that crashes or hangs counts as noticed.

841 planted. **135 noticed by no start**, 123 by one alone, 583 by two or more.

## Noticed by nothing

| Trial | What is planted | What notices it now |
|---|---|---|
| 14 | true and false pass | `true-as-a-cause` |
| 18c | 0x1F passes | `a4_texts.py`, which is kept already |
| 19 | 2^23 bytes | `a4_texts.py`, which is kept already |
| 21a | leading zeros pass | `a4_texts.py`, which is kept already |
| 22c | form feed passes | `a4_texts.py`, which is kept already |
| 22d | a no-break space passes | `a4_texts.py`, which is kept already |
| 36a | admission may be a number | `number-as-admission` |
| 36b | admission_map may be a number | `number-as-admission_map` |
| 36d | program may be a number | `number-as-program` |
| 36e | batch and start may be numbers | `number-as-batch`, `number-as-start` |
| 41b | cases with another count are equal | `same-case-other-count` |
| 41d | cases aren't compared | `equal-cases` |
| 48a | a visit wider than 64 | `selected-visit-of-65-digits` |
| 48b | a visit wider than a signed 64 | `selected-visit-of-65-digits` |
| 50c | a parameter entry in a definition by rules, or only where it isn't read | `entry-as-parameter-of-rules` |
| 53b | two equal parameters in a definition by rules | `parameter-twice-with-rules` |
| 54b | the same in a definition by rules | `site-as-parameter-of-rules` |
| 55b | an empty start is refused | `empty-start` |
| 55f | an empty string in the context is refused | `empty-texts-of-the-context` |
| 55h | a dot in a label is refused | `dots-in-label-and-handle` |
| 57a | marks are refused in any choice name of the pool | `mark-in-an-unused-case` |
| 57b | marks are refused in any choice name of a site | `mark-in-a-written-case` |
| 57c | marks are refused in the choice name of an analysis | `mark-in-an-analysis` |
| 57d | marks are refused in the choice name of a pattern | `mark-in-a-pattern` |
| 61c | a call may name one site twice | `one-site-twice-in-a-call` |
| 62d | the subject sees an arm's binder | `arm-in-the-subject` |
| 70e | mul in 1024 bits | `product-of-2199-digits` |
| 75g | amount modulo 1024, shl | `shift-by-1500` |
| 83h | w is cut to 128 bits | `price-above-128-digits` |
| 85c | mul: p of 2(R+2)+1 | can't be seen in a run: 2k and 2k+1 have the same width |
| 88c | mul: c counts in 1024 | `product-of-2199-digits` |
| 150 | requested null when d is | can't be seen in a run: if S has one number, so has D |
| 152b | requested in a certified stop has s | can't be seen in a run: b is at least 3 in a certified stop, so S never has one number |
| 161b | S sub a=b=1: 1..0 | `one-less-one-without-work` |
| 230b | a pool case keeps the label of zero | `zero-inside-a-case-of-the-pool` |
| 236c | all admitted handles are uses | `empty-tuple-admitted-only` |
| 237 | uses only one deep | `empty-tuple-two-deep` |
| 237b | uses not inside | `empty-tuple-two-deep` |
| 238 | the empty tuple inside a used none doesn't count | `empty-tuple-in-a-used-none` |
| 239b | a written option.0 is a use | `written-none-is-no-use` |
| 239c | a pattern option.0 is a use | `none-in-a-pattern-is-no-use` |
| 247 | a stop under the hold takes a number | can't be seen in a run: the run ends there, so no later name can show it |
| 252e | the screen forgets sub | `analysis-in-sub` |
| 252f | the screen forgets compare | `analysis-in-compare` |
| 252o | the screen forgets get | `analysis-as-index-of-get` |
| 252p | get: the left alone | `analysis-as-index-of-get` |
| 255b | a subject isn't screened | `screen-in-a-subject` |
| 255c | arms aren't screened | `screen-in-an-arm` |
| 255d | the arguments of a call aren't screened | `screen-in-an-argument` |
| 256c | operands themselves aren't walked | `screen-in-an-operand` |
| 257c | only the first rule | `screen-in-the-second-rule` |
| 257d | a rule with a variable first ends the search | `screen-in-the-second-rule` |
| 263 | twice option: two grounds | can't be seen in a run: two grounds and three give the same: exit 2, no line |
| 265 | a fault of a pool value counts once for each label | `ground-on-two-paths` |
| 266 | a repeated branch number isn't checked again | can't be seen in a run: the first occurrence and the repetition are two grounds already |
| 264e | coverage counts numbers out of range | `out-of-range-and-not-covered` |
| 264f | an analysis of a choice with count 0 is never covered | `choice-of-none` |
| 264j | a visit 0 hides an unknown occurrence | `visit-0-of-nothing` |
| 264l | another definition's entry is unknown, not structural | `entry-of-another-definition` |
| 264p | a label twice in builtin_pool gives its ground once | `ground-listed-twice` |
| 264q | the bound of visits is 10,000 | `100000-visits` |
| 264r | no bound of visits | `100001-visits` |
| 291a | sorted by UTF-16 | `choices-beyond-the-first-plane` |
| 292d | U+2028 is escaped | `line-separator-in-a-text` |
| 304d | pending_primitives innermost first at a stop before the quote | `stop-before-the-quote-two-deep` |
| 318b | distinct variables are asked for | can't be seen in a run: a repeated variable is a ground, so no record shows the manifest |
| 318c | the last head decides | `variables-in-the-first-head` |
| 326 | argument_origin only at depth 0 | `bare-none-inside-a-pattern` |
| 332 | an analysis with a bare body gives its own origin | `bare-none-of-an-inner-analysis` |
| 337 | completed: a bare none has both | `bare-none-as-a-completed-argument` |
| 355a | an access only if in range | `index-equals-the-arity` |
| 355c | an access also at j = 0 | `index-into-the-empty-tuple` |
| 356 | in range at i = j | `index-equals-the-arity` |
| 365b | length priced by j | `length-3` |
| 389 | the choice's name isn't compared | `case-of-another-choice-of-the-same-count` |
| 398 | a tuple is a different tag | `tuple-meets-a-constructor` |
| 399b | any tuple is an empty payload | `payload-is-a-tuple-with-a-field` |
| 414 | an unmatched call cuts the subjects | `unmatched-in-a-subject` |
| 277d | mul.natural: a stop at hold comes before the refusal for construction | `mul-hold-lacks-construction` |
| 277h | and.natural: a stop at hold comes before the refusal for construction | `and-hold-lacks-construction` |
| 277i | or.natural: a stop at hold comes before the refusal for construction | `or-hold-lacks-construction` |
| 277j | xor.natural: a stop at hold comes before the refusal for construction | `xor-hold-lacks-construction` |
| 277m | shl.zero: a stop at hold comes before the PairCheck | `shl-hold-lacks-construction` |
| 447a | one item too many in a natural of the pool is overlooked | `one-too-many-in-natural-of-the-pool` |
| 447b | one item too many in a tuple of the pool is overlooked | `one-too-many-in-tuple-of-the-pool` |
| 447c | one item too many in a case of the pool is overlooked | `one-too-many-in-case-of-the-pool` |
| 447d | one item too many in a local is overlooked | `one-too-many-in-local` |
| 447e | one item too many in a literal is overlooked | `one-too-many-in-literal` |
| 447f | one item too many in a let is overlooked | `one-too-many-in-let` |
| 447h | one item too many in a tuple is overlooked | `one-too-many-in-tuple` |
| 447i | one item too many in a case is overlooked | `one-too-many-in-case` |
| 447j | one item too many in a prim is overlooked | `one-too-many-in-prim` |
| 447k | one item too many in a operands is overlooked | `one-too-many-in-operands` |
| 447l | one item too many in a length is overlooked | `one-too-many-in-length` |
| 447m | one item too many in a get is overlooked | `one-too-many-in-get` |
| 447n | one item too many in a analysis is overlooked | `one-too-many-in-analysis` |
| 447o | one item too many in a branch is overlooked | `one-too-many-in-branch` |
| 447p | one item too many in a variable is overlooked | `one-too-many-in-variable` |
| 447q | one item too many in a constructor is overlooked | `one-too-many-in-constructor` |
| 447r | one item too many in a declaration is overlooked | `one-too-many-in-declaration` |
| 447s | one item too many in a selection is overlooked | `one-too-many-in-selection` |
| 447t | one item too many in a schedule's selection is overlooked | `one-too-many-in-selection-of-the-schedule` |
| 448a | another kind at the choice of a stored case passes | `another-kind-at-the-choice-of-a-stored-case` |
| 448b | another kind at the count of a stored case passes | `another-kind-at-the-count-of-a-stored-case` |
| 448c | another kind at a variable passes | `another-kind-at-a-variable` |
| 448d | another kind at the choice of a pattern passes | `another-kind-at-the-choice-of-a-pattern` |
| 448e | another kind at the choice of a written case passes | `another-kind-at-the-choice-of-a-written-case` |
| 448f | another kind at the choice of an analysis passes | `another-kind-at-the-choice-of-an-analysis` |
| 448g | another kind at the definition of the selection passes | `another-kind-at-the-definition-of-the-selection` |
| 448h | another kind at the occurrence of the selection passes | `another-kind-at-the-occurrence-of-the-selection` |
| 448i | another kind at the visit of the selection passes | `another-kind-at-the-visit-of-the-selection` |
| 448j | another kind at a declared name passes | `another-kind-at-a-declared-name` |
| 453a | another kind passes, the number of a stored case | `wrong-at-the-number-of-a-stored-case` |
| 453b | another kind passes, the number of a written case | `wrong-at-the-number-of-a-written-case` |
| 453c | another kind passes, the number of a pattern | `wrong-at-the-number-of-a-pattern` |
| 453d | another kind passes, the number of a branch | `wrong-at-the-number-of-a-branch` |
| 453e | another kind passes, a declared count | `wrong-at-a-declared-count` |
| 453g | another kind passes, the cause | `wrong-at-the-cause` |
| 453h | another kind passes, the visit of the schedule | `wrong-at-the-visit-of-the-schedule` |
| 453i | another kind passes, a stored tuple: a text for its list | `wrong-at-the-fields-of-a-stored-tuple` |
| 453j | another kind passes, a written tuple: a text for its list | `wrong-at-the-fields-of-a-written-tuple` |
| 453k | another kind passes, two operands: a text for their list | `wrong-at-the-operands` |
| 453l | another kind passes, arguments: a text for their list | `wrong-at-the-arguments` |
| 453m | another kind passes, parameters: a text for their list | `wrong-at-the-parameters` |
| 453n | another kind passes, offered: a text for its list | `wrong-at-offered` |
| 453o | another kind passes, builtin_pool: a text for its list | `wrong-at-builtin_pool` |
| 453p | another kind passes, the digits: another than 0 and 1 | `wrong-at-the-digits` |
| 453q | another kind passes, the payload of a stored case: a label that isn't there | `wrong-at-the-payload-of-a-stored-case` |
| 449a | the count of an offered or literal case isn't compared | `offered-case-of-another-count` |
| 449b | an undeclared case at an offered or literal root is let pass | `offered-case-undeclared` |
| 449c | the count of a listed case isn't compared | `listed-case-of-another-count` |
| 449d | the number of a listed case isn't compared | `listed-case-out-of-range` |
| 451 | any option.0 is the none | `option-0-of-a-number` |
| 452 | a number just at the count covers | `out-of-range-and-not-covered` |
| 338 | the payment for the none of a bare none is another than its first one's | `bare-none-of-a-bare-none` |

## Noticed by one start alone

| Trial | What is planted | The start |
|---|---|---|
| 8 | a member divmod passes | `shows-profile-top-divmod` |
| 15a | 65 open | `refuses-65-open` |
| 15b | 63 open | `reads-64-open` |
| 16 | an empty one isn't counted | `refuses-65-open` |
| 17 | a backslash passes | `refuses-a-backslash` |
| 18a | 0x7F refused | `utf8-edges` |
| 20 | the last member wins | `refuses-a-member-twice` |
| 21b | 1.0 passes | `refuses-a-fraction` |
| 22a | CR refused | `reads-white-space` |
| 22b | tab refused | `reads-white-space` |
| 24 | builtin_pool may be missing | `refuses-no-builtin-pool` |
| 27a | root and rules | `refuses-root-and-rules` |
| 29 | a further member of the grant | `refuses-more-in-grant` |
| 30 | no grant is a ground | `refuses-no-grant` |
| 34 | any text as schedule | `refuses-another-schedule-text` |
| 35b | any scope | `refuses-another-scope` |
| 35c | any canonical | `refuses-another-canonical` |
| 35d | any hash | `refuses-another-hash` |
| 36 | the context's strings may be numbers | `refuses-a-number-as-text` |
| 36c | build may be a number | `refuses-a-number-as-text` |
| 39 | w isn't compared | `refuses-another-width` |
| 40 | two spellings are two values | `refuses-equal-contents` |
| 41a | only numbers are compared | `refuses-equal-tuples` |
| 41c | tuples aren't compared | `refuses-equal-tuples` |
| 43 | a label that isn't there is a missing handle | `refuses-an-unknown-admission` |
| 44 | offered may have two | `refuses-two-offered` |
| 45 | a repeated label in builtin_pool | `reads-a-label-twice` |
| 46a | builtin_pool: no number | `reads-a-label-twice` |
| 46c | builtin_pool: a label that isn't there passes | `refuses-an-unknown-listed-label` |
| 49c | an empty variable passes | `refuses-an-empty-variable` |
| 49d | a dot in a variable passes | `refuses-a-dot-in-variable` |
| 49e | the dot in the name of a site passes | `refuses-a-dot-in-site` |
| 49f | the dot in the name of a definition passes | `refuses-a-dot-in-definition` |
| 49g | the dot in a parameter passes | `refuses-a-dot-in-parameter` |
| 49h | the empty name of a site passes | `refuses-an-empty-site-name` |
| 49i | the empty name of a definition passes | `refuses-an-empty-definition-name` |
| 49j | the empty name of a parameter passes | `refuses-an-empty-parameter` |
| 50a | a parameter entry | `refuses-entry-as-parameter` |
| 50b | a site entry | `refuses-entry-as-site` |
| 51 | a definition can't be called entry | `reads-entry-as-definition` |
| 52 | a variable can't be called entry | `reads-entry-as-variable` |
| 53 | two equal parameters | `refuses-a-parameter-twice` |
| 54 | a parameter with the name of a site | `refuses-a-site-as-parameter` |
| 55a | an empty batch is refused | `reads-an-empty-batch` |
| 55c | an empty label is refused | `reads-an-empty-label` |
| 55d | an empty handle is refused | `reads-an-empty-handle` |
| 55e | an empty choice name is refused | `reads-an-empty-choice-name` |
| 55g | an empty cause is refused | `stops-with-an-empty-cause` |
| 56b | the mark . passes | `refuses-a-mark-in-a-listed-choice` |
| 56c | the mark ( passes | `refuses-a-mark-in-a-mapped-choice` |
| 56d | the mark ) passes | `refuses-close-bracket-in-choice` |
| 56e | the mark , passes | `refuses-comma-in-choice` |
| 56f | the mark ⟨ passes | `refuses-open-angle-in-choice` |
| 56g | the mark ⟩ passes | `refuses-close-angle-in-choice` |
| 58 | the entry may have two parameters | `refuses-an-entry-with-two-parameters` |
| 61a | a get may name one site twice | `refuses-one-site-twice-in-get` |
| 61b | a tuple may name one site twice | `refuses-one-site-twice-in-tuple` |
| 62a | the else sees an arm's binder | `refuses-an-arm-in-the-else` |
| 62b | an arm sees the others' binders | `refuses-an-arm-in-another` |
| 62c | the initializer sees the binder | `refuses-a-let-in-its-initializer` |
| 63 | the inner of two binders is taken | `refuses-a-local-of-two-binders` |
| 64 | parameters are in scope in rules | `refuses-a-parameter-in-a-rule` |
| 65a | a call without arguments | `refuses-a-call-without-arguments` |
| 65b | the arity of a call isn't checked | `refuses-too-few-arguments` |
| 66 | a literal without a label | `refuses-an-unknown-literal` |
| 70d | mul in 512 bits | `mul-18` |
| 75f | amount modulo 256, shl | `shl-90` |
| 76d | and on 256 digits | `and-75` |
| 171c | S shr near: l = 1 at b = 1 | `meets-shr-commit-work` |
| 185 | 7 is taken out at a=3, b=2 | `divmod-refused-1-wider` |
| 202 | bits(0) = 0 in the test | `cert-1-2-0-5` |
| 229b | only 0 written in decimal is the standing zero | `reads-zero-in-digits` |
| 250c | canonical_zero only for a decimal 0 | `reads-zero-in-digits` |
| 234 | the offered value is no use | `sum-of-a-pair` |
| 235 | builtin_pool is no use | `empty-tuple-listed-only` |
| 236 | literals only of reached definitions | `rules-that-nobody-calls` |
| 236b | literals only of the entry | `rules-that-nobody-calls` |
| 239 | a written empty tuple is a use | `pattern-and-case-are-no-use` |
| 250b | canonical_zero only if used, by labels | `euclid-nil` |
| 252d | the screen forgets add | `refuses-an-analysis-in-add` |
| 254 | the screen before the grounds | `ground-before-screen` |
| 256b | a definition called only from a dead rule or by an argument isn't followed | `screen-under-a-tuple-of-a-rule` |
| 255e | an initializer isn't screened | `screen-in-initializer-of-let-of-rule` |
| 255f | the payload of a case isn't screened | `screen-under-a-case-of-a-rule` |
| 257a | all rules are screened | `reads-an-analysis-in-a-dead-rule` |
| 264a | undeclared-analysis-choice with a position | `report-analysis-undeclared` |
| 264b | incomplete coverage names the choice | `report-not-covered` |
| 264c | positions of rules from 1 | `report-head-arity` |
| 264g | variables may repeat across parameters | `report-variable-twice` |
| 264m | grounds in the pool only at the root | `stored-case-number-equals-its-count` |
| 264n | a pool value that isn't used gives grounds too | `stored-case-number-equals-its-count` |
| 264o | the builtin_pool gives no grounds | `report-listed-undeclared` |
| 278b | a certified stop comes before a stop before the quote | `meets-certified-before-work` |
| 280c | a visit 0 has no effect | `refuses-a-stop-at-visit-0` |
| 280d | the entry event of another definition can be named | `refuses-a-stop-at-another-entry` |
| 292b | 0x7F is written \u007f | `utf8-edges` |
| 292c | a slash gets a backslash | `stops-with-a-cause-outside-ASCII` |
| 318d | exhaustive heads count as covering | `12-none-unmatched` |
| 319 | a head without patterns covers nothing | `rules-without-patterns` |
| 327 | argument_paid_event missing for a bare none | `bare-none-meets-a-rule` |
| 331 | a let with a bare body is paid by its initializer | `argument-through-a-let-and-an-analysis` |
| 335b | a call in last place replaces the payment | `64-open-and-a-call-in-last-place` |
| 337b | operands: a bare none has both | `analysis-inside-a-shared-operand` |
| 361b | certificate visit 1 | `certified-at-a-second-visit` |
| 365 | length: width 1 | `row-length-tuple-commit` |
| 394 | no discarded bindings | `12-none-unmatched` |
| 396 | non-empty-payload at the pattern's depth | `pattern-without-child-meets-a-payload` |
| 399c | a number as payload is let pass | `pattern-without-child-meets-a-payload` |
| 142f | compare alone: construction first | `comparison-short-of-both` |
| 277b | add.natural: a stop at hold comes before the refusal for construction | `add-ranges-HC` |
| 277c | sub.natural: a stop at hold comes before the refusal for construction | `sub-ranges-HC` |
| 277e | divmod.funded: a stop at hold comes before the refusal for construction | `meets-funded-hold-construction` |
| 277f | shl.natural: a stop at hold comes before the refusal for construction | `meets-shl-hold-construction` |
| 277g | shr.natural: a stop at hold comes before the refusal for construction | `meets-far-hold-construction` |
| 277k | divmod.zero: a stop at hold comes before the PairCheck | `stop-div0-late-w` |
| 277l | divmod.short: a stop at hold comes before the PairCheck | `meets-short-hold-construction` |
| 447g | one item too many in a call is overlooked | `refuses-a-guarded-call` |
| 453f | another kind passes, the grant | `refuses-a-grant-in-quotes` |
| 42 | a value may contain itself where it isn't used | `refuses-a-value-in-itself` |
| 276 | a stop at the Commit of a call that no rule fits gives the failure | `meets-ruled-call-commit-no-rule` |
| 314 | a visit is counted when its evaluation begins | `self-call-not-in-last-place` |
| 334 | a read of a let bound to a bare none is bare | `second-visits-in-a-callee` |
| 339 | a bare none out of a let is paid by the initializer | `argument-through-a-let-and-an-analysis` |

## Numbers without a trial

- 258: a repeated variable is a ground, so such a rule is never screened
- 392: the line would need the end of the body: the order of whole parts; seen by every start with rules
- 423: is number 102, trials 102f to 102j
- 425 to 446: they speak of limits, of judges and of compiled programs, not of an evaluator's record. See [LIMITS.md](LIMITS.md).

## Two or more

All others, with their first three starts, are in [trials.tsv](trials.tsv).
