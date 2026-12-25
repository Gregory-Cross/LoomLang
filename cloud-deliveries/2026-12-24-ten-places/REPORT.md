# Report: ten places, five differences, nine rules

**Verdicts**

- **No byte of edition 4 has to change.** Of the ten places the page, with the files it cites, decides eight. P1 is one of them, but only by an example in a file that E3-d names. P5 is open, and P3 leaves the choice to whoever makes the image. No verdict depends on either.
- **Nowhere do the page, the evaluator and the Lean text contradict each other.** Lean is silent on most of the ten, since it models no image, judge or message, and no numbers in a report.
- **The five differences between files are real.** All the files are frozen, so the note says which one holds.
- **The nine rules can be broken unseen, as nnevess says.** 13 breaches were planted: the frozen set of edition 4, `contrib/second-set` and `e3_gaps.py` see none. The joined set of 128 starts sees all 13. Three of them went past every set there was, the 120 waiting starts and edition 3's frozen set included.

**Still open**

1. **The owner's yes to the note** `QUESTIONS.md` (patch 04). FREEZE.md asks for it, "also a note", and speaks of a new record of the freeze in a new file. Whether a file beside the frozen ones needs that record too is the owner's to say.
2. **nnevess's yes** to READING.md and `starts` under `contrib/evaluator-rust/e4-reading` (patch 02). ANSWER.md asks; nothing was posted.
3. **On the PC:** everything on Windows, the pinned compilers, `check_pins.py` itself. NOT RUN here.

## The ten places

Disclosure: the contributor's readings A and B stand in the same lines as the questions, and I saw part 6 of the list before my verdicts. They rest on the sources named here, not on that.

| | Page (SOURCE) | Evaluator | Lean text | Verdict | Reading |
|---|---|---|---|---|---|
| P1 | table silent; E3-d refers to `byte-cases.json`, Report21: 1 parameter, 2 patterns, `expected` 1, `observed` 2 | the same; so both frozen sets | the ground, without the numbers | the page decides, by an example | A |
| P2 | E4-g: "writes no line"; E3-a: errors first | has all rows, shows nothing | – | the page decides | B |
| P3 | E3-a: an offer keeps its own framing; E4-a: the starter supplies it | – ; our images read an offer | – | left to the maker | both allowed |
| P4 | E2: nothing after the first LF; E4-a allows white space | – ; our image takes a blank before the LF, no second LF | takes a blank after the document | the page decides, with E2 | neither whole: B for an LF, A for a blank |
| P5 | E3-d speaks beside the grounds | – ; our compiler refuses most errors, the image the rest | – | open for errors; the page decides for grounds | B is what our tools do |
| P6 | E4-e: no such line for another reason | – ; our image writes `m1 child: …` | – | the page decides | A |
| P7 | E4-e: the words are the build's own | names byte 250 and the number 2, but no byte for `[1]` | words without a byte; the number 2 | the page decides | A |
| P8 | contract 102, 114: only at the bound; E4-f: a judge may claim less | – | – | the page decides | B, "incomplete" allowed |
| P9 | E4-f: "may claim less than this section, never more" | – | – | the page decides (INFERENCE: the colon gives examples) | B |
| P10 | "ends in a stop, ordered or not"; both comparers go by `stop` | writes `stop` for a refusal | – | the page decides, with the comparers | B |

**Answered in issue 5?** Only with POINTS.md beside it. The thread itself settles the LF of P4 and the byte for a text that is too long. P3's offer and P6 stand in POINTS.md alone. The number of grounds in P7 and the general rule of P9 stood nowhere in so many words. ANSWER.md now says them.

## The five differences

| | Holds | Wrong or too loose |
|---|---|---|
| INPUT "only" for bytes | E3-a: cited lines count as rules | the table of E4-a, too narrow |
| a `tuple` or `case` stopped before its quote | MEMBERS | contract 92 |
| exit 2 after lines | E4-f | contract 38 |
| the place of an analysis | table E3-d, MEMBERS | contract 38 |
| seven operations under other profiles | `b8-pair` keeps its `divmod`: RUN, 13 by 3 gives ⟨4,1⟩ | the sentence in E4-a, too wide |

None of these files may change: `contract` is in edition 3's frozen descriptor. One correction to the list: the lines of INPUT shift by 3 up to line 84 and by 53 from line 85, not only from 90.

## What is delivered

| File | What |
|---|---|
| `series/01` to `04`, `messages/` | four patches on e4a12b5d with their messages; 02 has nnevess as author |
| [INSTALL.md](INSTALL.md) | for the Windows PC |
| [ANSWER.md](ANSWER.md) | for issue 5, not posted |
| [RESULTS.md](RESULTS.md) | every measurement, and what wasn't run |
| `plant.py`, `hold.py` | the 13 breaches; the joined set beside Lean and compiled programs |

**The joined set** is `e4_gaps.py` with 128 starts: the 120, nnevess's three, five new ones. The reference evaluator and a second one written from the page give the same bytes for both observers. The Lean text gives the same answers in all 256, as far as it speaks. Compiled programs on Linux agree but for two starts, which the set names. `pins_linux.py` finds 0 unknown digests.

A subagent tried to refute the note against the sources. It overturned no answer; two quotations, the line numbers and some wordings were mended after it. The rest was small enough to do in one place.

**What we'd take under `contrib/`:** READING.md and `starts`, unchanged. Not `models/` yet: `two/` rests on files of pull request 4, and nobody here has read the models. None of nnevess's programs was run.

Lessons: plant a rule's breach in more than one form; for rules 4, 5 and 8 one form was already seen by some set and another by none.
New ideas: PROPOSED: run `plant.py` against each new set before its freeze (edition 5), and let `e3_gaps.json` take the three breaches that edition 3's frozen set misses too.
