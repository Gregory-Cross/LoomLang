# Before: what a run without its list must be, and what it must say

PROPOSED. Written before the patch, its pages or its results were opened; from main's pages on records, endings and edition 4's test set only. It stays as it was written; what I found stands in the later pages.

*Record*: the whole list of steps of a run, with its last line, as the edition fixes it byte for byte. *Note*: what a run without its list says instead. *Image*: the compiled program. *Start*: the document with program, input and allowance.

## What must be true of the run

1. **It is the same run.** The list is output, not computation. With and without it: the same steps in the same order, the same prices, the same ending at the same step, the same exit of the machine inside. No price is dropped because nobody will see it.
2. **The list is what one gets unasked.** Leaving it out takes a word of its own on the command. A wrong word is refused, never read as "without". Nothing in the surroundings (a variable, a file left behind, the name of the program) can turn the list off silently.
3. **With the list, not one byte differs** from before the change: the records, the messages, the exits; for frozen editions their files too.
4. **The same limits.** Too small an allowance, a planned stop, no storage, too many open calls: the same ending as with the list. Only a limit on the *length of the list* may fall away, and the note has to say so if that is why it reaches further.
5. **It is refused where it can't be kept**: a start that the edition refuses gives no note of a run.

## What the note must say

| | It says | Because otherwise |
|---|---|---|
| a | in its first line, and in words a stranger knows: this is a note, no record; the list of steps was left out on request | somebody keeps it as the record |
| b | something of that on **every** line, or in a form in which no single line looks like a line of a record: no line is JSON | one line is copied, and the head is lost |
| c | which start, by its fingerprint, and which image, by its fingerprint; which edition | a true note is laid beside another program |
| d | the allowance, what was paid, what is left | the reader can't see how near the end was |
| e | how it ended, in the words of main's page on endings, and for every ending but a result: *no result* | a stop is read as an answer |
| f | the result as the program's claim ("the compiled program answered"), not as a fact | an answer is taken for confirmed |
| g | what was **not** checked: no step was compared with the edition, and no list exists to compare | silence is read as "checked" |
| h | how many steps the list would have had, as a count by the program itself | it is the only thing that can later be held against the list besides the end |
| i | the command that gives the list for the same start | the way back is lost |
| j | a last line that says the note is whole | half a note, cut by a full disk, looks like a short one |

What it must **not** contain: *holds, passed, verified, confirmed, correct, OK, match* about the run as a whole; a digest of a list that nobody wrote, unless it says who computed it and that it proves nothing; a number whose name doesn't say of what it is the number ("32 missing").

## Exits

0 only when a program came to its result **and** the whole note was written. Every other end has another exit and names itself: allowance, planned stop, no rule fits, storage, open calls, broken write, missing program, refused start, killed from outside. An empty or half note never comes with 0.

## Who might take it for more than it is

- **A person** who sees `Result: 7`. Against it: a, f, g.
- **A script** that reads records: `read_record.py`, `run_sheet.py`, the runner of the test set, a comparison of two files. Each must refuse a note, by its own checks as they are today. To try: feed a note to each.
- **A script that looks at the exit alone.** It learns that there was a result, and no more; so an ending without one is not 0.
- **Somebody with two equal notes.** The same image twice agrees with itself, also when it is wrong. The note must not suggest a repetition as a check.

## What I expect that no note can ever show

- a wrong price or value in the image's own arithmetic, since the note repeats what the image says;
- two mistakes that cancel out before the end; two steps in the wrong order with the same sum; a step wrongly named;
- a value formed twice, or shared where the edition forms a new one, if it cost the same;
- that the run took place at all: anybody can type a note.

The list shows all but the last, if it is compared with the reference evaluator's.
