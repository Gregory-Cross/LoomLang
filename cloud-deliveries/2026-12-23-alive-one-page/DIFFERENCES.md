# Where the branches differ, and what is right

Short names: **limit** = limit-on-live-memory, **both** = live-memory-both-rules, **review** = review-of-live-memory, **alive** = alive-limit, **deep** = how-deep. A sixth branch that the task doesn't name, live-memory-review-and-merge (**merge**), reviews *both* and joins it with the seven operations; I use it too. SOURCE: their files. Numbers are mine: `tools/differ.py`, `tools/ten.py`. "64 digits" means x = 2^63.

## The table

| Question | Answers | Do they really differ? | Smallest program, numbers |
|---|---|---|---|
| **1. What does an open call count?** | design, limit, both, merge: 1 + the most places on any written path, from its Commit. review: the same, and names a milder rule. alive: 1, and 1 for each thing kept while it waits. deep: frames of the C stack, at most 64 today | **yes** | `main(x) = x`: 3 against 1. With a branch of 20 fields that isn't taken: 23 against 1 |
| **2. When does a name let go?** | design, limit, merge's first form, alive: at the end of its scope. review and both lean to the last place where it can be read. merge leaves it to the owner | **yes** | `let a = x+1 in (a+1)+1`, 64 digits: 193 against 129 |
| 2a. The subject, if the else is taken | limit: no owner named. review, both, alive: gone before the else | a gap, closed since | `case option.0(x) of option.1(p) => p; else ⟨x⟩`: 5 against 3 |
| 2b. Old names at a jump | all: they go. Edition 3's evaluator kept them when limit was written; frozen edition 3 lets them go too | no longer | none |
| **3. What is the peak taken over?** | design: "such an event". limit, both, merge: committed events. alive: events whose check passed | **yes, only at a stop planned at "hold"** | `main(x) = x`, stopped at "hold" of the entry: 0 against 1 |
| **4. What does a planned stop show?** | limit, both: the fragment, if the check was reached. alive: also a member `alive` at every stop | **yes, in the record** | the same start: no member against `alive` 0. After "commit" alive's text allows 0 and 1 |
| 5. Is the limit required? | limit, both, merge, alive: yes, as W and C. dot/0459: may be absent | no, among the five | – |
| **6. What does a refusal's record hold?** | limit, both: a fragment LiveCheck at *every* checked event (values and open calls apart), axis `live`, and the largest amount in the last line. alive: `alive`, `asked`, `limit`, `short` at the stop, and `peak` | **yes, in form** | `x + x`, x = 3, L one less: the same four numbers under other names, but alive shows nothing at the entry and no two parts |
| 7. Which limit is named first? | all: work, construction, this one. A stop planned before the quote wins over all, later ones lose | no | – |
| 8. Equal contents formed twice; values of the start | all: twice; 0 | no | – |

The review says that edition 3 has no sentence on when a let's binder goes. It has one. SOURCE, E3-b, row `let`: "evaluate the body, discharge and forward."

## 1. An open call

**Judgement: alive's rule is the better one, with one correction. It departs from a proposal, not from a decision, so only the owner can confirm it (Q1).**

*Trying to break the design's rule (the written path).*
- **Builds nothing and is charged:** 23 cells for the program above. It reads one name. With 200 fields it is 203. So the word "alive" is false for it.
- **Its one good reason doesn't hold today.** The review keeps it because a compiled frame has a fixed size, so the number could one day bound the stack. SOURCE, measured on Linux (tools/compiled/RESULT.md): `(..(x+1)..)+1` with n sums has the path number 4 for every n, and its compiled frame grows from 256 bytes (n = 1) to 3,808 (n = 75). The frame has a cell for every written site. So the path number bounds no frame, not even up to a factor.
- **Cost to follow:** none, if each site is measured once. A walk along all paths takes 2^n steps where two operands share a site (review, alive).

