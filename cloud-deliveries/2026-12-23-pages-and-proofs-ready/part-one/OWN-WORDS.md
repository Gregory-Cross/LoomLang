# My own words on the pages

These sentences were written while the pages were joined. One other session has read them since; no person has. SOURCE: made by comparing the final pages with the reviewed and the joined ones; every sentence that stands in neither is listed. All of `docs/start/ENDINGS.md` is mine too (590 words), and so is the layout of its two example files, `unmatched.json` and `interrupted.json`.

## README.md

```text
You give a run an allowance, and it pays for each operation from it.
The prices stand in a fixed list; only choosing between branches and naming a value are free.
The run stops when what is left doesn't cover the next price.
It leaves a record of what was done and what it cost.
No part of it has been proved correct or has passed the project's own final checks, and any rule may still change.
It costs 36 units of **work** (effort) and 3 of **construction** (what is newly built: here the three binary digits of 7).
With 35 units of work allowed, the run stops before the addition and says why.
The browser shows the steps.
The reference evaluator, which you can build on Linux, also writes them down as a [record](docs/start/RECORD.md).
A more useful program [checks a claim about equations](docs/start/RUN.md#a-program-worth-running).
Somebody says that three equations have no solution and gives three numbers as evidence.
The program checks the evidence, and you needn't trust whoever found it.
Six short pages, in this order:
[How a run can end](docs/start/ENDINGS.md): with a result, with a stop, and in rarer ways, with examples.
A second text of edition 3, written in Lean, comes with proofs about that text ([reference/lean/E3](reference/lean/E3/README.md)).
They say nothing about the code of the evaluator or the compiler.
```

## docs/start/RUN.md

```text
Without git: on the [project page](https://github.com/Gregory-Cross/LoomLang), press **Code**, then **Download ZIP**, and unpack the whole ZIP: the page needs the other files of its folder.
It shows the steps but doesn't write [records](RECORD.md).
If your file breaks a rule, nothing is run and the old record stays.
Each gives the name of a set, its number of runs (936 in all), the size and fingerprint (SHA-256) of the records, and the time.
Ten of the runs must be refused, and the script checks that they are.
Tried on Ubuntu 24.04 only.
On Windows and macOS, use the browser: this build wasn't tried there, and on Windows the script can't start.
```

## docs/start/WRITE.md

```text
To run your copy in the browser, open it with **Open a file**.
On Linux, put it into the folder `LoomLang` and type there:
`python3 reference/ocaml/linux-quickstart.py ../loom-linux run my.json`.
- A `case_of` can't be an operand of `prim`, `length` or `get`, and neither can a `let` that ends in one.
[How a run can end](ENDINGS.md) shows each ending with an example.
```

## docs/start/RECORD.md

```text
A `let`, a `case_of` or a choice among rules adds lines without a price; the table below leaves them out, so its line numbers can have gaps.
After you have run [first.json](first.json) on Linux as in [Run it](RUN.md), this prints the record as a table:
So the same name always means the same value, but two values with different names can be equal too.
A step that only reads or picks out a value makes none and passes on the old name.
The second number, or the second part of `requested`, can be `null`: when the work isn't covered, the evaluator doesn't always go on to find the construction price.
If you have the start, you can run it again and compare: the same start gives the same record, byte for byte.
That shows that nobody changed the record, but you still have to trust the evaluator.
A program that checks a whole record against its start, without running it again, is not in this repository yet.
```

## docs/start/MESSAGES.md

```text
The call itself was paid.
The run was ended from outside, usually because it took too long or its record grew too large.
The start itself asked for the run to be cut off at one step, under `schedule`.
Most messages end with a place, such as `/program/definitions/main/sites/sum/1`.
`this edition defines the label K0 only at …`, `… H0 only at …`
Put `"K0"` back at `canonical` and `"H0"` at `hash`, in `context`.
A pool entry is a number, or a list that begins with `"tuple"`, `"case"` or, for a number in binary, `"natural"`.
Look first for a choice that is missing or misspelt in `declarations`, then go through the next table.
```

