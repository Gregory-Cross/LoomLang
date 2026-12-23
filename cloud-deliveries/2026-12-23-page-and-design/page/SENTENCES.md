# The page of the seven operations, sentence by sentence

Page: dot/0430, folder `page/`. E = EDITION.md, M = MEMBERS.md, P = DIVISION-PRICE.md, with their line numbers. E3 = `compiler/m2/editions/E3/EDITION.md` at 93fdc265. "Evaluator" = main at 93fdc265 with the four patches of `seven-in-todays-evaluator`, built here with OCaml 4.14.1, all pins equal. Statements are INFERENCE from my reading and runs unless marked.

**Result.** Every table is right: prices, sets S, ranges, phases, members. The faults are in the prose. Three sentences are false, five mislead, twelve can be read in two ways, and three things are called decided that aren't in the decisions given to me. All are corrected in [PAGE.patch](PAGE.patch).

## Evidence for the tables

| What | Runs | Different |
|---|---:|---:|
| my twelve starts from the page alone, both observers ([twelve/](twelve/)) | 24 | 0, after one start of mine was repaired |
| the same deriver on the 580 starts of the evaluator's author (10 runs use `length` or `get`, which it doesn't model; 4 end at the build's limit) | 1,146 | 0 |
| on the 28 starts by hand and the 99 wide ones of the review | 254 | 0 |
| the sets S, R ≥ c, the ranges' count R+1, and the schedule of P section 1 step by step, for all numbers below 128 ([checks/tables.py](checks/tables.py)) | 86,564 checks | 0 |

Seen to fail: seven faults planted in the deriver, one at a time, gave 2 to 12 different records of 24. Three planted in `tables.py` gave 6, 3,418 and 10,796 wrong checks.

## Called decided, and it isn't

| Place | Words | Finding |
|---|---|---|
| E:9 | "and the bitwise ones are built first" | Not among the decisions given to me. The order of building is no rule of an edition. Taken out |
| E:9 | "The logical store retains neither content nor header of a dead value …" | E3-c has it as PROPOSED. Moved to a paragraph of its own, PROPOSED |
| E:9 | "SOURCE: the task's statement of the owner's decisions" | A builder can't look that up. DECISIONS.md has no row for any of the five decisions. The rows are owed (see `design/PATCH.md`) |

Missing among the decided: quotient and remainder are one operation, and for integers the remainder is never negative. Added. Missing among the open: how a division ends without room for its buffer, and the 8,000,000 digits. Added as OWNER UNDECIDED.

## False

| Place | Words | Why | Instead |
|---|---|---|---|
| E:178 | "K0/H0 are fixture placeholders, not a real descriptor seal" | E3-a fixes both labels, and any other text is a document error. The evaluator refuses K1 with exit 2 | the rule itself, in E4-a |
| E:55 | "Work w depends only on the headers and, in the left-shift certificate, the available W" | With a certificate no w is formed, and W never enters w | "w depends only on the headers" |

| M:67 | "The document's `context` with nine more members" | Eight. A record without `canonical_zero` has 15 members, 8 of them from the document | "eight more" |

## True, but it leads astray

| Place | Words | Trouble | Instead |
|---|---|---|---|
| E:59 | "all except the three Boolean γ terms retain their draft rule" | The division's γ changed too, and no draft is at hand | the pages that the prices come from |
| P:3 | "Everything else on that page and on DIVMOD-ZERO.md stays" | DIVMOD-ZERO finds a zero divisor by its identity. Here the zero mark decides, so 7 divided by 5−5 takes the zero row | "What else doesn't hold stands in E4-h" |
| E:5, E:178 | CHANGES.md, "unbound underlying page wording is explicitly missing", "at 195–297" | A builder has no CHANGES.md. The pages do exist in the repository | a list of seven rows, E4-h |
| E:171 | "Freeze the companion forty documents" | They belong to another delivery | which starts are frozen is written down outside the page |
| P:159 | "The record changes too: `compare` reads the divisor K times in each pass" | The record has one range for it, however often it is read (E:111, E:117) | that sentence, with "A range is still written once" |

