# Review of the limit on live memory

**Verdicts**

| Part | Verdict | Why |
|---|---|---|
| Text, `EDITION.md` | **PASS WITH NITS** | Every number in it is determined, and three evaluators written apart from each other agree. One opening touches an amount (the subject when an else is taken). [1-text.patch](patches/1-text.patch) closes it and the smaller ones |
| Proofs, `PROOFS.md` | **RETURN** | The corollary of 3 is false for a run stopped at "hold": `main(x) = x`, stopped there at the entry, shows `largest_alive` 0, and L = 0 refuses it. [3-proofs.patch](patches/3-proofs.patch) |
| Patch, `1-live-limit.patch` | **RETURN** | One fault. The room is computed along every path of the text, so a program of 44 sites that edition 3 answers in 0.01 s keeps the evaluator busy for days (derived; stopped after 30 s). [2-room-once.patch](patches/2-room-once.patch) repairs it in seven lines. I found no other wrong behaviour |
| Definition | sound; **one choice I would change** | How long a name holds its value. See the owner's question 1 |

**Still open**
- The owner's five questions, below.
- After `2-room-once.patch` the pins (sizes, digests, site tables) must be made again. NOT RUN.
- The limit and the multiplication draft can't simply be merged. The join runs and gives wrong amounts without an error (part 7).
- NOT RUN: a compiled Loom program, Lean, the pinned Windows compiler, the source gate, `compiler/check_pins.py`, the repository's suites through `run.py`, a real workload.

Statements are INFERENCE (derived or run here) unless marked. *Room*: what a call reserves, one plus the places its text can need. *N*: the smallest L under which a run finishes.

## For the owner

**1. How long does a name keep its value?** The draft says to the end of its scope. So giving a name to an intermediate result raises the memory a program needs by the size of that result: `let a = x+1 in (a+1)+1` needs 197, the same without the name 132 (64-digit numbers). The other rule lets go after the last place where the name can still be read, and needs 133.
*My lean:* change to the last read, before the compiled runtime's release points are written. *Best argument against:* the draft's rule can be seen by eye, and under the other one a harmless added read can push a program over its limit. *Later:* no program that fits stops fitting, but the runtime's release points and any proved bound on bytes must be done again. The way back breaks programs. If you keep the draft's rule, name that runtime work as the moment to decide again.

**2. What does a waiting call count?** The draft counts all the room its text could ever need, also for branches that don't run. The milder rule counts only what really waits: a recursion of depth 100 with a rare branch then needs 931 and not 5,932. But a compiled frame has a fixed size, so only the draft's rule can one day bound a stack.
*My lean:* keep it, and call it "reserved", not "alive". *Against:* the number can be too large by any factor that the text chooses. *Later:* towards the milder rule no program breaks; back, some do. All written limits and records change.

**3. While a new number is made, does the old one still count?** The draft says yes, since for a moment both exist. The other answer would let a run use up to twice its limit at that moment.
*My lean:* yes. *Against:* where nobody else holds the old number, a machine can write over it and never has both. *Later:* towards "no" programs keep fitting; back, some break.

**4. May two definitions that call each other in last place use more memory with every turn?** In the draft only a call to oneself is free, as DESIGN §10.5 decided for the stack. So even/odd on 100 needs 983, and the same as one definition with a flag needs 26.
*My lean:* keep it for now and say it openly. *Against:* a programmer will call that number wrong, and 573 of it are names that are dead. *Later:* making such calls free breaks no program, but every compiler must then do it.

**5. Does the last line show one number or its parts?** A program that forms nothing can show 22, all of it reserved room. One number hides that; the values and the room apart show it at once.
*My lean:* show both parts beside the sum. *Against:* two more members in every record. *Later:* small, but all expected records change.

## 1 · The definition

[DEFINITION.md](definition/DEFINITION.md) has the smallest programs, the alternatives with their costs, and the counterexample for each way back. My own evaluator gives the same numbers for all 25 programs.

- **Names.** Worse than the author's own example is plain code: in 16 lets in a row N is 1,043 against 147 for the last read, and the values alive reach C, so L says nothing new. The remedy the author names, a helper definition, doesn't reach a parameter: `map(build(20))` needs 380 against 211.
- **A reason that doesn't hold.** DEFINITIONS says that E3 already names these releases. It does for operands, subjects and jumps. I found no sentence for the end of a let whose body simply returns.
- **Operands at the check.** Changing only this rule wouldn't help a loop `s := s+1` (142 stays 142), because the parameter holds the old number. Together with the last read it is 79.
- **Which can change later?** All three choices are at the strict end. Relaxing any of them never stops a program that fits. Every way back does. Counting values of the document, or letting a call pay its room in C, could not be added later without breaking programs.

## 2 · Stranger and counter

[COUNTER.md](counter/COUNTER.md)
- **A stranger can.** A program that only reads the document and the record found V, R, growth and `largest_alive` in 945 of 945 records. From the document it needs scopes, rooms and jumps; no line marks a jump or the end of a scope.
- **A counter is enough.** Add at a formation and a call; subtract at a death and a return. Each formed value needs a count of its owners. Values have no cycles, so "no owner" is the same as "not alive".
- **Shared parts are easy**: `(t, t)` is two owners of t. Two other things are hard. A build that shares *equal* contents must remember in each reference which formation it means. And a build that lets go early must keep, to the end of the scope, the cost of what died and an owner of what lived on. RUNTIME.md says too little about both.

## 3 · The 18 places

[PLACES.md](places/PLACES.md) goes through each with a document that was run. 14 are settled by the text alone and 4 (1, 10, 11, 17) with edition 3's page. The evaluator took the text's reading in all. None of the ten proposed sentences should be taken over; 3, 7 and 10 would make the text wrong. Five places that 0344 missed are open:

