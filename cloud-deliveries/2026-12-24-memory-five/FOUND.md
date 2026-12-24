# 2, 6, 7. What nobody had asked, what a mistake costs, how much work

## 2. DESIGN 15.13 and the three choices, against my page of before

[BEFORE.md](BEFORE.md) was pushed first (507e264). It asked for six properties. The draft gives four: one number per start, a
threshold, a refusal that says nothing about the answer, and (with the start) a way to check. Two were missing:

- **It bounds a machine.** DESIGN says that "a qualified conversion" is needed for a claim about the machine, and stops there. No page said what it is for. This is
  the reason to have a limit and not only a measurement. → E5-g, [THEOREM.md](THEOREM.md), the owner's question 4.
- **Harmless edits stay small.** Measured ([results/ways.txt](results/ways.txt)): naming a chain that is read once and then no more takes 1,656 in place of 879.
  With "drop after the last reading" both take 879. This is the strongest argument against my lean in question 2, and the owner's page says so.

One thing in 15.13 is departed from: it proposes that a frame counts the *most* that any path of the text can hold. The page counts what the caller really keeps.
A choice of `memory-page`, which I keep. DESIGN must change with the edition.

| Question | Asked before? | Answer on the page |
|---|---|---|
| What does a refused run pay? | yes | nothing for the refused event; what went before stays paid |
| Does L belong to the start? | half | yes, beside W and C, and it must be there: a run without it would be an unlimited one that nobody ordered (DESIGN's rule for W and C) |
| What does the record show? | yes, differently | the three parts, g and L at every check. Not where a let ends, so checking needs the start |
| **May a program ask how much is left?** | **no** | no. An answer could then depend on L, and E5-h.1 and 4 would fall |
| **Does it make a yes depend on how a program is written?** | **no** | never the yes; whether there is one, yes, and by a lot: adding 1 to 100 needs 777 on the way back, 39 on the way in. So "refused for room" must never be used as evidence about a statement, and a rewrite that keeps the answer may still change whether one comes |
| Equal parts | yes | one value with two owners counts once; two equal values count twice. A build that stores them once must still count two |
| **Which L if I don't care?** | **no** | C + (P + 1)·W always suffices (E5-h.3). A tool can fill it in |
| **The input is free. So can one cheat?** | **no** | yes: stop halfway, hand the state in as a new input, and it costs nothing. That is honest only if the size of the input is printed beside the number. PROPOSED for the tools |
| **Holes in the store** | **no** | with blocks that can't move, no constant factor exists (THEOREM.md, 7) |
| **Must a build hand over last calls?** | half: `show-alive` says that nothing needs to change in the compiler | the *program* needn't change, the *page* must: E4 says "may", and with "may" the stack isn't bounded by the count |
| **Who notices a build that lets go too late?** | in COST.md of `memory-page` | nobody today. With L it becomes a wrong refusal. First thing to build |
| **Is "one condition changed" true?** | claimed as "20 to 60 lines, not tried" | tried. The one condition alone breaks off on 5 of 30 shelf starts: at a return the evaluator clears as many names as the *first* definition of the open call has, and a last call can change that number. Five more lines |

Set aside: how an answer with repeated parts is written (as in E4), and recording the third lack (it stays unsaid).

## 6. What each choice costs later, if it is wrong

Numbers of a frozen edition never change, so every correction is a new profile. The question is which old limits still work there.
**If a later rule counts less, every run that passed still passes. If it counts more, old starts begin to fail.** So when in doubt, count more.

| Choice (my lean) | If wrong, later | Old limits then | Work then |
|---|---|---|---|
| 1. A last call lets go | the caller counts again | break, badly: 17 → 780 | small. But no reason is in sight: compiled programs already do it |
| 1. the other way | let go later | still work | the test set, the examples and the Lean text twice |
| 2. Unread names count | drop after the last reading | still work | large: a second analysis of the text in evaluator, Lean and compiler |
| 2. the other way | count again | break: 45 → 113 | the analysis was for nothing |
| 3. Names of waiting calls count | free | still work | small |
| 3. the other way | count | break: 39 → 113 | the theorem was false meanwhile: a waiting call with a thousand names would count 1 |
| 4. The promise about the machine | drop it | nothing breaks | what was built for it |
| 4. without it | add it | nothing breaks, *if* the page already demands hand-over (E5-g.2) and counts names (3) | the same work, later |

So 4 can wait without loss, 2 is safe as leaned, 1 and 3 are the ones to get right.

## 7. How much work

What edition 4's seven operations took (SOURCE: the eleven patches, counted here; the days from the names of the branches, 22 to 24 December, about eighty of them speaking of it):

| Part | Edition 4 | Edition 5 (INFERENCE) |
|---|---|---|
| Evaluator, `program.ml` | 571 lines new, 153 gone | **124 new, 39 gone: done as a trial**, [trial/1-room.patch](trial/1-room.patch). Its tables of places are made by a tool |
| Pages | 276 lines, 1,314 of members, 123 on division | a page like PAGE.md, about 15 lines of members, DESIGN 15.13 |
| Compiler and runtime | about 2,040 lines new, last calls included | two counters and a check: 200 to 300. **Reserving the room first, and storage without holes: not estimable before the way out in THEOREM.md, 7 is chosen** |
| Tests of the compiler | 3,250 lines | 400 to 600, first of all one that notices a value let go too late |
| Test set | 895 documents | 100 to 200. The method exists: any start of E4 at its greatest and one below ([trial/trial.py](trial/trial.py)) |
| Lean | 9,390 lines | 600 to 900 for the count and the threshold; the theorem about the machine isn't in that |
| Tools that read records | – | not listed by anybody yet |

Without question 4: about a fifth to a quarter of edition 4. With it, the runtime part decides, and I can't give a number honestly.