*Trying to break alive's rule.*
- **Keeps much and isn't charged:** only the running call. A tuple of 200 reads holds 200 places before it is formed, and counts 1. That is bounded by the text of one definition and doesn't grow with the run. A waiting call can hide nothing.
- **Builds nothing and is charged:** recursion and calls in turn. `even`/`odd` with 40 turns: 263. These places are really held under the scope rule. The charge is right, the holding is question 2.
- **Can A grow between two events?** No. A call pays for what it keeps when it begins to wait, and gives it back at the return. The rule that the review calls "site" lets the running call count its path as well. That one must remember a largest sum for each open call.
- **Can an evaluator follow it cheaply?** Yes: count the owners between the arguments and the start of the activation. Each was put there by a paid step or a free step that the text bounds. In the evaluator that is 7 lines.
- **What did break:** PAGE-R1 says that the number "belongs to the written place of the call" and "can be worked out before the run". That is false where one site serves both operands: in `g(x)+g(x)` with one site, the first run of the call keeps x and asks 2. The second also keeps the first result and asks 3. SOURCE, by reading: alive's evaluator counts 3, but its patch keeps the first number it finds for a site, 2. NOT RUN.

On 1,500 drawn programs the path rule never asked less at any check. Its peak is 1.9 times the other in the median and 6 times at most.

**The strongest case for the design's rule:** it can be relaxed later without stopping a program that fits, and the other can't be tightened. But a later change costs a new edition either way, and until then every record would show a number that isn't what its name says. AGENTS.md prefers the exact semantics to freedom for an optimizer.

**Three other answers.** Count blocks only: then recursion that forms nothing is free. Count 1 for each call: then the text chooses how much one cell holds (20 waiting operands, 1 cell). Two limits, one for values and one for calls: exact, but a fourth number to choose. The record shows the two parts instead.

## 2. When a name lets go

**Judgement: scope for this edition. Only the owner can decide it (Q2).** In five lines:
1. The design's proposal says scope, and frozen edition 3 has this release in its row `let` and at a jump.
2. Both builds do so today: a compiled program with a name for a list of 1,600 that is no longer needed takes 789 KB instead of 403 KB (tools/compiled). A limit that didn't count it would say less than what is held.
3. The two rules meet at one principle: count what the reference holds. It decides for scope here and against the written path in 1.
4. Going from scope to last read later stops no program that fits. The way back does.
5. Last read is the better measure of what a program *needs*: `even`/`odd` with 40 turns needs 45 instead of 263. If it is wanted, it should change the releases of the edition and not the count alone.

The trigger to decide again: before release points are written into the compiled runtime for the limit, or when a program on the shelf must be split into helpers only for this.

*An evaluator that can't follow it cheaply:* last read needs a table of the text, with one special case for a shared operand; two authors have written it (*both*, *merge*). A build that wants to free early under scope needs a second count of owners.

## 3. The peak

**Judgement: events whose check passed. No owner needed.** (1) The number is there so that one can run again with it. (2) A run stopped at "hold" has passed a check with A + g; with the smaller number it is refused there. (3) An event refused by L can't count, or the number would exceed L. (4) An event refused by work has no exact size to count. (5) So "passed" is the only reading under which "same L, same run" holds for every end. The review found the false corollary, alive the repair. Run here: 1,616 planned stops, each again with L = its number: all the same.

## 4. A planned stop, and 6. a refusal

**Judgement: the form of limit and both, without `alive`. For the team.** (1) A stranger can work A out at any point from the lines and the document (review: 945 of 945 records). (2) After a Commit, A isn't one number until the operands have gone, and alive's sentence has two readings there. (3) The two parts must be shown apart: 23 cells of which none is a value look like an error otherwise. (4) A refusal by work says nothing of L, since the request of a sum isn't known then. (5) This form is written, run and checked against three other evaluators; the other has never been written.
I rename one member, `rooms` to `calls`, since there are no rooms any more.

## 5. Required?

**Judgement: yes, for the team.** DESIGN 15.13 calls L "a third allowance beside W and C". Edition 3 refuses a start without W or C. A missing limit would make a record that doesn't say under what it was made. Letting it be absent later breaks no start, the way back does. Who wants no limit writes W·(1 + P) + C, with P the most places that a definition can hold: INFERENCE, since each open call has paid 1 of work, and no run reaches that number.

## Only the owner

Q1, Q2, and whether a result is printed as a list (Q3, BOUND.md). The register still says that the question "same edition as the seven?" is open. The task says that the owner has decided: after the seven. SOURCE for that is the task alone; the register needs its row.
