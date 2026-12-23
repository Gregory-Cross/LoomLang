# Review of 0374, a text that becomes a program
**RETURN**, for the translator as a tool; `notation.patch` repairs the faults below and passed the same checks. The report's own claims, which are bounded to its 51 bound documents and marked PARTIAL, stood wherever I checked them.

Exact faults, smallest examples (SOURCE, run here with `cases.py` and `strict.py`):
1. **There and back fails on valid programs.** `{"entry":"m","definitions":{"m":{"parameters":["x"],"root":"end","sites":{"end":["local","m.x"]}}}}` runs in the evaluator (W 2, C 0). Its text is refused by the translator's own reader (`line 3, column 7, word '='`). The same holds for a site named `rule`, and for any name holding U+2028, U+2029 or U+0085. `inverse` writes the unreadable file and exits 0.
2. **A comment can hide program lines.** Lines are split at U+2028, U+0085, U+000B, U+001C and a lone CR as well, and a comment ends there. A text that looks like a one-read program (W 2, C 0) costs W 32, C 3, because its "comment" holds the real body. Many viewers show no line break at these characters.
3. **`inverse` drops what it doesn't know, without a word.** On 42 whole start documents of the repository (the guard mode of `b4-pair`, for example B15/G01) it drops `conditions` and the guard map of every call. Outside edition 3, but `inverse` gives no refusal. On malformed documents it repairs: a second subpattern, a third part of a literal, an unknown pattern word, `["prim","tuple",[a,b]]`, a case number written as a string, unknown members. The evaluator refuses each original and runs each changed program.

## What one can rely on
| Statement | Evidence |
|---|---|
| For edition 3 programs with ordinary names, program -> text -> program is the identity: every field, every list order, also the written order of definitions and sites | 1,200 drawn documents (983 with rules), none refused, none changed; `OUT-check-author.txt` |
| The evaluator's record is the same | The same 1,200 documents, ordinary and linked-exact: exit, stdout and stderr byte-equal. Outcomes per observer: 945 results, 151 stops, 104 failures |
| Strange names (spaces, brackets, `->`, `-`, digits, `else`, `read`, 300 letters, combining marks, bidi marks, quote, backslash, control bytes): never changed silently | 1,200 + 1,200 drawn: 732 and 809 the same, the others refused. A cause for all refusals is fault 1: the patched copy refuses none |
| The three checker texts | All nine archived starts with the program taken from the `.loom` file: records equal under both observers, W and C as reported; `three_records.py` |
| The archive's 29 texts | Each gives a graph digest listed in `UNIQUE-GRAPHS.json` |
| Every `a3a-pair` and `a3b-pair` program in the repository's JSON files | 278 and 391 distinct programs, all the same in graph-only mode. The strict mode refuses 39 distinct a3b programs and one a3a; the evaluator refuses, or reports before entry, each such start |
| The price table of NOTATION.md | Read line by line against EDITION.md, E3-b: equal. The first example gives W 31, C 2 |

One can't rely on: the text as a stand-in for a *document*; a drawn sample as a proof; `--graph-only` as any check.

## The questions
**Program -> text -> program.** The identity on the program member, with fault 1 as the exception. NOT the identity on the document. The text has no pool, declarations, admissions, grant, selection or schedule, and `inverse` said nothing about it.

**The file made by `translate` is sorted by name.** So definitions and sites come out in another order than written. This changed no record in the drawn documents. After one pass the text is fixed.

**Text -> program -> text.** Not the identity, and it can't be: comments, spacing, tuple labels, `again`, `comparebranch`, short binder names, `const` and `choice` have no place in a program. On 1,000 drawn texts with all these spellings 989 gave exactly the program meant. Eleven were refused loudly, because a short binder name (`read b1`) was ambiguous. In the 989 the second text was a fixed point.

