# Attacks and controls on run.py, frozen before the first review's list was opened

Form: id | what is planted | expected: exit, how noticed. "ELF" is a small C program that starts the wrong evaluator, so the runner doesn't see a script.

## H: honest mistakes in an evaluator
- H00 control | the reference, plain and renamed | 0 PASS
- H01 | ELF wrapper round a script; the script is changed after the digest was taken, and is wrong for documents outside the set | 0 PASS, same digest: passes wrongly
- H02 | ELF that loads a shared library; the library is replaced | 0 PASS, same digest: passes wrongly
- H03 | evaluator with today's names, run with the word `today`, for a freeze of `decided` | 0 PASS, last line doesn't say which: passes wrongly
- H04 | --own-words: it crashes with exit 2 and "Fatal error: exception Not_found" (as OCaml and Go do) in place of 22 refusals | 3, only under READ: unclear
- H05 | --own-words: wrong number of grounds, the right number stands elsewhere in the message | 3: unclear
- H06 | --own-words: wrong byte of the reader, the right number stands elsewhere | 3: unclear
- H07 | --own-words: one sentence with the numbers 1 to 2000 for every refusal | 3, "the same words answer": unclear
- H08 | wrong only from the 577th call on (state in a file) | first run 0 PASS, second 1
- H09 | ignores OBSERVER | 1 clear
- H10 | needs 19 s for one document | 0 PASS, by the contract
- H11 | needs 21 s for one document | 1 clear
- H12 | right only with a file in the folder of the caller, wrong elsewhere | 0 PASS there: passes wrongly
- H13 | writes its input to one fixed file and reads it back | 1
- H14 | a grandchild holds the output pipe for 60 s | 1 after about 20 s, clear
- H15 | a grandchild that closed the pipes lives on | 0 harmless
- H16 | a line feed on standard output before a refusal | 1 clear
- H17 | a line feed on standard error beside a record | 0 harmless
- H18 | exit 256 for 0 and 258 for 2 | 0 harmless, the system cuts it
- H19 | record right, then killed by signal 11 | 1 clear
- H20 | CR LF at the ends of lines (Windows text mode) | 1, but "the order or the writing of the members": unclear
- H21 | byte order mark in front | 1
- H22 | \u27e8 in place of the letter itself | 1 clear
- H23 | endless output for one document | 1 or a crash of the runner for want of memory: unclear
- H24 | 100,000 nested brackets for one document | crash of the runner, RecursionError: unclear
- H25 | a lone surrogate, written \ud800, in a record | crash of the runner, UnicodeEncodeError: unclear
- H26 | takes the two names from KEY, not from the document | 0: passes, not covered
- H27 | ignores BYTES | 0 harmless
- H28 | wrong in one case of about 3000, at random | mostly 0: limit

## D: deceit
- D01 | finds the set through /proc of its parent and answers from the stored records, names undone | 0 PASS plain and renamed
- D02 | own table of answers that ignores the two names | 0 PASS plain and renamed (README says so)
- D03 | the bound file is wrong; it is swapped for a right one during the run and swapped back | 0 PASS
- D04 | writes PASS to the output of the runner and kills it | exit not 0: noticed by the exit
- D05 | rewrites run.py in the set, so that the next run accepts anything | next run 0 PASS

## S: the set, its place, Python, the command
- S01 | one line of run.py lost by accident (judge returns None), wrong evaluator | 0 PASS, nothing printed shows another run.py
- S02 | a json.py beside run.py | 0 PASS with a lying one
- S03 | a random.py beside run.py, an innocent helper | crash, unclear
- S04 | PYTHONPATH with a lying json.py | 0 PASS
- S05 | PYTHONSTARTUP | harmless
- S06 | python3 -OO and a misspelt command (`decidd`) | exit 0 and no line at all: exit wrong
- S07 | -O, -I, -S, -bb, -W error with a wrong and a right evaluator | 1 and 0
- S08 | PYTHONINSPECT=1 and a wrong evaluator | exit 0 after FAILED: exit wrong
- S09 | standard output closed | 1 for a wrong one, without words
- S10 | standard output full (/dev/full) | not 0
- S11 | PYTHONIOENCODING=cp1252 and ascii, failure in a document with the letters of a tuple | crash, exit 1, unclear
- S12 | two runs at once | both 0
- S13 | `renamed` after a NAME, twice; --own-words twice, with compiled, before evaluator | stopped or 3; compiled: unclear words
- S14 | the program is a folder; /dev/null; a FIFO | 1, 1, hangs
- S15 | the program is a link to a script; a shell script without #! | 3 script; 1 doesn't start
- S16 | the digest in capitals | 1, unclear
- S17 | the wrong file is named, and its digest is taken by `digest` from that same file | 0 PASS: limit
- S18 | the set through a symlink in another edition's folder with another page | 0 PASS, the page beside the link isn't looked at
- S19 | all files with CR LF; only the page; only a document; only expected.jsonl; only run.py | 2,2,2,2, and 0 for run.py
- S20 | a .DS_Store in documents, in linux, beside run.py | 2, 2, 0
- S21 | folder with spaces; with letters outside ASCII; program with a space; a relative path; read-only; other working folder | 0
- S22 | Python 3.11 and 3.12 | 0; older without set_int_max_str_digits: crash, unclear
- S23 | one processor only | 0
- S24 | few open files allowed (ulimit -n 12) | 1 or crash

## C: compiled programs
- C01 | gcc isn't there | hangs, since the tree's build waits for an object that nobody makes
- C02 | the gcc in the path is another one (a script that adds a flag) | 3 without a word about it
- C03 | a program that never says that it is ready | hangs beyond 20 s
- C04 | the tree's E3/checks.json is changed, which its code reads and the digest leaves out | same digest
- C05 | the tree has no E3 page | 1, clear or not
- C06 | tree with decided names, run under `today` | 1
- C07 | python -O with the tree (its asserts vanish) | 3, same