1. The subject of an analysis when the **else** is taken: no holder is named. The two readings give 8 and 10 for one program.
2. An analysis is counted when it starts, not when its children have returned.
3. An analysis as an operand of a primitive is refused before entry.
4. One site that two places name is refused, except in add, sub and compare. A call without arguments is refused too.
5. A wrong count of a case is refused only where the program reaches it.

`1-text.patch` closes these, adds the sentences for events with several values (part 7), and says that a run stopped at "hold" can need more than `largest_alive`.

## 4 · Runs

`checks/mine.py` is my evaluator from the text. It walks from all holders at each check and keeps no running sum.

| Compared | Programs | Runs | Events | Differences |
|---|---:|---:|---:|---:|
| patched evaluator and mine | 3,050 | 35,336 | 1,183,739 | **0** |
| repaired evaluator and mine, 743 of them loops that carry values | 1,163 | 14,815 | 505,888 | **0** |
| 0344's program and mine | 5,200 | 60,556 | 2,167,134 | **0** |
| 0344's 30 starts, all three | 30 | 30 | | **0** |

The first and third row use the same drawn documents. 0344's program has no pre-entry check, so it also ran those that edition 3 refuses, and it has no answer for a missing grant.

Outcomes in the first row: returned 5,541 · no rule 146 · refused by W 8,275, by C 1,783, by L 9,752 · stopped before the quote 3,887, at hold 2,512, at commit 2,539 · missing grant 901. L refused at: entry 4,812, tuple 1,741, call 1,458, case 1,105, compare 173, length 165, add 152, sub 146. 1,350 more drawn programs were refused before entry; edition 3 refuses each with the same words.

**Who is right?** There was no difference in an amount, a price or an outcome to decide. 0344 has two slips of hand in its expected W (starts 19 and 22), which it reports itself; its program is right. Five of its eleven extra starts are refused by the evaluator, because one site has two parents or none.

## 5 · The proofs

[PROOFS-REVIEW.md](proofs/PROOFS-REVIEW.md)

| Statement | Verdict |
|---|---|
| Values alive at most C | holds, and is reached |
| The observer has no influence | holds for two runs that both enter, as the text says |
| A larger limit never changes a run that fits | holds |
| Corollary: under L ≥ `largest_alive` the run is the same | **false** after a stop at "hold". True for every other ending |
| A ≤ C + ρ·W | holds, but is nearly twice too large. PROPOSED: ρ(W+1)/2 + min(C, (W−1)/2) for W ≥ 1, proved by hand and reached exactly in 128 runs |
| Every reference has a place | holds only while the entry's activation is open: afterwards the answer is held and the rooms are 0 |
| 0, 5, 6 | hold; wording corrected |

## 6 · The patch

[PATCH.md](patch/PATCH.md) goes change by change.
- **The fault.** An operation may name one child twice, and `room` walks both. Each level doubles the time: 0.4 s at 20 levels, 6 s at 24, no end at 40, also with W = 0. Two readers found it apart from each other. With the repair 1,000 levels take 0.05 s.
- **Older editions keep their bytes.** Committed starts under both observers and 6,000 drawn runs: exit code, records and messages are equal before and after the patch. Programs for a1, a2 and b11 are thinly covered or only read; see PATCH.md.
- **24 planted faults, all noticed.** The first round missed three: L = 0 taken as missing, a self-call in an else, and a jump that keeps old parameters when lets are open. My draw lacked such programs. I added them, and then all three were noticed.
- **Nits.** The comparison with L has no `guard` mark, so the project's own fault runs can't reach it. PROGRAM-INPUT.md says that an event that opens an activation has a LiveCheck; a jump has none.
- `2-pins.patch` holds only positions, sizes and digests. Both patches apply to commit 3240bc18.

## 7 · Edition 3's names, and multiplication

[FIT.md](counter/FIT.md)
- **The card's premise needs a correction.** "The k-th formed value is value k" isn't edition 3's rule. SOURCE, E3-c: "A hit keeps the name and records interned true", so there equal contents share a name. The new rule belongs to the multiplication draft and to this text, and the limit needs it. Records therefore differ from edition 3 at the first repeated content.
- **Several values in one event.** 7 divided by 2 forms 3, 1 and ⟨3,1⟩. The text counted them rightly in one sentence and contradicted that in others. `1-text.patch` repairs this; `3-proofs.patch` does the same for proofs 0 and 1(b).
- **A plain merge is silently wrong.** In a trial join a long division has no LiveCheck. A quotient taken out of its tuple counts 0, since the evaluator files one owner's entry for each event. `let q = get(divmod(7,2),0) in add(7,7)` shows 9 where 11 is right, and passes at L = 10. FIT.md has three starts that catch this.

## Files

`patches/` 1 text, 2 evaluator (on top of the author's first patch), 3 proofs · `checks/` my evaluator, the draw, the comparisons, the fault runner · `results/` what they printed · one folder for each reader. [EXPECTED.md](EXPECTED.md) was written before I opened the author's checks; I ran none of them except `build.py`, to build. Some readers' scripts expect the built images in folders `build-base` and `build-new` two levels above their own.

Lessons: a planted fault that isn't noticed says more about the draw than about the program; count which kinds of programs never occur before trusting "0 differences".
New ideas: PROPOSED · the evaluator could check itself that every event with construction had its LiveCheck, which would have caught the faulty merge at once; a small tool that prints N for a program, so that nobody has to guess L; give a rule that is computed over the text a start where one site has very many paths.