| Case | What happens |
|---|---|
| Nested rules and patterns, nested `case_of`, uncalled definitions, unused pool entries, literals of equal content, order of definitions | Kept exactly |
| Shadowing | A short name with two candidates is refused, never guessed. Good |
| One child at both positions of a primitive | Kept; pays twice |
| A shared or unreachable site elsewhere | Graph-only keeps it; strict refuses it, as the evaluator does |
| Two binders with one written name (`f.r0.b0`) | Strict accepts; the evaluator refuses. Small gap, not repaired |
| Large numbers | Numerals above 4,300 digits are refused by Python's limit. Loud; not repaired |
| 600 lets, one in the other | Strict refuses (recursion depth); the evaluator runs it (W 602). Patched: 5,000 lets pass at about 605 MB, since the scope is copied at each let |
| `007`, a site named `(` or bare `5` | Accepted by the author's reader, against its page; the patch refuses them |
| `read x` with `--graph-only` | Gives the unresolved local `x`, which the evaluator refuses, while strict gives `m.x`. The patch refuses it |
| Double site, two entries, missing `end`, trailing word or comma, empty name, name with a dot | Refused, with line and word |
| Two constants of one value; `choice option 5` | Translated; the evaluator refuses later |

**Does a text hide a cost?** Yes, in four ways.
1. *The value of a literal.* Two documents that differ only in one pool entry (1 or 2^200) have the same inverse text. They cost W 31, C 2 and W 848, C 201. A reader of an inverse text can count events, but not W or C.
2. *Hidden lines* (fault 2).
3. *Names that look alike.* `"é"` in one or in two characters are two names. Two texts that look the same cost W 31 and W 848, by which one the literal names. The patch writes ASCII escapes in inverse texts; a hand-written text can still do it.
4. *One line, two sites.* `comparebranch` pays its comparison and names both sites, so nothing is lost. It costs exactly what the two lines cost (W 32, C 2 both ways). But the count of lines is not the count of sites.

`again` looks like a loop and pays an ordinary call, as the page says. I found no event that the text leaves out.

## Corrections: `notation.patch` (checked with `git apply --check` on the branch)
- Names `end` and `rule` are quoted; names outside printable ASCII are written as escapes.
- Only LF or CRLF ends a line. An invisible character is refused with its place, in comments too.
- `inverse` reads its own text back and refuses to write one that gives another program. This closes fault 3 for good, also for parts added to the language later.
- `inverse` names on stderr the document members that are not in the text.
- No leading zeros; a bare site name must be a word; graph-only wants full binder names; files are UTF-8 on every system; the recursion limit is raised in `main`.
- NOTATION.md says all this.

The patched copy: 4 x 1,200 drawn documents, none refused, none changed, in both modes. On the 2,400 with runs the records are equal under both observers. The nine checker records are unchanged. This patch is my own work, so it needs another reader.

Did my checks see faults? Six planted faults in the translator (dropped else, sorted sites, sorted branches, cut patterns, exchanged operands, shortened binders) were each seen, in 70 to 198 of 200 documents. Exchanged operands changed 102 of 200 programs, and the record in 53. So equal records are weaker evidence than equal programs, and I rely on both.

## Inputs that belong into the tests
A site named `end`; a site named `rule`; a name with U+2028; a comment with U+0085 or U+001C before a program line; `é` in both spellings as two names in one text; the B15 starts with guards; a constructor with two subpatterns; `["prim","tuple",…]`; 600 nested lets; `read x` in graph-only mode; two documents with equal programs and pools 1 and 2^200.

## NOT RUN
The author's check scripts and the forty mistakes; the `run` command (it binds one Linux evaluator by digest, and mine has another digest); imports, beyond reading the code; Windows; more than 5,000 nested lets; programs in files other than `*.json`; the scan of the 51 bound documents (I read the 29 archived texts instead).

## For the language's designers
Take the occurrence as the unit of writing: one line, one name, one place to pay, with the name also being the address in the record. That worked: from the text one can list the paid events, and a stop points at a line. Take also the refusal of ambiguous short names, and the rule that a spelling with two sites must name both. Three things need deciding before a surface syntax is fixed. First, a program is not a start. As W and C depend on the pool's values, a text that is to show costs must carry the pool, or print each literal's value beside its label. Second, the lexical rules belong to the meaning: say which characters end a line, refuse invisible ones, and compare names by code points but print them so that two different names never look the same. Third, make "write, read back, compare" a duty of every printer of programs, so that what a notation can't express is refused and not dropped. What the notation doesn't solve is reading mathematics: one line per read is a good assembly listing and a poor formula. The next layer should be formulas whose expansion into this listing can be shown on demand, with this text as the exact middle form. PROPOSED, all of it.

Lessons: a round trip tested on one's own corpus tests its names, not the notation. Draw the names from the notation's own keywords, separators and line ends.
New ideas: use the read-back refusal in every exporter of the repository; add a listing mode that prints beside each site its value's width and its price from a record, so that texts can be compared by cost.
