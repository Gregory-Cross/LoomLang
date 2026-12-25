# 6. With the list on, what is left of the gain?

**From small numbers: nothing. From own text: a factor of 35, with the same list, byte for byte.** That was not asked and is the best find of this study.

SOURCE unless marked. *List* is the record of all steps.

## The usual answer

97 % of a run with its list is the writing (`compiler-hour`). If everything else took no time, 47 s would become 45. So all the gains of [03](03-trial.md) but the one below exist only without the list.

## The list can be written by the compiled text itself

One line of the list has some 2,400 bytes. For a given place in the program nearly all of them are the same each time: names, members, the start. What changes are some dozens of numbers. Today's runtime puts each line together anew, member by member, at each step.

[rec.py](tools/record/rec.py) (228 lines) and [rec.h](tools/record/rec.h) (81) are a second trial: **for each place the fixed pieces stand in the compiled text, and only the gaps are filled.** What waits around a call is kept as text for as long as the call runs. A number is written once and copied where it is wanted again. A subagent wrote it; I ran its comparison and its time again, and planted a fault of my own.

| The graph on 42 points: 2,617,678 lines, 6,288,601,572 bytes | Thrown away, s | To a program that counts, s |
|---|---:|---:|
| today | 33.1 | 92.7 |
| with `short-run`'s patch 2 | 23.4 | 75.2 |
| **own text with fixed pieces** | **0.94** | **5.9** |
| only copying as many bytes | 0.16 | 4.5 |
| today **without** the list | 0.7 | |

- **The same bytes:** beside today's compiled program for the graph on 42 points, and on 53 points beside the one with patch 2 (21 GB); beside the evaluator for all seven small starts that it covers, of programs 15, 17, 19 and 20.
- **Planted:** a wrong place of difference, and a wrong visit: both noticed.
- **So the whole list takes about the time that today's run takes without it.** `-O2` and all patches of the runtime together come to 0.33 of today (`bare-time`), some 11 s.
- **Then something else is the limit:** a fingerprint of the list takes 13 s, packing it 42 s and 570 MB, a disk what it takes.

**What this trial doesn't do:** a run that stops, wrong kinds, rules, division, numbers from 2^63 on, the second observer, planned stops, edition 3. It says so and ends with 8, or isn't made. It never gives storage back. Its text for program 20 is 1.06 MB, compiled in 14 s at `-O1`. A finished form has to do all that, and stops are a third of edition 4's page.

## What is a run without a list still good for?

| For whom | Of use? |
|---|---|
| who tries very many inputs to find a few (graphs, codes) | **yes.** 1 ms in place of 1 s, and no 6 GB each |
| who has one long run whose list no disk holds: 21 GB for 5 ms of computing | **yes**, but see below |
| who wants to show an answer to somebody | no. Make the list |
| who asks whether a change made something slower | yes |

**What may be said after one.** What `short-run` proposes, and no more: "one program claims that this start ends with this answer at this price; nobody has checked it". A tool of ours whose translator isn't proved says less than today's program does, not more: its note must name it as another maker. Exit 5, never 0; no judge of ours takes it.

**Between the two**, PROPOSED: a run that makes the whole list, keeps only its SHA-256 and length, and says both. Whoever makes the list again, with the evaluator or with today's program, sees by one comparison whether every step was the same, not only the end. `short-run` showed that a note can hold while 20 of 102 lists are wrong; such a note would have shown it. Price today: the 13 s of the fingerprint. It still is no record: nobody has seen the steps.