## docs/start/SHEET.md

```text
# 6.
A number may also be written in binary, lowest digit first:
`["natural", 3, "011"]` is 6.
B if S is `option.1`, E if it is another case of `option`, otherwise none
A price that uses up exactly what is left is still paid.
Nothing is paid for the step that isn't covered.
Examples of each:
[how a run can end](ENDINGS.md).
`canonical` must be `K0` and `hash` must be `H0`.
To get the longer one, add `linked-exact` at the end of the [`run` command](RUN.md#the-reference-evaluator-on-linux) and read the last line of the record.
```

## docs/about/DESIGN-EXPLAINED.md

```text
"A formation whose content already exists returns the existing reference and still pays in full, except on `a3a-pair` and `a3b-pair`, where every formation makes a new value.
The first refusal ends the run; the stop names its own site and visit" (`:85`).
"For batches 2, 3, 4, 6 and 14 the rules above are the trial rules of the installed evaluator pages.
This file adopts nothing" (`:159`).
**What it covers.** The [suite table](../../reference/ocaml/README.md#suites) lists all thirteen suites.
Other suites cover reads, calls, `let`, tuples, cases, rules, guards, admission reports and, in `b8`, division and comparison; `a3b` runs edition 3.
"Every Loom milestone so far is PARTIAL" ([How Loom was built](HOW-IT-WAS-BUILT.md#how-work-moved)).
- **Windows only.** `main` in `reference/ocaml/run.py` refuses to run on any other system.
- **A hash-locked toolchain.** Before compilation, `build` calls `verify_inputs` for 191 distribution entries and 25 link inputs.
It also checks the staged sources.
- **A byte-identical executable.** In `run`, a mismatch against either the reference profile or the build receipt produces `capture.json` with zero runs and an error before fixture execution (`run.py`, `run`).
- **Hash-only expected outputs.** Each suite's expected output is a byte count and a SHA-256 (`run.py`, `REFERENCE_RECORDS`), with no readable record beside the starts (`docs/about/WHERE-TO-PICK-UP.md:10`).
- **Read the code.** The evaluator is plain OCaml in `reference/ocaml/src/`, linked in the order `reference/ocaml/README.md:22` gives, after a staging step in `run.py` (`stage_sources`).
A build made another way must reproduce that staging: choose the regular `probe_switch`, strip the probe-only regions and rewrite the marked comparisons (`run.py`, `program_profile`, `guard_profile` and `stage_sources`); compiled as written, some natural comparisons would use OCaml's polymorphic order.
```

## docs/about/WHERE-TO-PICK-UP.md

```text
The reference evaluator [builds on Linux](../start/RUN.md#the-reference-evaluator-on-linux) and gives the recorded output of all 13 suites there, but its own runner, `run.py`, works only on Windows.
```

## Added after the two readers

By a second session, after it had read all the words above. These sentences nobody else has read.

```text
README.md
Why a price for every step? A run always ends, because its allowance does.
Its cost follows from fixed rules, not from the speed of a computer, so it is the same on every one.
And whoever gets a result also gets a list of what was done for it.
Of the work, 33 is for the addition, by a rule about the number of binary digits, and 1 each for entering the program, reading x and reading the 2.

docs/start/RUN.md
The answer is `truth.0(⟨⟩)`, which means *false*: the certificate is rejected.

docs/start/WRITE.md
To give back two values, end with a tuple: `["tuple", ["q1", "n2"]]`, where `q1` and `n2` are sites. The result is then written like `⟨3,2⟩`.
To carry a second value through a loop, give the definition one more parameter, and pass the new value in each call.
... they may name the same parameter or pool entry.
It may be an argument of a `call`, or a part of a `tuple` or a `case`.

docs/start/SHEET.md
**A call** costs 1 on top of its arguments. Entering the called definition isn't charged again.
The tuple `⟨3,2⟩`: s = 2 + 2 and j = 2, so 7 work and 3 construction.
Leave `export`, `schedule` and `scope` as they are.
```
