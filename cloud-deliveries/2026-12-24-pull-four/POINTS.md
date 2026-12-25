# Four places of the page of edition 4 that can be read in two ways

**Verdict.** None of the four has to be mended before the freeze. No reading changes a byte of an expected record, and none turns a match into a failure or a failure into a match. In 1, 2 and 3 the page, taken whole, already decides. In 4 it leaves something open, but nothing that is judged. A note beside the page is enough for all four; its text is at the end.

Read at `e2c7b8b8788e`: E4 is `compiler/m2/editions/E4/EDITION.md`, E3 and E2 the pages of those editions, INPUT is `reference/ocaml/PROGRAM-INPUT.md` with the bytes that E4 names (SHA-256 `628b74ef…`). The four places are those of the request; no other text about them by the contributor was seen. What was run is in `points.py` beside this file (`python3 -B points.py REPO EVALUATOR`), with `reference/ocaml` built on Linux by `linux-quickstart.py`, OCaml 4.14.1. No compiled program was run (they are Windows programs): what they do is read from their source.

| | The right reading | Second reading open to a careful reader? | Expected record | Verdict on a run | Needed |
|---|---|---|---|---|---|
| 1 LF in a document | whoever starts a compiled program brings it into one line | hardly | the same | only if a judge feeds an image wrongly | note |
| 2 `memory guard` of an evaluator | a difference | only in E4-f read alone | the same | `different` or `incomplete`, never a match | note |
| 3 a jump to itself | adds nothing | in one sentence read alone | the same | only for a build that follows the wrong reading: `incomplete` | note |
| 4 the byte of the size limit | not fixed for a judge, and the reference names none | yes | none exists | none | note |

## 1. LF between tokens, and a compiled program

**What the page says.** SOURCE, E4-a, *White space*: LF may stand between tokens. "How an image gets its input is another matter: E3-a gives that framing with a limit of its own, and whoever starts an image supplies it." E3-a: "Use the image child framing from E2, nonempty UTF-8 JSON followed by LF and EOF", and "The image offer keeps its own framing and fields." Only E2 (section on intake, item 1) says in so many words that "any data after the first LF gives exit 2".

INFERENCE: *whoever starts an image supplies it* answers the question. The document may have many lines; the frame has one; the starter makes the one from the other.

**Is the second reading open?** Hardly. E3-a alone, without E2, would let somebody think that JSON with LF inside, then LF, then the end, is a good frame. But it refers to E2 for the framing. And a compiled program never gets the document: it gets an *offer*, made from it without the program (SOURCE, `compiler/m2/machine/a1_emit.py`, `prepare`). RUN: `prepare` takes the document in 1 line and in 63 lines and gives the same subject and the same offer, whose only LF is the last byte.

**Can it change a verdict?** The record: no. RUN: the reference gives the same record for one line, for 63 lines, and for the 63 with each LF made a blank. The verdict: only through a wrong feed. An image that gets two lines ends with exit 2 and `m1 child: expected one nonempty JSON frame…` (SOURCE, `compiler/m2/integration/child.c`, `read_frame` and `finish`). That line doesn't begin with one of the four words, so by E4-e the run is incomplete, no difference. Another compiled program that writes `refused:` there would be called `different`, although its starter made the mistake. The set can't cause this: each of its documents is one line, and its README says so.

**Needed:** a note. It can give the safe way: an LF never stands inside a string (E4-a, *Text*), so each LF, and each CR, may become a blank. The document, its length and the byte that a refusal names stay the same (RUN for one refusal: byte 770 in both forms).

## 2. An evaluator that stops itself with `memory guard`

**What the page says.** SOURCE, E4-e: "The record ends before the limit and says nothing of it, with one exception. Two limits of a compiled program can be told in the record itself". The head of the page: an evaluator *or* an image "is called a *build* here". E4-f: "For the two stops of the build in E4-e compare this way up to but excluding the stop line".

INFERENCE: E4-e is the rule and names compiled programs alone. An evaluator isn't in the exception, so its record has to end before the limit. A line with `memory guard` that it writes isn't the beginning of the expected record: **a difference**. E4-f only points back to E4-e ("in E4-e"), and so does MEMBERS ("one of two limits of the build (E4-e)"). WORDS and the README of the set both say "a compiled program".

**Is the second reading open?** To somebody who reads E4-f alone, yes, because *build* covers both kinds. Not to somebody who follows its reference.

**Can it change a verdict?** The record: no. The verdict: `different` or `incomplete`. Neither is agreement. RUN: the set's runner says `incomplete` for a well-formed `memory guard` stop, with exit 3 and with exit 0. It can't know what kind of program it runs, and E4-f lets a judge claim less than the section. With another cause in the same lines it says `different`, so the test can fail.

**Needed:** a note. If the page is opened for another reason, "the two stops of **a compiled program** in E4-e" in E4-f and the same in line 19 of MEMBERS would settle it.

