# What was found

SOURCE: runs here, unless marked. "Tree" is what [checks/base.py](checks/base.py) builds with `third-reader`.

## A, the cookbook

**Every number is right.** The 20 paired runs, 16 of the table on the last place, 2 programs of its reader and 10 mistakes: 48 of 48 as printed, with the four record sizes ([checks/again.txt](checks/again.txt)). I compared the texts with its JSON files: 38 of 38 give the same document.

**Its form.** It uses the tool of the first written-form, not the mended one of written-form-two. The mended tool takes all 38 texts and gives the same documents, so nothing on the page would change. But neither the form nor the tool is in the repository, and the front page says "Written syntax: None yet". So the page can't go in as it is: its first instruction needs a file that a visitor doesn't have.

**Where one had to guess.** A subagent saw only the page and the tool; I wrote three programs too ([mine/](mine/)).

| Who | Program | First attempt |
|---|---|---|
| subagent | largest of a list | right, but none for the empty list |
| subagent | is a list rising | **refused**: the page never says how to answer yes or no |
| subagent | place of a number | right; it copies the last example |
| I | count what is below 6 | right |
| I | twice the gap of two numbers | right |
| I | last entry, or 0 | **`option.0(⟨⟩)` in place of 8**: the page makes an option but never takes one apart; I guessed `if x = option.0`, and nothing complained |

Also guessed: which number of `grant` is which; what "2/0 → 2/0" says beside "3→3"; what "width", "E3" and "ledgers" are; how to run the file. The worst is the silent none: the page recommends `option.0` for "absent" and says only in passing that a mistake gives the same.

**Chosen by counting: is that what a beginner needs? No** (INFERENCE, with the two trials as evidence). A count of sites finds *words*, not patterns: `read` leads with 5,831, and nobody needs a recipe for it. What the count can't see is what the reader lacked: several inputs, a list walked to its end, taking an answer apart, yes or no.

| A's | Now | Reason |
|---|---|---|
| 1 read, 2 arithmetic | 1 compute | a read alone is no program |
| 3 compare, 4 branch | 2 choose | its reader never used `compare` alone, and couldn't have |
| 6 tuple | 3 several inputs, moved forward | `main` takes one input, so it is needed at once |
| 8 let | 4, unchanged; it also gives back two values | |
| 5 call | 5, with a choice inside | the one case where a beginner *must* write a definition |
| 10 loop | 6, unchanged | |
| 7 length | 7 walk through a list | the length alone is of no use |
| 9 option | 8 first hit, 9 take it apart | made and opened, not only made |
| – | 10 check a claim, yes or no | what Loom is for; and the way out of the silent none |

This is nearly the list that I pushed before reading ([BEFORE.md](BEFORE.md)); 9 was "two things or yes/no" there. A's table on the last place stays out: `LONG-LOOPS.md` has it already, with the same lesson.

**The page now**: `docs/start/PATTERNS.md`, in today's JSON, with ten starts that run. Each start has a twin in the proposed form in [later/](later/), and both give the same answer at the same price, 10 of 10. In edition 4: the same too. **When the written form is in**, the first line of each pattern can become its twin; until then the page says that those lines are no Loom.

**A new reader with that page alone:** three programs with two or more patterns, three right at the first attempt. It read the whole files 07, 08 and 10 before, so this says more about the files than about the text. It was refused when it gave 0 a second name in the pool; the page says that now, and points to the trap from patterns 2 and 3.

## B, the peak

**The numbers are right.** Three ways agree: `alive.py`, `alive.js`, and mine, [checks/reach.py](checks/reach.py), which runs the program itself and at every step searches what can still be reached. Twelve runs of the shelf, up to 5,263 steps, all four numbers at every step, both ways: 12 of 12.

**The patches, line by line.** No fault in 03 (count) or 04 (page). Mended in the new `06`:

| Found | Now |
|---|---|
| A run that ran out has simply a "Peak". With more allowance it may be larger (`waits.json`: 99, then 999) | "Peak up to where the run stopped"; `alive.py` says it too |
| RECORD.md: two programs "need 3 and 99". Both are cut off by their allowance | "reach", with that reason |
| The page's first lines call construction "room for new values", which reads like memory | "what is newly built, added up over the run" (older than B) |
| Nothing on the front page leads to the view | half a sentence there |

**Against my list of what a picture must show:** all eleven, after the mend of 7 (how the run ended). Of a thinned curve the highest step of each column is drawn, so a single spike in 27,000 steps still reaches the top.

**In Chromium**, read back from the page ([checks/page.cjs](checks/page.cjs)): keyboard (arrows, Tab, Space, Enter), 320 pixels, dark and light, no request but its own files. 400,008 steps: counted up to 300,000, then the page says so and calls the peak "so far"; five presses, none over 0.9 s. In light mode three of the four colours have less than 3 to 1 against white (2.1 to 2.5); I left them, since each part's number stands beside it in words.

**Planted faults:** five for B, four for A, all noticed; four runs without a fault pass ([checks/faults.txt](checks/faults.txt)).

## Do 07, 09, 10 and 11 of second-lines fit?

**Yes, the one list has settled it**: `n-7`, `o`, `i-2` and `series/20`. With a yes to a and n the front page says that the page runs editions 3 and 4. But third-reader's REPORT.md wasn't there when I finished. On last-reader's list, which has none of the four, the sentence about edition 3 only stays.

**New: the list doesn't fit main any more.** 9100b7f changed the line "Proofs" of README.md, and the list's first patch for the owner, `a-two-editions`, replaces the old line. [fit/a-two-editions.patch](fit/a-two-editions.patch) has only the removed line changed; everything after it applies. What a puts there says more than the new line of main, so nothing is lost. INFERENCE: `apply.py` will stop there, because it compares README.md with a digest; whoever finishes the list must enter the new ones.

## A fresh visitor from the front page

It found both, wrote a program from the patterns that ran at once, and read the peak rightly: no bytes, no limit, no cost, a draft, and only a lower bound for a stopped run. False things that it met are mended above. Still there, and older than both deliveries:

1. README.md says "Begin with edition 4"; MODEL.md says `a3b-pair` unless a new operation is used, and all files to copy are for edition 3.
2. IDEAS.md and WHERE-TO-PICK-UP.md say flatly that nothing is proved, while PROVED.md shows proofs.
3. IDEAS.md cites a line number of DESIGN.md that has moved.
4. `alive.py --help` names a private-looking source, `dot/0563`.
