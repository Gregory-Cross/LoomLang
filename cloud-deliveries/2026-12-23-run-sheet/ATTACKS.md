# Attacks

All on Linux, on both tools, by the scripts in [checks](checks). Results: [attacks.txt](results/attacks.txt), [attacks-real.txt](results/attacks-real.txt), [attacks-signals.txt](results/attacks-signals.txt), [hunger.txt](results/hunger.txt). "Short" is the tool of this package, "author's" the one at c7c1cfc9. A subagent that knew only the tool and its page attacked the short one too.

| Tried | Author's | Short |
|---|---|---|
| start changed during the run (the original) | right | right |
| start.json or record.jsonl in the folder changed, replaced or removed during the run | no sheet | the folder is written after the run, so nothing of it can be hit |
| program's file replaced or removed during the run | no sheet | no sheet |
| a link to the program switched during the run | right | no sheet |
| disk really full (100 kB): folder, temporary files, at each of the four files | no sheet | no sheet, or `unfinished` |
| dies by signal, memory fault or exit 3, also after its last line | incomplete | unfinished |
| dies with exit 2 and words, as OCaml does | incomplete | unfinished |
| real evaluator with ever less memory, stack or output: 278 limits | NOT RUN | never better than it deserves |
| nothing, half a line at the end or inside, no last line, no last line feed, CR LF, foreign text, two records | incomplete | unfinished |
| a line with a paid step lost inside | incomplete | unfinished |
| the last paid step lost, with the end still there | NOT RUN | **`finished`**. Only a second run shows it, and the page says so |
| **reads only part of the start** | **`result`** | unfinished |
| **refuses its command line, the start unread** | **`document-refusal`** | unfinished |
| **prints without end** | 1.5 GB in 2 s, allowed 60 | ended at 64 MB, up to 150 MB written |
| hangs, or is paused | incomplete | unfinished |
| ends well and leaves a child | incomplete: a false alarm | `finished`, child ended. A child in a session of its own runs on, but can't change the folder |
| a child writes the last line after the program ended | `result` | unfinished |
| lines of another start, observer or grant | incomplete | unfinished |
| lines of another program with the same labels and grant | **`result`** | **`finished`**. Only a second run shows it, and the page says so |
| **a shell script as the program** | **names the script** | refused. A compiled wrapper isn't noticed |
| **tool ended by Ctrl-C, SIGTERM or closed terminal** | **program runs on** | program ended, no folder. After SIGKILL it runs on |
| files of two folders mixed, sheet cut short, better ending written into the sheet | refused | refused |
| one folder for two runs at once | one wins | one wins |

## What was wrong in my own tool

Each has a test now that I saw fail first, except the first, which the change of design removed.

| Found by | Fault |
|---|---|
| me | a record.jsonl swapped during the run became part of a `finished` record. The output now goes to temporary files first |
| me | a lost paid step wasn't noticed |
| the subagent | if the caller ignores SIGCHLD, Python reads every exit code as 0, so **a killed run was `finished`**. The author's tool starts programs the same way (by reading) |
| the subagent | a letter such as ä in the key, in an old locale, got a valid start refused |
| the subagent | Ctrl-\ left the program running, `nohup` was undone, no standard output gave a traceback, a second run was left out in silence |

## Left as it is

- `refused` is any exit 2 with words after the start was read. A program that says "out of storage" and exits with 2 is `refused` too. The page says: read the reason.
- An evaluator that ignores a write error, and whose disk gets room again, can lose lines. A lost paid step is noticed, a free one isn't.
- A program that opens `/dev/stdin` again instead of reading its standard input is `unfinished`.
- The 60 seconds don't cover Python's own reading. By the subagent's measurement a number of a million digits takes it 3.6 s in Python 3.10 and 3.11.
- After a full disk, a folder without a sheet can remain. The check says `No`.
