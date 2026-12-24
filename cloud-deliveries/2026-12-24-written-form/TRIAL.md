# Three writers who had never seen Loom

Three fresh subagents wrote the same two programs ([TASK.md](trial/TASK.md)): the greatest common divisor, and a check with several guards on a list. Each had only its pages and a command that ran the program. The card asked for two writers; I added one for the 0622 form.

| | JSON, the pages of today | my page | the 0622 pages |
|---|---:|---:|---:|
| Time by their own clock | 27 s | 14 s | 46 s |
| Program 1, right at which run | 1st | 1st | 5th |
| Program 2, right at which run | 1st | 1st | 1st |
| Lines, both programs | 73 | 31 | 90 |
| Signs, both programs | 4,454 | 664 | 1,715 |
| On 40 inputs of mine, each program | 40 + 40 right | 40 + 40 right | 40 + 40 right |

- **Judged by me**, on inputs that the writers hadn't seen, with a larger grant (`checks/judge.py`). For JSON and my form that is their first version; for the 0622 form the first that ran.
- **Wrong turns.** Only with 0622: four refusals in a row, all about how a tuple is written in `pool`, which its page doesn't say. "invalid pool tuple" didn't help.
- **What they found tedious:** with JSON and with 0622, a site of its own for every read of a variable. The JSON writer invented `a1` to `a4`.
- **What my page lacked:** how to write a tuple as input, what a grant should be, that `let` may stand between guards, that `truth.1` is shown as `truth.1(⟨⟩)`. All four are mended now; the mended page has had no fresh reader.
- **What it shows, and what not.** One writer each, and language models, not people. JSON was right at the first try too, so the text did **not** make programs more correct here. It made them shorter and quicker to write. Whether a person errs less, nobody has tried.
- A surprise: the writer with the short form chose the better algorithm (a fast remainder in place of subtracting again and again). One case proves nothing.
