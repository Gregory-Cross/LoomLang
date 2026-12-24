# The file alone

Written after reading `checker.py` (799 lines, dbe653fe) and before any report, plan or reader's note beside it.

## What a yes means (INFERENCE, from the file only)

`examine(text, start)` says yes when all of this holds:

1. The text is ASCII, at most 4,000,000 bytes, without line splices or trigraphs, and falls entirely into comments, space and C tokens the file knows.
2. Its tokens are: a few `#define`s from a closed list, `#include "a1.h"`, tables up to `program`, fixed functions, one body for each definition, and four functions of diagnostic names. Nothing is left over.
3. The tables are the source program of the start: each row has its operation, children, literal, callee, binder and choice from the start's program, and the SHA-256 of the source record is the text's subject.
4. Each body is, token by token, the one body which the file itself writes from the rows. So the only freedom of a text is in the numbers and names in its tables, in the frame sizes, in its layout, and in the diagnostic names.
5. Frame lengths, literal roots, first rows and four table capacities equal the file's own calculation.
6. An abstract machine then runs the plan of the bodies on the start: tickets, holders, frames, visits, payments, stops. It ends within 2,000 steps and within its bounds.

The yes comes with bytes: every line of the record (private events, structures, cuts and the public line). It therefore claims: *if this text is compiled with the right runtime by a right C compiler, and run on this admitted start on a machine with enough stack and memory, it prints exactly these bytes.*

A no claims nothing about the program. It may be wrong, out of scope, or too long.

## What it takes for granted

- the start is admitted: the file doesn't judge it;
- `a1.h` and all helpers do what the abstract machine does; the file names no version or hash of them;
- the C compiler, its flags, the linker, the operating system, the output channel;
- 64 frames and the 2^62-1 bounds are the runtime's; stack size is enough;
- a text it says yes to *compiles*. The file doesn't demand that a table stands before its use, and doesn't read diagnostics as C beyond their shape;
- columns it reads but doesn't compare have no effect. From the file alone these are: `binder` of every row but LOCAL; `binding` of every row but LOCAL, LET (only its effect on the run and the frame length); `choice` and `alt` of every row but CASE and ANALYSIS. Whether the runtime reads them must be looked up;
- which `#define`s are present is not compared: any subset passes. Whether that matters must be looked up;
- strings in the diagnostic functions are free behind a fixed beginning, on the ground that a right run never prints them.

## Suspicions to test

- S1. A comment that contains a newline is one space in C, so a directive goes on after it. The file counts lines by newlines in comments too, so `#include "a1.h" /*(newline)*/ tokens` is read as two lines; C drops the tokens.
- S2. The subset of `#define`s.
- S3. Unread columns, above.

## What became of the suspicions (added after looking them up in the runtime)

All three are holes; see [HOLES.md](HOLES.md). S3 was the largest: `alternative` of an analysis is its number of arms, and the runtime uses it to choose the path.
