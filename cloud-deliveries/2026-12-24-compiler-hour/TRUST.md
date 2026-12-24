# What a user must trust today, from the program to the answer

For a compiled run of edition 4 on Linux. SOURCE unless marked. *Proved* means: checked by the kernel of Lean. *Compared* means: tried on many cases, and equal. *Believed* means: neither.

| | Step | Standing today | On what it rests |
|---|---|---|---|
| 1 | The program does what its page says | **proved** for 18 of the 20 programs, against the rules as written in Lean (11 in part); 15 is only tried | `reference/lean/E3-shelf` (main) and `E4-shelf` (after-the-freeze): programs 01 to 14 and 16 to 19; each README says what is proved. 20 is proved on a branch only. A program of the user's own: nothing |
| 2 | The question reaches the program unchanged (`run.py`, the start document) | **compared** | small script, one reader |
| 3 | The rules in Lean are the rules on the page | **compared**: it can't be proved, since the page is prose | 1,001 programs, all equal (`E4/README.md`) |
| 4 | The evaluator follows the rules | **compared** | edition 4's set of 843 documents; the records were made with this evaluator, a part of them also by hand and by the Lean text |
| 5 | The translator (Python, 4,472 lines) writes a right C text | **proved for each text that a small checker accepts**, for edition 3 without definitions by rules; else **compared** | text-theorem-four at 2aa5fb9f, unfinished and read by nobody else: 225 of the 248 programs that can run, 9 of the 14 first shelf programs. Edition 4: nothing proved |
| 6 | The runtime library (C, 6,281 lines with headers and the starting program) does what the proof supposes | **compared**: 25 sentences by name, each tried call by call | five of the first 22 were false as worded (runtime-sentences), and are narrowed now |
| 7 | The C compiler | **believed**, and compared: gcc and clang, three versions each, three levels, 1,508 runs in each row without a difference | many-compilers at 1b756d68 |
| 8 | Stack, system, processor | **believed** | on Windows the finished file is read back and its stack is checked; on Linux it isn't |
| 9 | The last line of the record is the answer | **believed** | one line of JSON |

**Why a compiled run may still be believed today:** steps 5 to 8 can be skipped for any single run by letting the evaluator run it too and comparing the records byte for byte. That is what "compared" means in the coverage table. It costs the evaluator's time, so it is no help exactly where compiling matters most.

**Where the list is weakest.** INFERENCE. Step 6. Even with step 5 finished, all prices and all new values are made in one supposed sentence, `r_step`, about C code that nobody has proved.

## Which single piece of work would shorten the list most?

PROPOSED: **finish step 5 for edition 4**: definitions by rules, the operations of edition 4, and the way from the start document to the text. The translator then leaves the list for every program, also those nobody has written yet, and with it a part that changes at each new edition.

- Its size by the branch's own road (INFERENCE there): 700 to 900 lines of Lean for rules, 900 to 1,200 for edition 4, 400 for the start document; together 2,000 to 2,500. Comparable work done: choices 1,065 lines, calls 1,386, where the road had said 2,500 to 3,000 for calls.
- Not proposed as the first: proving the runtime. It would shorten the list more, but nothing done so far gives its size. The nearest work tried its functions and proved none.
- The cheapest gain is another reader for what is there: the first statement had 22 suppositions, and readers found 5 false and two holes in the checker.

