# Stranger's reading of E4 before the freeze

Read: E4/EDITION.md (a583288611b8…) whole, TESTS-README, READ-ME, MEMBERS, DIVISION-PRICE, WORDS, both descriptors, E3/EDITION.md. Script: `work/chk.py` beside this file.
No price, member or byte of a record was found wrong. F1 to F8 concern refusals and exits, F9 and F10 are wording. Wordings are PROPOSED.

## Findings, gravest first

### F1. A document that must be refused, and an exit that is neither 0 nor 2 (verdict differs)
E4-f: "Compare one fresh run for each observer: all bytes of the standard output, and the exit." / "A whole right record with an exit other than 0 is incomplete." / "Any other exit 2 gives none either".
The page speaks of exit 0, of exit 2 and of a *whole right record* with another exit. A program that rejects a wrong document deliberately, with `refused: …`, empty output and **exit 1 or 3**, is covered by none. Judge A: the exits 1 and 2 differ, so a difference. Judge B: not 0 and not 2, so incomplete. TESTS leans both ways: *different* is "came to an end of its own and says something else", and *incomplete* doesn't list the case. Neither says match.
PROPOSED, E4-f after "whatever words stand on standard error.": "Nor does an exit other than 0 and 2, whether the document is to be refused or not." TESTS, *incomplete*: "ended with an exit other than 0 and 2, or with exit 2 without the line of a refusal".

### F2. Exit 2, a right line on standard error, and bytes on standard output (verdict differs)
E4-f: "A refusal of the document gives exit 2, nothing on standard output and a line on standard error" / "A refusal where the page allows the document is a difference." / "Any other exit 2 gives none either, whatever words stand on standard error."
Right document, a true beginning of the record or the whole record, `refused: x`, exit 2. By E4-e it passes the one test named there for a refusal, so: difference. By E4-f it lacks "nothing on standard output", so it is "any other exit 2": incomplete. For the whole right record "A whole right record with an exit other than 0 is incomplete" also applies. (If the document is to be refused, both readings give a difference: any byte is no beginning of an empty record.)
PROPOSED, for "Any other exit 2 gives none either": "An exit 2 that lacks one of these, the empty output or the line, gives none either, whatever words stand on standard error."

