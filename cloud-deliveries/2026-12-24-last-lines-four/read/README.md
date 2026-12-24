# Edition 4, to read before it is frozen

Not frozen and not installed. These are the pages of edition 4 of Loom as they stand after the final series of patches, copied so that anybody can read them. Start with [EDITION.md](EDITION.md).

| File | What | SHA-256 |
|---|---|---|
| [EDITION.md](EDITION.md) | the rules: the page itself | `a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d` |
| [MEMBERS.md](MEMBERS.md) | each member of a record, with its values | `39e18a14361c4aa9096349ac11d457a47d122ad76e9e2dc8590042eba00accc6` |
| [DIVISION-PRICE.md](DIVISION-PRICE.md) | why a long division costs what it costs | `b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46` |
| [WORDS.md](WORDS.md) | words and worked prices | `23a7c28a3b6b97fcb685f1b6625559b1d08e1c0a61df063894ec5f4710e0145a` |
| [descriptor.json](descriptor.json) | prices and operations for programs | `f710a34be9c0699142fc6ef76c5bbe5489d4e0761cda597ba5ef549be6b6fc59` |
| [TESTS-README.md](TESTS-README.md) | the test set and its runner | `437c693274619aff672776e6246a562811f0fdc397902938c5faa4037624244f` |

- **Where a doubt helps most:** a sentence that can be read in two ways, a case that no sentence settles, a price that doesn't come out as the page says. Say which sentence, and the smallest start that shows it.
- **Decided since:** a division doesn't write down `L`. The pages never had it here, so nothing changes in them.
- Links to other folders don't lead anywhere from here: they are right in the place where the pages will stand, `compiler/m2/editions/E4`. Edition 3 lies on main, in `compiler/m2/editions/E3`.

# If you began with commit a6aa3d1e

These sentences are other or new since then. **No price, no answer and no member of a record has changed**: of the records only the page's words about two members are fuller. The rest of the pages is the same, but for digests of files. *New here* means after the state that `edition-four-last` showed.

**EDITION.md**

| Where | Now | New here |
|---|---|---|
| Words, *document error* | "The first gives exit 2 and no line **of a record**." | yes |
| E4-c, "The start *uses* ..." | "or is inside such a value, **at any depth**" | |
| E4-e, "Limits of a build" | "so **exit 2 alone** doesn't show that the document was refused. **Exit 2 is a refusal only if a line on standard error begins with `refused:`, `program:`, `document:` or `reader:`.** A build that refuses a document by a rule of this page writes such a line, and with exit 2 it writes none for any other reason. What stands after the colon is its own. A line begins at the start of the stream or after an LF, and its bytes are compared: with a capital letter, with a blank or a byte order mark before the word, or in UTF-16 it doesn't count." Before: any message about the document would do | yes |
| E4-e, the stop of a program that has no room | "in place of the line of that call, **or of an event that has reached its FullHold**" | |
| the same sentence | "**but with `"unreached"` as `route` also for `add` and `sub`**" | |
| the same place | "A cut line counts here if its bytes are the beginning of such a line **and no longer that of the expected one**." | |
| the same place | "not exactly those of **such a stop** there" | |
| E4-f | "A refusal of the document gives exit 2, nothing on standard output and **a line on standard error that says so in the form of E4-e**." | yes |
| E4-f | "**Any other exit 2 gives none either, whatever words stand on standard error.**" "Nor does any exit other than 0 and 2, also where a refusal is due." In place of "Where one cannot tell a refusal from a lack of storage, count no answer." | yes |
| E4-f, two new sentences | "A judge may claim less than this section, never more: it may name kinds of run that it doesn't judge, or call a match incomplete. The two comparers of compiled programs in this repository do both: a run that ends in a stop, ordered or not, is never agreement for them, and the comparer of long runs is given no document that the page refuses." | yes |

**MEMBERS.md**

| Where | Now |
|---|---|
| `pending_arguments` | "The event itself is never among them, **not even when it is stopped before its quote**." |
| `head_coverage`, new | "A head without patterns, which a definition without parameters has, counts as one that has only variables." |
| `argument_origin` | "the argument is a bare none, **also if the variable stands for a value inside it, at any depth**" |
| `construction_affordable` | "c ≤ C, **tested by itself: it can be `true` when the work fails**" |
| `primitive` | "`add.natural` and `sub.natural` keep their route at a stop at `hold` **that the schedule ordered. At a compiled program's own stop (E4-e) theirs is `"unreached"` too.**" |

**WORDS.md:** "Work depends only on how many binary digits the operands have, **and on whether a divisor or a number shifted left is 0**."

**TESTS-README.md** (all new here but the second half of *incomplete*):
- The set has 843 documents, 457 of them in the small set, 1,002 keys; before 564, 178 and 722.
- "On standard error a line that begins with `refused:` (E4-e). What follows is yours." So also in the paragraph below that table, at *match*, at *incomplete* and under "Without this runner".
- *incomplete* also: "or wrote the whole right record and ended with another exit than 0".
- "The small set shows all 1002 keys. 451 documents would be enough: some of the older ones stay although a newer one shows their keys too." The table of keys has a new row, `M`.
- What the set can't show: "It has each priced row of edition 3 with each ending that the row can have, but few numbers for them." The sentence on programs without storage is gone, since the line `refused:` settles it. Texts that aren't JSON have a test of their own, `compiler/m2/development/a4_texts.py`.

**DIVISION-PRICE.md** and **descriptor.json**: not a byte.
