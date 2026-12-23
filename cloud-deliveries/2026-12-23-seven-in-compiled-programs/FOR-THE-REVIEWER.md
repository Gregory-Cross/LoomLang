# For the reviewer

Three patches for `compiler/m2`, to be applied in order at f2d9b048. All is PROPOSED and the author's evidence only. Line numbers are those after all three. Read the lines below first.

## Where the danger is

| Lines | Why |
|---|---|
| `a4_event.h` 238–274, `reckon` | The order: quote, work, buffer, `stage`. The `free` at 272 must be passed on every way. Which limit is a fault, which one only ends the run |
| `a4_event.h` 203–234, `stage` | The order: width, construction, line of a stop, room, digits. No block may exist before `prepare_stop` |
| `a4_event.h` 183–200, `part_room` | Three private blocks and three names, +1, +2, +3. Each pointer goes into the event before the next request |
| `a1_runtime.c` 1163–1171, `commit` | The box becomes live, then the parts, then the slots get their owners. `formed` must grow by 3, 1 or 0 |
| `a1_runtime.c` 1522–1539, `fields_ready` | It skips the liveness test for a private part. Only a division's own parts may be skipped |
| `a1_runtime.c` 1727–1764 | The two places that discard. Neither may meet a part that the commit has published |
| `a4_event.h` 152–177, `width_left`, `over`, `refuse_work` | A certified stop compares 2^power with what is left of C, of any length, without forming either |
| `a4_nat.c` 218–254 | The repaired shifts: a shift that belongs to another number is refused before a word is touched |
| `a4_nat.c` 290–342, `divide` | The guessed quotient digit and its two corrections |
| `a1_records.c`, all of `#ifdef LOOM_A4` | Outside these the text for the older editions must stay the same, and it does (`checks/older_text.py`) |

## Who owns each buffer

[MEMORY.md](MEMORY.md) has every path. In short: `reckon` owns the division's buffer. The event owns box and parts until the commit. The cell owns the box after it, and the pair owns its parts. The pool owns the standing zero.

## What I ask you to judge

1. [DIVISION.md](DIVISION.md): the end of a division without room for its buffer. Built is way A; the choice is the owner's.
2. A price beyond a machine word ends the run with exit 3, `quote capacity`. It concerns `shl` by an amount of 63 digits or more with at least 2^61 work left.
3. A result of more than 2,000,000 digits ends with exit 3, `record bytes`, before room is taken: a record shows the digits twice and has 4,000,000 bytes. The evaluator's own limit is 8,000,000 digits.
4. The program's own record has the mark P2-3 for this profile. A reader of P2-2 doesn't know the seven words.

## NOT RUN

- The pinned Windows compiler, `check_image.py` and the reader of the assembly, stack frames measured on Windows.
- Any failure of memory: no missing block, buffer or record.
- The gate (`integration/p2_*`) for a4-pair. It refuses the profile; it has not learned it.
- `plan_runs.py` for a4-pair: patch 3 leaves the profile out there, with a note.
- `size_t` of 32 digits. Results of more than some thousand digits in whole programs, but for the limits.
- `a1_rules.py`, `a1_jumps.py`, `a1_checker.py`, `strict_labels.py` and others that need Windows or arguments: they end alike before and after.

## How to run

`checks/README.md` has the commands. The largest check takes about a minute.
