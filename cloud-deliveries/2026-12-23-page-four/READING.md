# The draft, read by somebody who has to write an evaluator from it

Written before any report of findings was opened (2026-12-23T21:56Z). One exception: the task itself names four findings, so K1 to K4 aren't my own. All items are INFERENCE, from reading the draft and edition 3's page.

The draft is the page of `dot/0430-the-page-of-seven-corrected` with `page/PAGE.patch` of `claude/cloud-2026-12-23-page-and-design` on top. Short names: **P** EDITION.md, **M** MEMBERS.md, **D** DIVISION-PRICE.md, **E3** edition 3's page.

~~~
8baa91da3218e97ed95a3914def7401cb4b55a79bbfdace631a114a3f92f6c0a  DIVISION-PRICE.md
7917386d361bfbabc553fc5f650f25021b6e44d1a55ea371e42ef06a16c257e8  EDITION.md
509252cbce4119db51213c61e9b656cd17168fb3ce5b769dec8a6a253c2ef5d3  MEMBERS.md
~~~

## A. Sentences that two people can understand in two ways

| No. | Where | Sentence or place | Reading 1 / reading 2 |
|---|---|---|---|
| A1 | P E4-b, list under the phases | "The size pass runs also if C = 0." | for all sized rows / not for the far row of `shr`, which the line above it excepts (K1, named by the task) |
| A2 | P E4-b, table of phases | refusals of a sized row: "WorkHold, SizePass, ConstructionCheck, Release" | holds for the far row / the far row leaves SizePass out |
| A3 | P head | "E4 is E3 with seven more operations" | an E4 evaluator also runs a3a-pair and a3b-pair under E4's rules (ranges!) / those names stay with E3 and its records |
| A4 | P E4-a | "Read a4-pair as a3b-pair in E3-a to E3-e and E3-h" | E3-f and E3-g don't hold / they hold unread. E3-g has a rule: the reference has no limit on frames |
| A5 | P E4-a | the same, and E3-a: "Use descriptor.json exactly as supplied, SHA-256 2abe9e94…" | bind E3's descriptor / bind a file that doesn't exist yet |
| A6 | P E4-a, 7 | "No other member of an old operation changes" | also `profile` in `symbolic_deficit` stays / it is the profile's name and changes |
| A7 | P E4-b, digits read | "in the order given here (sweep order then operand position)" | order of the table / sort by sweep, then by operand. They differ for `shl`, where operand 2 comes first |
| A8 | P E4-b, digits read | "It says that this sweep reads every digit … It doesn't say how often" beside "The price can pay for steps that are not made" | a range is what was read / what the schedule prescribes |
| A9 | P E4-b, table of prices | `L` and `K`: L is the least amount in a shift, min(a,b) in the record of a division | one letter / two |
| A10 | P E4-b, table of prices | `U` is defined in one row by the next row | – (order only) |
| A11 | P E4-b, S and D | "S has the constructions that occur … Only for `divmod.funded` with b ≥ 2 it may have more" | S is computed by looking at what occurs / S is the table |
| A12 | P E4-b, S and D | "Two pieces that are only neighbours, such as 0 and 1..2, stay two" | as D of a point and an interval / also for sets |
| A13 | P E4-b, certified stop | "the same expression with C added to `minus`" | `minus` is C or 1+C / a new member |
| A14 | P E4-b, checks | "If both fail, the stop is for work" | `deficits` has only work / has both. The next line settles it, for a paired row only |
| A15 | P E4-c | "not among the values that the start uses (offered, written as a literal …)" | literals of all definitions / of those that are reached |
| A16 | P E4-c | "The number zero of the pool, under whatever label, has the name …" | also a zero no literal uses / only one in use. `canonical_zero` "depends on the pool alone" speaks for the first |
| A17 | P E4-e | "A refusal and a stop of the schedule before the Commit come before a limit on the length of a result" | the evaluator must not form the number before it has checked / it only decides what is reported |
| A18 | P E4-e | "Its exit is not 0" | any other number / 3, as for an incomplete intake in E3-a |
| A19 | P E4-e | "it tells the limit, the site and the visit outside the record" | where and in what words is left open / is fixed somewhere |
| A20 | P E4-e | "Target not a priced site or visit zero is a document error" | also an unknown site / only a site that is there |
| A21 | P E4-e | "After any stop come the `analysis-subject-cut` lines … Only the `rule-selection` line of a call refused for work comes before them" | an interrupted ruled call has no line at all / one after Commit. M settles it |
| A22 | P E4-b, wrong kinds | "for wrong kinds the separate rule below governs", and the table gives R 0, T 0, γ 1 | a+b is h(x)+h(y) / a wrong kind has no widths |
| A23 | P E4-b | "No one of these operations on obtained operands itself fails" | a formula for wrong kinds / a rule that no stop occurs |
| A24 | M `requested` in Quote | "`[w,null]` for a sized row" | also `add` and `sub`; the table is headed "the sixteen new rows" |
| A25 | M `primitive` | "All three are unreached if the event does not commit" and `position_check` "the event is not a committed comparison" | on a refused compare the member is there / isn't |
| A26 | M `order_witness` | `digit_ranges`: "from a−1 down to the first difference, or to 0" | one range / two, one for each operand. P's table settles it |
| A27 | D section 1 | w = 2(a+b)+5+8p+N beside w = a+b+R+T+N | equal because a+4+b+1 = a+b+5; the reader must find that alone |
| A28 | D section 1 | "Replaces the price and the schedule of the row a ≥ b on DIVMOD.md" | the rest of DIVMOD.md is part of this edition / is only its source |
| A29 | P E4-h | "Sentences of the older pages that don't hold here" | all other sentences of those pages hold / the list is an aid, and only the page counts |