## Ten sentences, each noun in turn

| | Sentence | What a noun could mean | Different outcome? | Correction |
|---|---|---|---|---|
| 1 | E:3 "A *schedule* is the list of steps that a price counts" | the steps of a price; or `context.schedule`, which stops a run (E:157) | Yes for a reader of E:127 | "step schedule" and "schedule of a start" |
| 2 | E:3 "A *row* is one priced line of the edition" | the 41 rows; or only those with a price, about 34 | E:11 says 41, so the count fails | "one line of table E3-b or E4-b" |
| 3 | E:3 "An *event* is one reached operation" | the seven; `prim`; also entry, reads, calls, formations | Yes: which lines are written | the list is given |
| 4 | E:80 "at a = 1, S covers both 0 and 1" | values of x; or constructions. S is a set of constructions, and 0 is none | Yes: someone adds 0 to S | "covers the results for x = 0 and for x = 1" |
| 5 | E:97 "`requested` in the event's line then has the number of S" | *then*: on every ending; or only on a refused WorkCheck | Yes: `or` refused for construction must show [w,c] | "On a refused WorkCheck without a certificate …" |
| 6 | E:109 "priced at remaining W = 2" | paid; or a price written | Yes: at W = 2 it is still refused | "its price is written, and it is refused all the same" |
| 7 | M:9 "with the digits s, the lowest digit first" | a text; or a list of numbers | Yes: exit 2 for the list | "a text of w digits", with an example |
| 8 | E:18 "Existing formation names are unchanged" | the rule; or the names in a run. After a division the later names move by two | Yes | "The rule for the old operations stays" |
| 9 | E:127 "without some digits of a range, for example when a difference is 0" | difference of what? And does the record then show less? | Yes, for the record | "It writes the ranges of the table in every case" |
| 10 | M, last section: "get.outside or wrong kind: Stage has route …" | the wrong kind of `get` and `length`; or also of the binary operations, whose Stage has no `route` | Yes | "a wrong kind in get or length" |

Two more were found by a fresh reader of the corrected page, and I ran both:

| Place | Two readings | The evaluator |
|---|---|---|
| E:63 "One child may be written in both places of an operation" | also in `get` and `tuple`; or only in a `prim`, as E3-a says | `["get","a","a"]` is refused: "site d.a has two parents". Now "of a `prim`, and only there" |
| M, table of E, the row of `or`: `bits(left\|right)` | with the backslash of the table; or without | without. Now said below the table |

## The corrected page, read again

A subagent read the corrected page and E3, and nothing else. It found no wrong price, set or standing. It named the two places above, M:67, P:159 and a missing word on the exit of an unfinished run ("not 0", added). All were put right after its reading; the last wording has had no further reader. Its answers by hand (6 ÷ 6, 13 xor 13 refused at C = 2, 1 shifted by 9 with a certificate, the name after a division) agree with my records. A new page also needs its descriptor, which doesn't exist yet.

## Other sentences with a changed wording


- E:61 "No digit is read before the work is held". A paired row has no work hold. Now said for both kinds of row.
- E:77 and E:101 use "hold", "certified" and "refused" rightly. I tested them with starts 04, 07, 08.
- E:139 (names of a division): the instruction to "regenerate predictions" is no rule for a builder. Shortened. The standing OWNER UNDECIDED stays.
- E:157–165 (stops): true. Tried: a visit that never comes, visit 0, a stop before the quote of an event that would be refused, a stop at `hold` of a refused event ([checks/probes.txt](checks/probes.txt)).
- E:151 (screen): true, also for a definition that nobody calls.
- P:205 speaks about deliveries. Replaced by how the page was checked.

NOT RUN: an image or any compiled program (E:127, E:167 for images); G01–G34 of P section 4, which the earlier review ran in part; the members of a pre-entry report under a4-pair.