### F3. "only if" gives a judge half of a rule (verdict can differ for a build that breaks the rule)
E4-e: "Exit 2 is a refusal only if a line on standard error begins with …" and "with exit 2 it writes none for any other reason".
The first sentence is necessary, not sufficient; the second binds the build, not the judge. The case is real: a common way to report a wrong command line is `<program name>: error: …` with exit 2 (Python's argparse does just this, on a line of its own). If the executable is called `reader`, `document` or `program`, that line has the right beginning. On a document that is to be refused, one judge says match; one who sees the reason says no answer.
PROPOSED: "A judge takes exit 2 for a refusal exactly if nothing stands on standard output and a line on standard error begins with …; it doesn't look at the reason." This also settles F2. Keep the duty of the build, and add "not even for a wrong command line".

### F4. "What stands after the colon is its own" against two sentences that fix it (contradiction; no verdict changes)
E4-a: "For a breach of *Text* or *White space* INPUT fixes which byte the message names". E3-d, which E4-d keeps: "Several produce an exact-count diagnostic, exit 2". E4-e: "What stands after the colon is its own." TESTS: "What follows is yours."
An implementer can't tell whether byte place and count are owed. The table in E4-a even lists INPUT for this purpose alone.
PROPOSED, E4-e: "What stands after the colon is its own, but for the byte that E4-a and the count that E3-d ask for. A judge by E4-f looks at neither."

### F5. "no line" now contradicts "a line" (wording; can mislead a first implementer)
Words: "The first gives exit 2 and no line." and "The *screen* of E4-d comes last: exit 2 and no line." E4-a: "A breach is a document error: exit 2, no line." E4-d: "the start gets exit 2 and no line". Against E4-e: "A build that refuses a document by a rule of this page writes such a line". Also E4-g: "It writes no line, its exit is neither 0 nor 2", though E4-e wants the limit told outside the record.
*Line* means a line of the record in five places and is never said to. E4-f settles the meaning for someone who reads that far.
PROPOSED, Words: "*Line* alone means a line of the record, on standard output." Or "no line of a record" in the five places.

### F6. Is an excess of the walk bounds a refusal or a limit? (exit differs, but E3 settles it if one digs)
E3-d keeps the bounds (100,000 visits, 100,000 labels, 100,000 grounds). E3-d counts "walk limits" to the validation of the document, and contract 38 lists "walk excess" among the document errors: so exit 2, and now the line. But contract 36 calls it "a tool error" and "PI transport bounds"; E4-a "What the reader takes" doesn't have it among the breaches; and E4-e says that a limit "takes neither 0 nor 2".
Smallest start: an offered value of 17 tuples, `t0 = ["tuple",[]]`, `t(i+1) = ["tuple",[ti,ti]]` up to t16, which has 131,071 visits.
PROPOSED, end of E4-a: "So is a start that exceeds one of the three walk bounds of E3-d."

### F7. Which refusals are "by a rule of this page"? (narrow; images only)
E4-e: "A build that refuses a document by a rule of this page writes such a line, and with exit 2 it writes none for any other reason." E3-a gives an image exit 2 for empty input, a missing LF or trailing data ("is invalid (2)"), and E4-a calls that framing "another matter". So is the line forbidden there, or owed? Without it, a frame fault reads as incomplete; with it, as a refusal. For several grounds and the screen the page's own E4-d and Words say exit 2, so there the line is owed.
PROPOSED: "… refuses a document by a rule of this page or of E3 that holds here, the framing of an image included, …".

### F8. The form of the line is left to common sense (wording; a careless judge would differ)
"begins with `refused:`" doesn't say that bytes are compared. Literal reading decides each case below, but tools do otherwise: Python's `splitlines` and text mode take CR for a line end, `utf-8-sig` drops a BOM, a shell on Windows can store UTF-16.
PROPOSED, for "A line begins at the start of the stream or after an LF.": "These are bytes: small ASCII letters and the colon, with nothing before them, not even a blank or a byte order mark. A line begins at the start of the stream or after an LF, not after a CR alone, and needs no LF at its end. Other lines and bytes that are no text don't matter."

### F9. A frozen page describes tools that go on changing (wording)
E4-f: "The two comparers of compiled programs in this repository do both: …". They aren't named, and the sentence becomes false when one of them changes.
PROPOSED: "When this page was frozen, the two comparers … did both", with their paths; or move it to TESTS.

### F10. Small
- READ-ME quotes "What follows is yours." with a full stop; TESTS has none there. Nothing else differs.
- E4-f names FREEZE.md "beside this page"; it isn't in the folder. Right if the freeze makes it, so it must be made under that name.
- Words uses γ (in *step schedule*) before E4-b explains it; the bullet does point there. *Occurrence* (E4-a on, "by definition and occurrence") is explained in neither head, only as "local occurrence IDs" in E3-a. PROPOSED, Words: "An *occurrence* is the name of a site within its definition."

## The rule on refusals, case by case

| Case, with exit 2 and empty output unless said | What the page gives | Clear? |
|---|---|---|
| `Refused:`, `REFUSED:` | not the word: no refusal, incomplete | by literal reading (F8) |
| blank or tab before the word | the line begins with the blank: no refusal | by literal reading (F8) |
| `refused :` or `refused` without colon | no refusal | yes |
| `refused:` and nothing after it | refusal: the rest is the build's own | yes |
| CRLF line ends | LF is there, so the next line begins: refusal | yes |
| CR alone before the word | no line begins there: no refusal | yes |
| BOM, then `refused:` on the first line | the stream begins with the BOM: no refusal; on a later line it is one | by literal reading (F8) |
| UTF-16 | a zero byte after or before each letter: no refusal | encoding not named (F8) |
| last line without LF | refusal: only the beginning of a line is defined | yes, by silence on the end |
| line cut off before the colon | no refusal | yes |
| several lines, the word on a later one | "a line": refusal | yes |
| a warning or stack trace besides | refusal, in either order | yes |
| bytes that are no text elsewhere | refusal | silent (F8) |
| two of the four words, twice the same | refusal | yes |
| the line on standard output instead | a difference: no beginning of the record, which is empty for a wrong document | yes |
| wrong command line, no such word | incomplete | yes; TESTS says so |
| wrong command line, `reader: error: …` | the build breaks E4-e; the judge isn't told what to do | **F3** |
| out of storage, after which the line stands there | the same | **F3** |
| exit 3 with such a line, right document, true beginning | incomplete: the ban on the line is for exit 2 only | yes |
| exit 1 or 3 with such a line, document to be refused | – | **silent, F1** |
| exit 0 with such a line, whole right record | match: standard error isn't judged | yes |
| exit 0, nothing written, document to be refused | difference: exit 0 claims an answer | yes |
| exit 2, right line, whole or partial right record | difference or incomplete | **two readings, F2** |
| exit 2, no such line, whole right record | incomplete | yes, two sentences agree |
| exit 2, no such line, wrong bytes | difference | yes |
| right line, but the page allows the document | difference | yes |
| right line, but the page asks for a pre-entry report | difference (the document has a record) | yes; "allows the document" is loose here |
| several grounds, or the screen, without the line | incomplete, never a match | yes |

## Checked and right
- SHA-256 of the six files in READ-ME, of E3/EDITION.md and of both descriptors as cited. NOT CHECKED: INPUT and its Git name, FREEZE.md, MUL and the other pages of `docs/spec/evaluator/`, the test files and the counts 843, 457, 1,002, 451: they aren't in the folder.
- Every sentence quoted in "How E3 is read" stands literally in E3/EDITION.md; the two "in the contract (line 102)" in entry 102 of E3's descriptor. The last row and E3-g are paraphrases without quotation marks.
- READ-ME: all quoted sentences found, but for the full stop in F10.
- Sections E3-a to h, E4-a to i, DIVISION 1 to 3 and all anchors in MEMBERS exist.
- Prices from the table: 13/3 [85,7], 2·2 [56,3], 3·3 [56,4], 12·5 [87,6], 1÷2 [45,5], 13 and 6 [34,3]; in WORDS 6·7 [79,6], 17/5 [95,7], 7/0 [8,3], 2/9 [58,6], 5 shl 3 [39,6], 40 shr 3 [38,3], 0 shl 1000 [25,1], 12 xor 5 [36,4]. The sentence on a product against two passes holds for all widths up to 7.
- 1 shl 9 at W = 3, C = 1 is certified, and its S, D and `minus` agree with the example. 1 shl 4 is certified at W = 1 and not at 2.
- Table S against all operands of widths up to 7 (`shl`: amounts up to 5): equal, but for 7 at a = 3, b = 2, as the page says. R ≥ c always.
- 17 + 25 = 42 rows; nine sized; ten that aren't of a wrong kind. The two record examples are in canonical member order.

## Dropped, because another sentence settles it
- "Exit: 0 for every run that has a projection" against the build's own stops: "whatever its exit" (E4-e) and "except for those two stops" (E4-f).
- "Its exit isn't 0" of an incomplete run: the same two.
- 8,000,000 bytes of a document against the image's limit with LF: "E3-a gives that framing with a limit of its own".
- Unused empty tuple or none in the pool, zero inside a value, handle not offered: "Nothing else counts as a use" and the first row of the names.
- `add`/`sub` route at `hold`: E4-e and `primitive` in MEMBERS agree.
