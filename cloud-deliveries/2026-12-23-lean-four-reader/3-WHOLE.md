# 3 and 4. The same text, and the theorem on edition 3

## Written out whole (3)

My way: `tools/expand.py` cuts the files at command words in the first column, in Python, without Lean and without `Borrow.lean`. The reviewed text I put together from main at 9703460 and the five patches (extension, 1 to 4).

- **SOURCE: the claim is true.** 35 of the 37 files that both have are equal but for the library's name and empty lines. The other two are `Checks.lean`, whose examples stand in two files now, in another order, none missing or changed; and `Edition3/Text.lean`, a stored copy before and read from E3 now: the same code but for two `@[inherit_doc]` and one linter option.
- The author's `whole` prints the same as `expand.py` for every file but `LoomE4.lean`, on which it stops.
- **Stronger: the same terms.** I built my written-out text without `borrow` and compared both builds in Lean (`tools/terms.lean`, `tools/terms.log`): 5,122 constants, names, kinds, types, values, instances, reducibility and 448 simp marks: **0 differences**. Lean's numbered helpers are opened first; six theorems have another proof of the same sentence. Seen to fail with one changed definition.
- Not compared: comments as Lean keeps them, positions.

## "A program of edition 3 behaves as before" (4)

**Is it about the real text? Yes, for what `Text.lean` reads.** `Real.lean` compares those definitions with the compiled `LoomE3`. This comparison is a program run at build time, not a theorem in Lean; the author says so.

**But not for all words in the sentences.** `same_record`, `same_earlier_record` and `same_names_in_order` say "edition 3" with words of today's text: `newRule`, `oldRule`, `Catalogue.table`, `Catalogue.keys`, `inB`. `Real.lean` never looks at them ([changed.txt](changed.txt), end). They are the same today: I compared all 1,366 definitions of E3 with E4's, one step deep; 67 differ, and these are not among them. But when I changed `oldRule` in E4, every check passed (fault 18). `MEND.patch` lets `Real.lean` look at these five too; then the build stops.

| | In the theorem? |
|---|---|
| end, value, report | yes |
| refusals | yes: rows, axis, work, both bounds, balances before, operands |
| prices of the old operations | yes, in every event and every refusal |
| schedules, the checks before entry, profile without analyses | yes (`same_entry`) |
| names of operands and values, the counter | yes, for every rule for names |
| the reader of documents (`Decode`) | **no**, compared on 132 documents. It did change: `catalogue`, `document`, `Ctx` |
| **the profile's name** | **no.** Programs have none. An old program under `a4-pair` was refused before, and its record now shows digits as ranges |
| the record itself: its lines, digits read, reads at the end, the sample of linked-exact | **no** |
| the theorems of E3 | no: they are proved again for E4, not carried over |

## Which statements changed

Of 860 theorems of E3 with their generated ones, 32 have another statement in E4 (list in [changed.txt](changed.txt)). Those a reader would quote: `quote_range` (says more), `counter_counts`, `kth_forming_event` (a new condition), `made_number_paid`. This agrees with the author's page. The comparison is one step deep, so a sentence with equal words over a changed definition isn't listed.
