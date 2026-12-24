# Keep a run: the run sheet

*Which program and which input do these lines belong to, and did the run finish?*

The lines of a [record](RECORD.md) don't say. Two starts with different programs can even give the same lines. So a **run record** is a folder with the lines, `record.jsonl`, the start, `start.json`, and the **run sheet**, `run.json`. The sheet has the fingerprint (SHA-256) of each file and of the program that ran, and how the run ended. Beside them, `stderr.txt` has what the program said, if anything.

## Make one

When you have built the evaluator as in [Run it](RUN.md):

```sh
python3 docs/start/run_sheet.py run docs/start/first.json ../my-run ../loom-linux/evaluator
```

```text
finished: {"later_readable_state": {}, "public_actions": [], "result": 7}
```

Two more lines give the fingerprints of the `program` and of the `sheet`. Each run needs a new folder. For the longer lines of the observer `linked-exact`, write that word at the end of the command. On Windows, write `py -3` for `python3`, and name your `evaluator.exe`.

If you send somebody the folder, send the fingerprint of the sheet by another way. If they check the folder and see the same one, nothing was changed since.

## Check one

```sh
python3 docs/start/run_sheet.py check ../my-run
python3 docs/start/run_sheet.py check ../my-run ../loom-linux/evaluator
```

The first only compares what is in the folder. The second also runs the start again, with your own program, compares every byte, and says whether yours is the program that the sheet names. A run that didn't finish isn't run again.

| It says | Exit | Meaning |
|---|---|---|
| `finished` | 0 | The program read the whole start and ended without a complaint. Its last line is an end: a `result`, a `stop`, or a `failure`: no rule fits. |
| `refused` | 2 | The program gave no lines, or only a report, and says why. Usually the start breaks a rule. Read the reason: running out of memory or disk can look like this too. |
| `unfinished` | 3 | It broke off, took more than 60 seconds, wrote more than 64 MB, or left lines that can't be a whole run of this start. That says nothing about the result. |
| `No:` | 1 | No sheet could be made or found, or something doesn't fit: a changed file, or a second run with other bytes. |

**What a yes means.** The files are the ones the sheet names, and by the sheet the run ended as it says. After a second run: your program gives these very lines for this start.

**What it doesn't mean.** That the result or any line is right. Without a second run, a line can also be missing just before the end, the lines can come from another start, or the run may never have taken place: anybody can write a sheet. It doesn't cover libraries, or other programs that the program starts.

It works for the starts of every edition, and for any program that is called like the reference evaluator. Scripts and compiled Loom programs can't have a sheet yet.
