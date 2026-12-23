# The page of delivery 0415 against the evaluator

**Verdict.** No table, price, set, range or member of the page disagrees with a record. The faults are in a few prose sentences and in pointers. In every row below the evaluator follows the owner's decisions and edition 3. No change to the evaluator is proposed.

E = page/EDITION.md, M = page/MEMBERS.md, P = page/DIVISION-PRICE.md. E3 = `compiler/m2/editions/E3/EDITION.md`. Starts are run with x offered and y a literal, unless said otherwise. The letters of table E4-b are used.

## Counts

A script split the text at sentence ends and counted table rows. I sorted them by reading; "true" means that a run or a computation agrees, not that each has a start of its own.

| Pages | Rows + sentences | True | False | Wrong pointer | Unclear | Not testable here |
|---|---|---|---|---|---|---|
| E and M | 589 + 332 = 921 | about 880 | 4 | 4 | 7 | about 26 (standing, builds, images, freezing) |

P has 28 rows and 224 sentences, mostly proof. I did not sort them one by one. What I checked of it is listed below.

## How it was checked

- `check_page.py EVALUATOR PAGE_DIR [STARTS...]` takes under a minute. It runs over 6,000 starts, about 5,500 of them its own, at borders of width, W, C and the certificate.
- It parses the tables of M. Every object of every line had exactly the members and forms of its table, and every member of every table was met.
- It evaluates the price cells and the S cells of E and compares them with the records.
- It computes whole records from the page (and E3, where the page points there). All were the same bytes. Before that I ran all 19,500 starts of `gen/*.st` once: 19,487 the same bytes, 13 refused by the screen of E4-d.
- **Seen failing.** With γ of `mul.natural` changed to 2(ab+m), it reports line 44: a=1 b=1, page 4, record 6. With `size_pass` renamed in M, it reports objects that fit no table. With "none if x = 0" taken out of the `shl` range row, it reports a changed text. With 2(m+1) for the bitwise γ in its model, it reports different bytes.
- The range table and the phase table are held by a digest of their text. Prose is not read by the script. So a changed prose sentence is not noticed.

## Differences

| Place and words | What the evaluator writes, smallest start | Who is right | Proposed words |
|---|---|---|---|
| **False.** E:38 "A result is formed on every occurrence, even if it is zero or equals an operand." | `mul` of a tuple and 3: Stage is `{"construction":0,"reference":["builtin","none"]}`. Nothing is formed and no number is taken | Evaluator. E:134 and E3-c ("a wrong-kind row hands on the admitted none"). ERRATA 1 sees it, the page is unchanged | "Each committed natural row forms its values anew (E4-c), even if one is zero or equals an operand. A wrong kind forms nothing." |
| **False.** E:55 "No price is set by a particular digit except header zero classification, or by actual result identity." | 2·2 is asked at [56,3] and 3·3 at [56,4], with the same widths | Evaluator. The page's own column c, and M:11, where the price is w and c | "The work w depends on the headers alone. The construction c is that of the result, so it can depend on digits; for a sized row it is known after the size pass." |
| **False.** E:55 "shifts bound result from width of y alone" | R is 2 for 1 shifted left by 1, and 9 for 255 shifted left by 1 | Evaluator. Table E4-b: R = a+U | "for a shift, R follows from the two widths" |
| **False.** E:5 "CHANGES.md lists such sentences of the pages." | CHANGES.md lists only passages of E3. It has none of a page of `docs/spec/evaluator/` | The draft had `pages/CHANGED-SENTENCES.md` for this; the delivery lost it. So nobody is told which sentences of BITWISE, DIVMOD or SHIFT no longer hold | Bring that list back and link it. Name CHANGES.md as the list for E3 |
| **Pointer.** M:35 `#t-fragment`, M:960 `#t-publication` | No such anchors. The tables are at `t-fragment-quote`, `-check`, `-size`, `-commit` and `t-stage` | Page | Link to those five; for `publication` to `t-stage` |
| **Pointer.** M:1237 "anything else as its text, see below" | The rule for the text stands above the table (M:1229) | Page | "see above" |
| **Pointer.** M:3 "is made from `members/table.py`" | The file is not in the delivery | Page | Take it out, or deliver the file |
| **Unclear.** E:126 "If no range applies, the member is there with `[]`, unless the table says that there is no such member." | The same wrong kind: Stage has no `digit_ranges`. The table has no row for wrong kinds | Evaluator. M:818 lists only `construction` and `reference` | Add the row "every wrong kind: no size pass; no member `digit_ranges`" |
| **Unclear.** E:144 "If the operand … is an analysis, the start gets exit 2 and no line." | In the entry: exit 2. In a definition that no reached call names: exit 0, 5 lines | Evaluator. E3-d, B14 looks at live sites only | Add "at a live site (E3-d)" |
| **Unclear.** E:16 "`divmod` is no longer among the refused members. Loops, guards, nullary calls and answer adapters still are." | A start with a top member `divmod`: exit 2, "unknown member divmod". One with `admission_mode`: exit 2 | Evaluator. E3-a names both in one list with the mode members | "`divmod` is now an operation of `prim`. No document member is added. All else that E3-a rejects is still rejected." The same words fit CHANGES.md, row "Reject admission_mode" |
| **Unclear.** E:55 T has "eight" fields "for multiply and divide" | 5 divided by 0: T is 0 | Evaluator. Table E4-b, DIVMOD-ZERO | "eight for multiply and for division by a positive number, none for division by 0" |
| **Unclear.** E:3 the header is the "kind and, for a number, its width" and the zero mark | A formed pair has the header `{"arity":2,"kind":"tuple"}` | Evaluator. M, table `header`; E3-h | Add "for a tuple its arity, for a case its choice, count and alternative". Also say that no line shows the zero mark, except as `divisor_classification` |
| **Unclear.** E:80 "S has the constructions that the two widths allow." | `divmod` at widths 3 and 2: S is 5..7. Only 5 and 6 occur | Evaluator. E:87 says so for this row; DIVMOD.md too | "S covers the constructions …; it is exact for every row but `divmod.funded`" (true for all numbers below 64) |
| **Unclear.** E:63 "Each reach gives its own value by E4-c: a read gives the same name twice" | One read written twice gives one name twice; one `add` written twice gives `["formed",1]` and `["formed",2]` | Both halves of the sentence can't hold as written | "Each reach is evaluated anew. A read gives the same name both times, a child that ends in a formation gives two names." |
| **ERRATA 2** "Before/under-hold refusal still uses primitive.route "unreached"" | At a stop before the quote the line has no `primitive` at all | Evaluator. M, row `primitive`; E3-h | "At a refusal and at a stop under the hold the route is "unreached", except for add and sub under the hold. At a stop before the quote there is no `primitive`." |
| **P:205** "NOT RUN: the project's own evaluator with this price"; **P:209–216** three scripts and three result files | The evaluator given to me pays this price. None of the six files is in the delivery | Page is out of date | Say which build ran. Deliver the files or take section 6 out |