## 3. Does a jump of a definition to itself add one to the depth?

**What the page says.** SOURCE, E4-a, row E3-c: "This list stands in place of that report: a call that isn't in it is an ordinary call and adds one." The report in question is quoted in the same row: "Report each tail call **between distinct definitions** in a cycle as ordinary with its depth cost." The list has places where "a call of **another** definition" is handed over.

INFERENCE: *a call* in that sentence is a call of another definition. **A jump to itself adds nothing.** Four places say so:

- The row lists the words that it replaces. "A self tail call preserves depth", the sentence of contract 102 before "Every other call adds one.", is not among them, so it stays. *Other* already sets the self call apart.
- E4-a keeps "the paragraph on frames in E3-g", which ends: "A self tail call never meets the limit."
- The row itself measures by it: "where a call of its own definition **would be a jump**", and "releases its binders and parameters **as at a jump**".
- E3-c keeps "replace activation and keep depth", which isn't quoted as replaced either.

**Is the second reading open?** The sentence alone does say it, word for word. The page whole contradicts it. This is the loosest wording of the four.

**Can it change a verdict?** The record: no, "The lines of the record are the same either way". A build that counted its jumps would meet its bound in a long loop and stop with `stack guard`: incomplete, where a right build gives a match. So the wrong reading hurts only its follower. A judge who holds the right reading may call a `stack guard` stop at such a jump a difference, since that limit can't be met there. RUN: the set's runner says `incomplete` for it (`f.j` of `rules-that-call-themselves-in-last-place`), which claims less and is allowed. SOURCE: the compiled programs of this repository do it right; `a1_tail` in `compiler/m2/runtime/a1_runtime.c` has "no depth test".

**Needed:** a note. If the page is opened for another reason, this is the first of the four to mend: "a call **of another definition** that isn't in it is an ordinary call and adds one".

## 4. Which byte does the refusal of a document above 8,000,000 bytes name?

**What the page says.** SOURCE, E4-a: the limit stands under *Text*, and "For a breach of *Text* or *White space* INPUT fixes which byte the message names". INPUT has a general rule: "the first byte after which no suffix could make the document valid, or the end offset if input ended too soon", counted from zero. But it treats this limit apart: the number of bytes is given before the text, is "at most 8,000,000", and "any other number" is a tool error, without a byte.

INFERENCE: three answers can be defended.

- **None.** So does the reference. RUN: 8,000,001 bytes give `program: a start of more than 8000000 bytes`, also if byte 0 is already wrong.
- **8000000**, the first byte too many, if the general rule is applied and the first 8,000,000 bytes are a whole document.
- **An earlier one**, if the general rule is taken literally for a text that isn't closed yet when too little room is left to close it.

**Is the second reading open?** Yes. This is the only one of the four that the page doesn't decide.

**Can it change a verdict?** No. E4-f asks for exit 2, nothing on standard output, and a line in the form of E4-e. E4-e: "What stands after the colon is its own." So no judge may look at the byte. RUN: `compiler/m2/development/a4_texts.py` has texts of 8,000,000 and 8,000,001 bytes and compares only those three things; the reference passes 128 of 128. At exactly 8,000,000 bytes the reference gives the whole record. A compiled program can't get so long a frame with its LF and ends with exit 3, which is incomplete; the page says that this framing has "a limit of its own".

**Needed:** a note.

## The note

PROPOSED, for a new file beside the page, for example `compiler/m2/editions/E4/QUESTIONS.md` as edition 3 has one. It adds no rule, which E4-a wouldn't allow outside its table.

> **Four readings.** This file explains the page and adds no rule.
>
> 1. *A document with line feeds and a compiled program (E4-a).* The frame of a compiled program ends at its first LF (E2). Whoever starts the program brings the document into that form. No string holds an LF, so each LF or CR between tokens can become a blank.
> 2. *The two stops of the build (E4-f, MEMBERS).* They are the two of E4-e, which only a compiled program may write into its record. An evaluator that runs out of storage ends its record before that line. If it writes such a stop, that is a difference; a judge that can't tell the two kinds of program apart may say incomplete.
> 3. *"A call that isn't in it is an ordinary call and adds one" (E4-a, row E3-c).* This speaks of calls of another definition, as the list does. A jump of a definition to itself keeps its depth and never meets the limit (contract 102, E3-g).
> 4. *The byte that the refusal of a document above 8,000,000 bytes names (E4-a).* It isn't judged (E4-e), and the message may name none. If it names one, 8000000 is the first byte too many, counted from zero.

**Against a change of the page now.** A changed page costs a new digest and a new trial, and buys nothing that a judge would see. If the page is opened for a reason of its own, take in the words given under 2 and 3, and for 1 "and whoever starts an image supplies it, **in one line**".

## Not run, not claimed

- NOT RUN: any compiled program, on any of the four.
- The trial of the page and its freeze were not repeated. This is a reading of four places, no review of the whole page.
