# 0606's way, read

## What it adds, and what it changes

SOURCE, by reading `runner.py` and `linux-shim/`, and by building all 39 of its starts here.

**Nothing in the runtime or the emitted text is changed.** 0606 logged a SHA-256 for each of the 19 files of each bundle. I made the 39 starts again (byte for byte its PLAN), emitted the C text from my own tree, and compared: 38 of 38 starts that I built are equal in every file (sieve-65536 differs from the others only in its input). [tools/panel.py](tools/panel.py), option `--logs`.

| It adds | What it does | Could it hide a difference? |
|---|---|---|
| `windows.h`, `io.h`, 54 lines | six calls of Windows by those of Linux: a variable of the environment, `WriteFile` as `write`, `CloseHandle` as `close`; `_setmode` does nothing, since Linux has no text mode | no. The record goes through `WriteFile` alone. A write that fails ends the program |
| no live channel: its header hides `LOOM_M2_LIVE` | the count of blocks and owners at the end is never asked | **yes, one kind**: a program that forgets to free gives the right record. The stand-ins in our own tree (`E3/tests/linux`) do have the channel. I asked it in every run here: all counts close |
| `-D_POSIX_C_SOURCE=200809L` | declares `fileno` under `-std=c11` | no |
| `-fstack-usage` | writes a list of the frames beside the object | no: the machine code of all seven units is the same with and without it (compared here) |
| `-O0 -fno-inline -fno-lto -Wall -Wextra -Werror -std=c11` | the flags of the pinned build, in the same words | no |
| two processes, a queue for each, lines compared as they run | the faster side waits for the slower | not the comparison, but the seconds of its pairs say nothing about the compiled side |

Its own header wasn't needed: the tree has one, and with it the records are the same.

## One thing it doesn't say: 64 open calls

It builds with `a1_bundle.bundle`, the first of the two steps of the pinned build ("sizing only"). So the image allows **64 open calls**, whatever the program. The second step (`finish`) measures the frames and gives the image a number of its own.

SOURCE, [tools/deep.py](tools/deep.py), [results/deep.txt](results/deep.txt), with [times.json](../../docs/start/times.json), in which a sum waits in each round:

| Rounds | built as 0606 does | with the frames measured (`-fstack-usage`, then `finish`) |
|---:|---|---|
| 62 | the evaluator's record | – |
| 63 | stops after 698 lines: `"stop":{"cause":"stack guard"}` | – |
| 1,000 | the same stop | the evaluator's record; the image's own number is 2,176 |

Such a stop is a resource stop, which E4-e calls incomplete; it is no wrong answer. None of the eight programs meets it, because their loops end in the call. But a visitor's first recursive program may.

## Would the same text do the same on Windows?

As far as a reader can tell, **yes, but for one number and three things that only a PC can show.** NOT RUN on Windows.

INFERENCE, from reading the runtime for what depends on the system:
- Numbers are `uint32_t`, `uint64_t` and `size_t`; there is no `long`, whose size differs between the two. All shifts are on these.
- The record is written as bytes by `WriteFile`, after `_setmode(…, _O_BINARY)`, which must succeed. So no LF becomes CR LF. Standard error is text, so there it does; `a1_offer.child` already allows for it.
- `%zu` and `%llu` appear in tags of cases and in messages. The old C library of Windows doesn't know `%zu`; mingw-w64 puts its own `printf` in its place under `-std=c11`. The programs of edition 3 use the same lines, and those have run there.
- No clock, no locale, no floating point, no address is printed.
- `a1_transport` counts a write that was accepted in part as a failure. On a blocking pipe neither system does that without cause.

The one number: a final Windows image has `A1_DEPTH` from its measured frames, so its text isn't the text of 0606 in that line. It can only go on where 0606's stops.

What only a PC shows: that the pinned GCC 16.2 takes the text and keeps each frame below 4,000 bytes; the stack of 2 MB (here 8 MB); the launcher, the live channel as a named pipe and the check of the image.
