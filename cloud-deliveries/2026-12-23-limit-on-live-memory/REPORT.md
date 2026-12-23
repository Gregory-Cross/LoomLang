# A limit on live memory

**Done.** There is a text for a third grant L, a patch for the reference evaluator with the new profile `a4-live`, and a second program written from the text alone. On 5,200 drawn programs (36,856 runs) the two programs agree in everything compared. All 13 suites of `run.py` give their bound digests after the patch, so edition 3's bytes don't change. Four examples have numbers, and there is a page about the runtime.

**One of the three claims is false under my definition.** The *values* alive are never more than C, but values and waiting calls together can be. The smallest case is the program that returns its input: C = 0, amount alive 3. What holds for the sum is C + ρ·W, where ρ is the largest room of a definition (explained below). The other two claims hold: the observer changes nothing, and a run that fits runs the same under a larger limit.

**Still open**
- Everything here is the author's evidence. Text and patch need an independent review.
- Merging with `a4-pair`, the draft of multiplication: both patches change the same function for sums, and both have their own list of rows. The text already says how an event counts that forms several values. The merge itself is NOT RUN.
- No descriptor file for `a4-live` was made, so there is no digest for the binding check.
- NOT RUN: the pinned Windows compiler (the image digests in `run.py` keep their old values, so `run.py build` stops there), the source gate, the written-order scan, `compiler/check_pins.py`, any compiled program, Lean.

## The owner's choices

[text/OWNER-CHOICES.md](text/OWNER-CHOICES.md) has all ten with alternatives and later cost. The first four matter most.

1. **How long does a name hold its value?** I propose: to the end of its scope. The other way is to its last use. That is sharper, but every build would need new points of release. One can go from the first to the second later without breaking a program, and not back.
2. **Do waiting calls count?** I propose yes. Each open call counts one, and one for each reference that its text can need at the same time. I call this its *room*. Without it a deep recursion that forms nothing would show 0.
3. **May "never more than C" fail for the sum?** I propose to accept that. The other way is to let each call pay its room in C, which changes a price.
4. **Is a new value checked while the old operands still count?** I propose yes, since both really exist at that moment.

The smaller ones: W refuses first, then C, then L; a missing L is reported like a missing W or C; values of the document count nothing; equal values formed twice count twice; the last line shows the largest amount alive; a refusal by W or C says nothing about L.

## What is where

| File | What |
|---|---|
| [text/EDITION.md](text/EDITION.md) | the text, with edition 3 in brief so that it stands alone |
| [text/DEFINITIONS.md](text/DEFINITIONS.md) | five definitions of alive, what counts, when it is checked, and the smallest programs that break each |
| [text/PROOFS.md](text/PROOFS.md) | the claims, proved by hand |
| [text/EXAMPLES.md](text/EXAMPLES.md) | loop, recursion, shared tree, search |
| [text/RUNTIME.md](text/RUNTIME.md) | what the compiled runtime would need |
| `patches/1-live-limit.patch` | `program.ml` and a paragraph in `PROGRAM-INPUT.md`, on commit cb15f115 |
| `patches/2-pins.patch` | site tables and pins that follow from it, in `run.py` too; apply it after the first |
| `second/` | the second program, its notes, and the text as it was read |
| `checks/`, `results/` | the checks and what they printed |

## Evidence (INFERENCE)

| Check | Result |
|---|---|
| 13 suites, regular and probe build | records and observation lines equal to the bound digests |
| Before and after the patch, edition 3's two profiles, 2,500 drawn programs | 7,500 runs: exit, record and message equal |
| Evaluator against the second program | 5,200 programs, 1,011,688 events, 0 differences |
| Refusals in these runs | W 7,179 · C 5,511 · L 12,876 · missing grant 405 |
| Refusals by L, by event | entry 4,862 · call 2,790 · tuple 1,640 · add 1,283 · compare 905 · case 652 · sub 515 · length 229 |
| Short in two or three limits at one event | W and L 2,773 · C and L 1,843 · all three 584; the order was W, C, L each time |
| Interruptions | before-quote 32 · hold 17 · commit 39 |
| The claims, on these records | 0 false. The second observer was run for every fifth program |
| A third evaluator, by me, against V at every formation | 2,329 finished runs, 12,238 formations, 0 differences |
| Planted faults | 24 of 24 noticed; without a fault there is silence. In the first round two were missed: L refusing before C, and a missing L taken as no limit. The drawn grants almost never made that difference, so I added such grants and repeated both the faults and the whole comparison |

"Compared" means: events with price, name and the numbers of each LiveCheck, the ending, and the largest amount. The other members of the new record were checked by a script of mine (`form` in `checks/evaluator.py`), not by the second program.

**What the second program's author found.** No number in the text was wrong, but nine places could be read in two ways. I corrected the text after that; [second/NOTES.md](second/NOTES.md) lists them and `second/TEXT-AS-READ.md` is the earlier text. The worst was that an activation counted as open "until it returns", which for a jump is never. The corrected text has had no fresh reader.

## Findings about what exists

- **Edition 3's page and its evaluator differ at a jump.** The page releases the old bindings there; the evaluator keeps them until everything returns. No record of edition 3 shows it. Under a limit a long loop would need memory for every turn. The patch releases them for `a4-live` only.
- **Branch dot/0289.** Its measure also takes holders and frames as roots, but counts the document's values and one for each frame and binding. It found that the peak can lie between two paid events, at the start of a call. With rooms opened at the call's Commit that can't happen, so checks at events are enough. I read its report and model and did not rerun them.
- **`held_cost_paid`** in the Lean branch says what claim 1 says for values. I proved it again by hand and did not build the Lean text.
- PROGRAM-INPUT.md says "An absent member is an absent limit", but the evaluator answers an absent W or C with a report. I followed the evaluator.

## Run again

With OCaml 4.14 and Python 3.11, REPO being a checkout with both patches, from this folder (the comparison was run in four parts, from 0, 1300, 2600 and 3900):

~~~
python3 -B checks/build.py OUT REPO
python3 -B checks/run_suites.py REPO OUT/evaluator regular
python3 -B checks/compare.py OUT/evaluator --programs 1300 --from 0
python3 -B checks/third.py OUT/evaluator 2500
python3 -B checks/faults.py REPO WORK
python3 -B examples/examples.py OUT/evaluator
~~~

`edition3_same.py` also needs an evaluator built before the patch. `move_pins.py` and `run_suites.py` come from the branch bitwise-in-the-evaluator, `build.py` from lean-text-for-the-repository.

Lessons: a rule that no record shows can be missing from the evaluator unnoticed; the release at a jump was, until a limit made it visible.
New ideas: PROPOSED · derive the frame limit of compiled programs (contract 114) from L, since rooms bound the stack; print `largest_alive` in the playground, so that people learn what their program needs; give every new text to a reader who must write a program from it before the review.