The links of P to `docs/spec/evaluator/` are dead in the delivery. They work from `compiler/m2/editions/E4/`. There `../CHANGES.md` of E:5 will be dead instead.

## True, but easily misread

- E:13–21 "with exactly these changes". Items 4 and 7 look like changes of E3, but E3 already names the k-th value formed so and has no `interned`. The changes that show for old operations are only: `digit_ranges` for `digit_reads` (also in `order_witness`), no `accesses` in the Stage of `add` and `sub`, and the profile's name. I compared 1,500 programs of old operations under both profiles.
- E:109 "certified at W = 1 and priced at W = 2". W is what is left at the event. With two reads before it the grant must be 4 and 5. The unadorned W of a start gives another answer.
- E:113 gives operand 1 whole, then operand 2 whole. The column sweep reads them side by side. The order is that of the list, not of time.
- E:134 stands under DECIDED. The owner decided that the k-th value formed is value k. That a division numbers quotient, remainder, tuple in this order is the page's choice. It should be labelled PROPOSED.
- E:46–47 the `L` in Quote is min(a,b); the `L` of the shifts is never in a record. E:57 says it, one paragraph later.
- E:55 is the only paragraph of E that the draft did not have, and it holds three of the rows above. Taking it out would lose nothing that a record needs. Its "even if the actual pass skips places" also misleads: size pass and emission of the bitwise rows visit exactly R+1 columns in all.
- E:158 "If the event is refused before it reaches `hold` or `commit`". A visit that never comes has no effect either (E3-e). A target that is no priced site is a document error, exit 2.
- M:9 "In a text only `"` and `\` get a backslash". The reader refuses both in a start, so no record has one.

## Checked in DIVISION-PRICE

- G23 to G27 and 7 ÷ 3 at W = 103, C = 6 (P:167–171, 177): request, ending and pair left as printed.
- The price identities, both old-price differences, the schedule difference of P:154 and the bound 64/23, by formula for all widths up to 120. All five rows of P:125–129.
- Also the seven quotes, results and payments of EXAMPLES.md and the refusal 12 ÷ 5 at W 127, C 6 of HAND-COMPARE.md. All right.

## NOT RUN

- Limits of a build (E:160): numbers, prices or records too long for this evaluator.
- The theorem of P by simulation, the bound 64/19 beyond the text, G01–G22 and G28–G34, the "58 of the 68".
- Every pre-entry ground of E3-d: only four causes were tried, and their extras were not compared with E3's table.
- Image and word reads (E:126), the emitter, descriptors, digests, freezing (E:11, 164, 168).
- The step counts in REPORT.md. Whether R+1 is the right price for `and`, `or`, `xor`: the owner has not decided it, and the page says so.
