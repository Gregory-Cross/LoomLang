# Keep a run: the run sheet

*Which program and which input do these lines belong to, and did the run finish?*

The lines of a [record](RECORD.md) don't say. Two starts with different programs can even give the same lines. So a **run record** is a folder with the lines, `record.jsonl`, the start, `start.json`, and the **run sheet**, `run.json`. The sheet has the fingerprint (SHA-256) of the start, record and diagnostics, and of the program file observed before and after the run, and how the run ended. Beside them, `stderr.txt` has what the program said, if anything.

## Make one

When you have built the evaluator as in [Run it](RUN.md):

```sh
python3 docs/start/run_sheet.py run docs/start/first.json ../my-run ../loom-linux/evaluator
```

```text
finished: {"later_readable_state": {}, "public_actions": [], "result": 7}
```

Two more lines give the fingerprints of the `program` and of the `sheet`. Name a folder that isn't there yet, in a place where nobody else writes. The folder above it must be there already. Yours is made after the run. For the record of the observer `linked-exact`, which says more, write that word at the end of the command (not when you check: the sheet knows it). On Windows, write `py -3` for `python3`, and name your `evaluator.exe`.

If you send somebody the folder, send the fingerprint of the sheet by another way. If they check the folder and see the same one, none of its four files was changed since.

## Check one

```sh
python3 docs/start/run_sheet.py check ../my-run
python3 docs/start/run_sheet.py check ../my-run ../loom-linux/evaluator
```

The first only compares what is in the folder. The second also runs the start again, with your own program, compares every output byte, the exit, whether it was stopped and how far the input file position moved, and says whether your program file has the fingerprint named in the sheet. If the second run agrees, the check says `It gives the same bytes.`, also when your program file is another one; then it says `ANOTHER program` too. The line `program` always gives the fingerprint in the sheet, not that of your file. A run that is `unfinished` isn't run again. For a folder from somebody else, use the second command: the first also passes a record that was changed together with its sheet.

Words and exits are the same when you make a sheet and when you check one:

| It says | Exit | Meaning |
|---|---|---|
| `finished` | 0 | The input file position reached the end and the program ended without a complaint. That isn't always a result: the last line has exactly one of `result`, `stop` (an allowance ran out, or the start itself asked for a stop) or `failure` ([no rule fits](ENDINGS.md#no-rule-fits)). Older starts that name a `reading` end in a line `check-reader` instead. |
| `refused` | 2 | The program gave no lines, or only a report, and says why. Usually the start breaks a rule. Read the reason: running out of memory or disk can look like this too. |
| `unfinished` | 3 | It broke off, was stopped by the polling limits (60 seconds or 64,000,000 bytes on either output), or left lines that can't be a whole run of this start. That says nothing about the result. |
| `No:` | 1 | No sheet could be made or found, or something doesn't fit: a folder that is there already, a changed file, or a second run with different bytes or input position. A failed save can leave a partial folder; do not reuse it. |

**What a check without a `No:` means.** The files are the ones the sheet names, and by the sheet the run ended as it says. After `It gives the same bytes.`: your program gives these very lines for this start.

**What `No: the new run differs` means.** Your program didn't do the same with this start; the line names what differs. The record was changed or isn't whole, or one of the two runs met trouble, such as too little memory. If the check also said `ANOTHER program`, the two programs may also simply not be alike.

**What a check without a `No:` doesn't mean.** That the result or any line is right. Without a second run, a line that pays nothing can be missing or stand twice, any number of the last paid steps can be missing, the lines can come from another start with the same names, or the run may never have taken place: anybody can write a sheet. It doesn't cover libraries, or other programs that the program starts. A program can jump to the end of the input file without reading it; this tool cannot tell. A program that lies, or a file exchanged during the run and put back before its end, isn't noticed either: the tool finds mishaps, not deceit.

It works for the start documents of every edition, and for any program that is called like the reference evaluator (`program-stdin`). The evaluator's older test inputs that are called in another way (graphs, admissions, certificates), scripts and compiled Loom programs can't have a sheet yet.
