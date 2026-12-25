# Questions about edition 4, with answers

This note explains [EDITION.md](EDITION.md) and adds no rule. If the two differ, the page holds. After each answer stands where it comes from. *Open* means that the page doesn't say it. This note doesn't say it either: what it tells of our own programs is no rule.

E2 and E3 are the pages of those editions, E4-a to E4-h sections of edition 4's page. *Contract* with a number is that entry in `contract` of E3's `descriptor.json`. An *image* is a compiled program, and an *offer* is the text that the tools of this repository make from a start document for it. All the questions come from nnevess, who read the page from outside.

## The record

1. **Report `rule-head-arity`: which number is `expected`?** The number of parameters. `observed` is the number of patterns in the head. *Where:* E3-d refers to `byte-cases.json` beside E3's page, and Report21 there has one parameter, two patterns, `"expected":1` and `"observed":2`. So has `report-head-arity` in the frozen set of edition 4. The sentence itself is missing on the page.

## A compiled program and its input

2. **Does an image read the start document?** Open: E4-a calls it "another matter", and E3-a names an offer without asking for one. Our images read an offer. The page doesn't say either how an image learns the observer. What it fixes is the frame of the input (3) and that "whoever starts an image supplies it". *Where:* E3-a, "The image offer keeps its own framing and fields"; E4-a, *White space*.
3. **May line feeds or blanks stand in that input?** One line feed ends it, and nothing may follow. So none may stand earlier: a start document that has some between its tokens can't be handed over as it is. How they are taken out is left to whoever starts the image. Blanks, tabs and CR between tokens or right before the last LF: open, since E4-a allows them in the document and leaves the input of an image aside. Ours take them. *Where:* E3-a, "JSON followed by LF and EOF"; E2, on intake, "any data after the first LF gives exit 2"; E4-a, *White space*.
4. **The input is within the size limit, but has no LF at its end, or something after it. Is that a refusal?** No. The frame is wrong, and that says nothing about the document. The exit is 2, no line begins with `refused:` or one of the three older words, and the run is incomplete. *Where:* E3-a, "Empty, missing LF within bounds or trailing data is invalid (2)"; E4-e, "with exit 2 it writes none for any other reason"; E4-f, "Any other exit 2 gives none either".
5. **Who refuses a document with an error in its program, the compiler or the image?** Open: the sentence "The image handles this before entry, never at compilation" (E3-d) stands beside the grounds, and can be read of errors too. Ours share it: the compiler refuses most errors, the image the rest. Whoever does it, it counts as a refusal only in the form of E4-f. For grounds the page decides: the image handles them, never the compiler. *Where:* E4-f; for grounds E3-d and contract 38.

## Limits of a build

6. **A build lacks a row, and the start wouldn't enter anyway. Does it write the report?** No: no line, and an exit other than 0 and 2. Only an error in the document comes first. Open: how to judge a build that writes the right report all the same. E4-g calls such runs incomplete, but speaks of runs without a line. *Where:* E4-g; E3-a, "entire documents before checking rows".
7. **Does a jump of a definition to itself add one to the depth?** No. "[A] call that isn't in it is an ordinary call and adds one" (E4-a) speaks of calls of another definition, as the list does. *Where:* contract 102; E3-g, "A self tail call never meets the limit".
8. **May an evaluator write a `memory guard` stop of its own?** No, that is a difference. Only a compiled program may tell a limit in its record. A start may order a stop with these words as its cause; that is an ordered stop like any other. *Where:* E4-e, "Two limits of a compiled program" and "The cause alone never identifies a limit of the build".
9. **Where may a `stack guard` stop of the build stand?** Only at a call whose price is covered and held, that has no ordered stop before its Commit, and that would open one more than the build's bound. So it never stands at a jump, at a call that is handed over, or below the bound. There it is a difference. A judge that doesn't count open calls can't see the last of these; it may say that it doesn't judge such runs. *Where:* contract 102 and 114; E4-a, "the depth isn't tested"; E4-e, "The bound on open calls is met only at a call"; E4-f.

## Messages

10. **Which byte does the refusal of a document above 8,000,000 bytes name?** Open. E4-a leaves it to INPUT, whose rule for bytes doesn't mention this limit, and taken by the letter it can give an earlier byte. The message may name none, as the reference does. 8000000 is the first byte too many, counted from zero. *Where:* E4-a, *Text*; E4-e.
11. **Must a message name the byte, or the number of grounds?** No verdict depends on it: E4-f asks for a line in the form of E4-e, and "What stands after the colon is its own". Whether they must stand there all the same is open, since E4-a and E3-d speak of a message that has them. The right ones are fixed there. The reference itself names no byte for a document that is no object. *Where:* E4-a, the last paragraph; E3-d, "exact-count diagnostic"; E4-e; E4-f.

## Judges

12. **May a judge call a difference incomplete?** It may never call one a match. For "incomplete" the page doesn't say it: open. It names two ways to claim less, and this is neither: a judge may name kinds of run that it doesn't judge, or call a match incomplete. For a run that a judge does judge, E4-f says what is a difference. *Where:* E4-f, "A judge may claim less than this section, never more" and what follows it.
13. **"[A] run that ends in a stop, ordered or not, is never agreement for them": also one that is refused for work or construction?** Yes. Both comparers of compiled programs go by the member `stop`, which a refusal has too. By E4-f itself a whole right record that ends in a refusal is a match, with exit 0. *Where:* E4-e, "only the axis for a refusal"; E4-f; `unfinished` in `compiler/m2/a1_compare.py`; `stream_compare.py`, "a stop, a failure or a report is none".
14. **Where two files differ.** The first three are settled by the order in E4-a: the page, then E4's files, then E3's. MEMBERS is a file of E4, and contract is one of E3.
    - A `tuple` or `case` that is stopped before its quote: contract 92 keeps its reads in a pending list. MEMBERS holds: an event is never in its own lists.
    - Exit 2 after some lines: contract 38 "voids the prefix". E4-f holds: what was written must still be the beginning of the record.
    - An analysis in a report: contract 38 says "with definition and site". MEMBERS holds, and it takes the names of table E3-d: `definition` and `occurrence`.
    - INPUT gives "only which byte a refusal of a wrong text names" (E4-a). That is too narrow: the lines that E3 and its contract cite for rules count too (E3-a, "counts as its own"). They are the lines of an older version. For the frozen one, blob `c1f40aeb` in [FREEZE.md](FREEZE.md), add 3 to lines 15 to 84 and 53 from line 85 on; for the page on main today 63 instead of 53.
    - "A program with one of the seven operations under another profile stays a document error" (E4-a). That is too wide: the older `b8-pair` has a `divmod` of its own and keeps it (E4-g).