## B. Words used before it is said what they mean, or never explained

| No. | Word | First used | Meaning found |
|---|---|---|---|
| B1 | value k, name of a value | P E4-a (1), (2) | E4-c |
| B2 | standing constant | P E4-a (2) | nowhere; means `["canonical","natural-zero"]` |
| B3 | admitted none | P E4-b | E4-c, only by its name; E3-b uses it without a definition too |
| B4 | sized, paired, work only | P "A sized row reads no digit", before the table of the phases | the table after it |
| B5 | certified, certificate | P E4-b, `deficits` | later, "The certified stop of `shl`" |
| B6 | S, D | P E4-b, `deficits` | next paragraph |
| B7 | bare none | P E4-c | M, `origin` |
| B8 | ground, live site | P E4-d | E3-d |
| B9 | storage failure | P E4-e | E3-b, in half a sentence |
| B10 | purchase, buy | M "The two observers buy two separate records" | E3 head |
| B11 | route | P E4-e, M | nowhere; it is the name of a row or of a result |
| B12 | pool, label, handle, offered, declaration | P, M | E3-a |
| B13 | far, near | P table of prices | there, by the condition |
| B14 | sweep | P digits read | D. The page itself gives only the names |

## C. Rules that stand only in a companion file

| No. | Rule | Where alone |
|---|---|---|
| C1 | which name each member has, and the texts `expression`, `price_row`, `kind` of a result, `source` of a slot | M |
| C2 | the order of the lines between the events | M, and in E3-c in other words |
| C3 | which payment supplied a value | M (operand), and E3-c |
| C4 | no `rule-selection` line for an interrupted call | M, and E3-e |
| C5 | the steps of a division | D section 1 |
| C6 | what else of DIVMOD, DIVMOD-ZERO, MUL, SHIFT, BITWISE, WRONG-KIND holds | those pages, which go on changing; no commit and no digest is named |
| C7 | the reader: spaces, duplicates, which names are allowed | PROGRAM-INPUT.md at an old commit, by line number (K2) |
| C8 | the grounds before entry | E3-d. P only points there |
| C9 | how a start's number text is written (`["natural",w,s]`, lowest digit first) | M and E3-a; P says nothing |
| C10 | that an empty second column in M means "always" | M |

## D. What I would have to ask before I could write the evaluator

1. Are the bytes of M part of the edition, with a digest? P says "The text has three pages" and names none.
2. Is a member of M that E3-h gives otherwise a change, or a slip? P says "this text holds", so a slip would become a rule.
3. May a definition, a parameter or a pattern variable be called `entry`? (K3)
4. Is white space allowed before the document and between its tokens? (K4)
5. What does an evaluator do with a start whose profile is a4-pair if it knows only some of the seven? E4-g speaks of the emitter alone.
6. Does the line "OWNER UNDECIDED" bind me? I'd have to choose, and two evaluators would choose alike only by luck.
7. The page speaks of today's evaluator, of a review and of patches. None of that tells me what a run does.
