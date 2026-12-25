# The three new parts: does each theorem say what the report says?

Written 2026-12-25T02:01:28Z. SOURCE, read and run here: `Rules.lean`, `Begins.lean`, `Digest.lean` and what they stand on, line by line, on main e2c7b8b8.

**Yes, all three.** The parts build from nothing on today's main without a warning (109 s, 12.3 GB with four cores). Five places say less, or something else, than a quick reader takes from the report.

## Rules

| Theorem | Says | The report |
|---|---|---|
| `Shape.takes_fit`, `placesOf_fit`, `found_first` | the search over the arrays `tags_` and `heads_` finds the rule that `firstMatch` of the language finds, and binds the same values in the order of the parameters | right |
| `chain_into`, `chain_leave`, `chain_past` | with number m C comes to the block of rule m, and from its end behind the chain | right |
| `Doing.beside` | a definition's lines do what the language does with the call, by one body or by rules; reached by a call, a jump or a hand-over | right |
| `text_right` | `accepts text p = true` gives `Right text p`, words unchanged, `Source` wider | "proved whole": right |

"Fits every call" is `Ruling.free`: **a rule whose head has variables only**, anywhere in the list. Rules that together cover all cases aren't enough.

My list ([01](01-blind.md)): M1 to M3, M7 to M15 hold or are asked of the text. M4: the unpaid tickets of variables aren't in the theorem's view of the memory, which is right, as the text always reads them by `local`. M5, M6: `r_match` doesn't say "right behind the entry or a jump". It is still true: elsewhere the function faults, and a fault counts as a limit.

## The begin of a run

| Theorem | Says | Mind |
|---|---|---|
| `start_right` | exit 0: a report, or the last line closes a run and the record is right | has the premise that the program is admitted and screened, with the start's own values. The report says so |
| `start_runs` | a start without a ground isn't reported | right |
| `begun_admitted` | a run begins only with an input and a plan that the language admits | right |
| `whole_starts`, `Shelf.answers` | the suppositions can hold together, and both answers occur | right |

1. **That the bytes of the last line say `public-projection` is no theorem.** `Kind` is a value with three cases; that it is the member `kind` of the last line stands in a comment. It must be so: nothing here models bytes of output. But "is now in the theorem" means: by supposition.
2. "Line" must mean: up to the byte 0A. A name may hold U+2028 or U+2029, where some programs break lines too.
3. `s_report` doesn't say that the document of a report is in order, though the page's table does. Nobody needs it.

## The digest

| Theorem | Says | Mind |
|---|---|---|
| `belongs_right` | a text that belongs to w closes runs only for starts that **name** w's digest, and the record is that of w's program with the start's own values | see 4 |
| `foreign` | a text with another digest answers a start with this one, if at all with exit 0, by a report | weaker than what happens: exit 2 |
| `Shelf.digest`, `Shelf.belonging` | for one document the kernel computes it | right |

4. **An image never computes a digest and gets no program.** It compares two strings (`strcmp`). The start carries a digest that a Python program (`a1_emit.prepare`) computed from the document. So "runs only starts of this program" is true of starts whose maker computed the digest honestly. The theorem says it so: `s.rest.subject`.
5. That equal digests mean equal records is rightly nowhere supposed. It is false as mathematics, and would prove everything.

`Sha.digest` had one test vector in the file. I compared it with Python's on 145 messages, among them each length from 0 to 134: no difference ([trial/logs/sha.txt](trial/logs/sha.txt)).

## A comment

`Begins.lean` counted "26 properties" of `Assumed` where there were 27.
