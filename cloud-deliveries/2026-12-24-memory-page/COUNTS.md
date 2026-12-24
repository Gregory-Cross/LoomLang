# Is this the right thing to count?

**Verdict, INFERENCE: yes for a limit that must be the same for every build, no for anyone who hears "memory".** So the page may keep its count, but it should be called *what is alive*, or *the size of the desk*, never *memory limit*.

## The strongest case against

Who hears "memory limit" expects: my machine won't run out; twice the number, twice the room; a larger input needs a larger limit; the refusal comes before the room is used. None of the four holds.

1. **The input is free.** Handing back 100,000 digits asks for 1 and took 17 MB more than handing back one digit.
2. **One field counts as one digit.** A build needs a word for a field and a 64th of a word for a digit. So the same L can differ 64 times, before any overhead. The first draft measured from 0.2 bytes a cell (digits, Rust) to 6,600 (waiting calls, OCaml) (SOURCE, `results/memory.md` there, not repeated).
3. **The names of the running call are free**, those of a waiting call aren't. 40 names of the input ask for 1. Put the same 40 names before a call that waits and they ask for 40 more.
4. **The room is used before the refusal.** 5,000 digits divided by themselves ask for 6. The division needs about 5,000 digits of room before the check. That is so by E4's design.
5. **The record is far larger than all of it.** 200 waiting calls: 2,151 cells, 13 MB of process, 64 MB of record.
6. **It doesn't compose.** What a call needs depends on what its caller keeps, so no library can print "this function needs 21".

What speaks for it all the same: it is exact, every build gets the same number, a small counter finds it again from the program, and it does catch the programs that hoard, which W and C can't tell from those that throw away.

## Ten programs, four numbers

`tools/three.py`, OCaml 4.14.1 on Linux, one run each. *page* is the largest A+g; *digits* only the digits of formed numbers; *all* also the start's values and the places of the running call; *process* the peak in KiB (4,600 for the smallest run).

| Program | page | digits | all | construction | process | record, bytes |
|---|---:|---:|---:|---:|---:|---:|
| hands back 1 digit | 1 | 0 | 3 | 0 | 4,600 | 4,060 |
| hands back 100,000 digits | 1 | 0 | 100,002 | 0 | 21,668 | 34,162 |
| loop that keeps nothing, 300 turns | 30 | 27 | 46 | 2,792 | 7,732 | 6,823,183 |
| list of 300 numbers, kept | 3,095 | 2,190 | 3,110 | 3,692 | 8,848 | 8,727,144 |
| pair of itself, 14 times | 48 | 8 | 59 | 114 | 7,816 | 420,919 |
| one number of 5,000 digits | 5,001 | 5,000 | 5,018 | 5,000 | 6,672 | 24,068 |
| 40 names for 1,001 digits | 1 | 0 | 1,043 | 0 | 6,612 | 112,482 |
| 200 calls that wait | 2,151 | 1,347 | 2,165 | 3,101 | 13,072 | 63,659,367 |
| 5,000 digits divided by themselves | 6 | 2 | 5,009 | 5 | 6,620 | 10,733 |
| two definitions in turn, 300 turns | 3,095 | 2,190 | 3,109 | 2,792 | 8,568 | 6,137,850 |

| Count | Tells | To state | To check |
|---|---|---|---|
| **page** | what the program itself hoards | the longest: needs open calls, places and their ends | walk of the owners, or two sums |
| **digits only** | how large the numbers are. A list of a million fields, or a million waiting calls, can be 0 | shortest: question 1 falls away, question 2 stays | one sum. But it doesn't stop a hoarder of lists, so it fails its purpose |
| **all** | nearest to what people expect; the input shows | a few lines more than the page. Every read and every name now asks for room, so nearly every event gets a check, and what a caller hands in changes the count | the check at every event; records grow |
| cells and digits as two limits | separates the factor 64 | two members, two refusals, an order between them | twice the page's |

INFERENCE · *all* and *page* differ by the size of the input and by what the text bounds. So whoever wants *all* adds the size of the input to L. **Lean: keep the page's count, change its name, and let the tools print the size of the input beside `largest_alive`.**
