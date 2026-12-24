# What the page promises, written before the tool was opened

Written 2026-12-24T04:22:02Z from the author's RUN-SHEET.md alone (SHA-256 6d937590c437b143de293d9d031294523e0f5abbb66b1c053efaf9d9d6acf864). Not changed since.

All of this is SOURCE for what the page says and INFERENCE for what I take it to mean.

## Promised

P1. `start.json` is the exact start that the program was given.
P2. `record.jsonl` and `stderr.txt` are the exact bytes the program wrote to its two outputs, all of them.
P3. The sheet has SHA-256 and byte count of all three.
P4. The sheet names the build file: the one measured, the same before and after the run; with a script, the script and its interpreter.
P5. The sheet is written last. No valid sheet, no complete capture.
P6. A run that broke off (signal, timeout, start not taken, diagnostic at exit 0, no end line, contradictory end, half a line) is called incomplete, in the sheet and by the check.
P7. The five ends at exit 0, and a refusal with exit 2, words and no lines, are complete.
P8. The deadline holds also for children that keep the pipes open; on Linux the whole group is stopped.
P9. The folder is new; nothing that exists is overwritten.
P10. The check compares the bytes with the sheet, and labels and grants of the lines with the start.
P11. The check with a command runs again, compares lines, diagnostic and exit code, and says if the build is another one.
P12. An incomplete run stays incomplete, also if the second run gives the same bytes.

## Not promised, and said so

N1. That the run took place, or when, or where. A sheet can be made by hand.
N2. That the answer or any line is right.
N3. That the measured file is the one executed; a file changed and put back is not seen.
N4. Libraries, environment, other inputs.
N5. Anything on Windows.

## What a sheet can't promise, whatever the page says

C1. "The program read this start": at most that the bytes were handed over and the pipe was taken. A program may ignore them. The labels and the replay are the only link from lines to start.
C2. "All bytes it wrote": only those that came before the pipe closed. A child that lives on with its own files is not seen.
C3. "Finished" can only mean: the exit code is 0 and the last line is one of the known ends. A program that writes a good end line and dies in its cleanup with exit 0 looks finished.
C4. Whole lines may be missing in the middle. Only a reader of records (sums, line order) or the replay would see it.

## Questions to put to the tool

Q1. Is the start read once, and are those bytes both the ones saved, the ones hashed, and the ones handed over?
Q2. Is the build found by the same rule as the launch finds it (PATH, working folder, links)?
Q3. How does it know an end line in edition 4, whose lines aren't fixed? The page says "edition 3 and 4", the task says 1 to 3.
Q4. Does the check work out complete/incomplete anew from the saved bytes, or believe the sheet?
Q5. What if the tool itself is stopped between two files, or the disk fills at the sheet?
Q6. What is the "observer" and does the check compare it with the lines?
Q7. Is there a bound on how much a program may print?
