# The author's tool against its page

SOURCE: `run_sheet.py` (294 lines) and `RUN-SHEET.md` at c7c1cfc9. What I expected from the page alone is in [PROMISES.md](PROMISES.md), pushed before I opened the tool. Every line below was run on Linux unless it says "by reading".

The three faults of the first tool are gone: the start is read once, the file that is started is the one that is measured, and a run that broke off is not called complete.

## It promises more than it does

| Page | Tool |
|---|---|
| start.json is the "exact start bytes supplied to the program" | It only knows that the bytes fitted into the pipe. A program that reads 100 bytes and prints an old record gets `result`. One that refuses its command line without reading the start gets `document-refusal` |
| "names the measured executable file" | It takes a shell script that calls the evaluator, and names the script (123 bytes) |
| a capture has a deadline | It has no bound on size: 1.5 GB in 2 seconds, so in the 60 seconds it allows, the disk can fill |
| nothing about ending the tool | After Ctrl-C, SIGTERM or a closed terminal the program runs on |

## It promises less than it should

**672 of 2,910 genuine runs are called `incomplete`** ([list](results/author-on-real-runs.txt)):

- 130 plain refusals. The tool knows a refusal by the words `at /`, but the reader of the evaluator says `at byte 522 (/builtin_pool)`. 56 of these are in edition 3's own test set.
- All others are runs of editions 1 and 2 and the older profiles. The tool demands members of `start_context` that only edition 3 has, a located report, and no line after the projection, where edition 1 has its `check-reader`.

About 110 of the 294 lines inspect the shape of every event: phases, terminals, open analyses. The page never says so, and they cause most of these false alarms. An ordinary mishap doesn't produce the contradictions they look for. They are the beginning of a checker of records, which would have to know the edition.

## By reading, for Windows

- The last step is a hard link. FAT and exFAT have none, so there would never be a sheet.
- `mkdir(mode=0o700)` sets a private access list on Windows since Python 3.12.4 (Python's documentation), so a folder meant for sharing opens for its maker only.
- Only the program itself is ended, not its children. They keep the pipes open, and after 61 seconds there is no sheet.

## Its patch

It rewrites `linux-quickstart.py` and puts `PATH-TO-RUN` into a command of RECORD.md. `check_pages.py` types those commands: 86 passed and 0 failed before the patch, 81 and 4 after.
