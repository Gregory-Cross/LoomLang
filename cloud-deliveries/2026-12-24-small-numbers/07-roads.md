# 7. Three roads

PROPOSED. Sizes in lines of the product, without tests (by experience 1 to 2.5 times as many). A *session* is one piece of work of an agent, half an hour to an hour and a half; numbers of sessions are INFERENCE from the trials here (one session for both) and from `compiler-hour`.

**No road rests on proving bounds.** That was the road the task had in mind. It costs 1,000 to 2,000 lines of Lean and some 260 of the compiler, and brings a factor of 1.0 to 1.1 over a test at run time. I leave it out. `bounds.py` may still be useful as a note for authors: "this number has no bound".

| | **0. Nothing before the compiler does all of the language** | **1. A quick helper beside it** | **2. Own text with the whole list** |
|---|---|---|---|
| What | rules that may fit nothing, then what a new edition brings, the proof for rules | a tool that says "this answer, this price" or "I don't know". In the second case, and to settle a claim, today's program runs | the compiler writes own text for each step and the list with it. In the end it takes the place of today's text |
| Size | what `compiler-hour` lists; nothing here | trial 750 lines with `bounds.py`, which it needs only for the kinds; finished 600 to 900 | 1,500 to 3,000, most of it for stops, wrong kinds, both observers and rules |
| Sessions | 0 | 3 to 5 | 10 to 20 |
| Proof | the old one grows by 600 to 800 lines for rules | none, or 3,000 to 5,000 lines ([05](05-reader.md)) | 5,000 to 8,000 lines, or more with the lines of the list |
| Gain with the list | 1; with `short-run`'s patch 2: 1.5 | 1 | **23 to 35** |
| Gain without it | 1; with `bare-time`'s patches: 1.8 to 5.8 | **30 to 770, middle 340** | the same as 1 |
| Helps programs with long numbers | no | only with a good library for them | the same |
| **Closes** | nothing. But whatever is proved now is proved for today's form of text | nothing: it can be thrown away | the old proof no longer covers the normal way. Quick changes of the translator become dear, as each new form of text needs its proof. A memory limit in the language has to be settled **before**, since own text lets go of values at other moments |
| **Keeps open** | everything | roads 0 and 2, and it tries road 2's text at no risk | today's text as a slow second way that is proved: the judge of the new one |
| The danger | the form that is proved today may be replaced later | people use the quick answer and forget the list | two forms of text at once for months |

## The design lines

| Line | 0 | 1 | 2 |
|---|---|---|---|
| **AGENTS.md: SkeinLab first, optimizer second; exactness before speed** | keeps it to the letter | keeps it: exact, and made for searches | keeps it if the language comes first |
| **§20.31 (decided)**: a transformation only with a *checked* claim that its run is one the meaning allows (G4), else the plain way (G5); a saving names workload and baseline (G6) | not touched | **so it can't be part of the compiler.** Only a tool whose word is a note | G4 has to be met: proof or a comparison for each program. Until then it stands beside the plain way |
| **§4.1, §15.9**: a note is no evidence; what a run record is | – | rests on them; needs the yes to notes that `short-run` asks for | the list is there, so nothing changes |
| **§19.9 (decided), slice 3**: a machine word or a long integer; one test for each element, and none where ranges are known | not yet its turn | tries it early | is a part of it. **What was measured here:** "none where ranges are known" brought nothing |
| **§10.1 (decided), §10.9**: every value a box, each test in place | today's form | departs from it | **departs from it**: needs a decision |
| **§10.5, §10.8**: a low-level form of our own, then one fixed printer | not built as such | – | the right place for it: the trial's text has some 25 kinds of lines |
| **§20.35 (proposed)**: attempt, test, fallback | – | is this: beginning again is the fallback | the same for payments at once |
| **§13.2, the trusted base** | the runtime, 3,300 lines, only tried | today's program settles | 15 of 26 suppositions fall away, some 5 are new; and `-O2`, which today isn't believed |

## My lean

**Road 0 now. Road 2 afterwards, as soon as the owner has settled whether the language gets negative numbers and a memory limit. Road 1 only on the day when a search is really too long**, and then as a tool of SkeinLab.

- For 0: own text would be written again with each edition; both open questions change what each step does.
- For 2 before 1: the list is what sets Loom apart, and only road 2 makes *that* quick. After it the case for runs without a list is much smaller.
- **What it means for the proof today:** finish the rules (600 to 800 lines), so that today's form is proved whole and can be the judge. Then don't extend that proof any further.

**The best argument against:** today's text exists, is compared in thousands of runs, and is nearly proved. Road 2 throws the runtime's care about owners and tickets out of the normal way, for speed that nobody has yet asked for with a problem in the hand. If no problem of the next year is too long today, road 0 is enough. **What would settle it: the name of one such problem.**

**A small step that needs none of this**, PROPOSED, NOT RUN: today's runtime could keep the fixed pieces of each place's lines after making them once, without any change of the compiled text or its proof. That may bring a good part of the 35. Its best case can't be better than today's run without a list, 0.7 s, plus the copying.
