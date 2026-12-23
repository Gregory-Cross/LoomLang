# Review of pull request 3: an evaluator for edition 3 in Rust

**Verdict: MERGE AS IT IS.** Reviewed: commit `a8f2559eeb7a8da439a15e1488cba6d7e1bb4ab3`, still the head of the pull request at the end of this review. I found no wrong answer, nothing unsafe, and no wrong claim in its report. It joins with `main` without a conflict.

**Still open, all on our side:**

1. **Two rules aren't settled by the frozen page itself** (section 7). May a definition or a pattern variable be called `entry`? May white space stand before a document and between its tokens? The input page answers both, the first only by silence. The sealed set doesn't test the first at all. *Owner's decision:* where the answer goes, since the page is frozen.
2. **README.md** says that only `playground` and `examples` are outside contributions. With this merge it needs `contrib` in that sentence, or the text above it would speak for the contributor's work.
3. **There is no `contrib/` and no `CONTRIBUTING.md`** in this repository, neither at `d2a6cc41` nor on `main` (`aca5e91`). So "as they ask" couldn't be checked. I used LICENSE, README.md and the two existing outside folders instead.
4. **`compiler/check_pins.py` can't pass here, with or without the pull request**: on Linux it ends with INCOMPLETE, since it expects Windows tool paths. Please run it once on the PC after the merge.

SOURCE, unless a line says INFERENCE or PROPOSED. The rules in the source: `RULES-FOUND.md`. The contributor's claims: `CLAIMS.md`. The letter: `LETTER.md`. My programs: `check/`.

## 1. Safety

I read all of `src`, `compare`, `Cargo.toml`, `Cargo.lock`, `rustfmt.toml` and `.gitignore` before I ran anything.

- **The program** opens one file, the one named on its command line, for reading (main.rs 114). It writes to standard output and standard error only. It starts no program, uses no network and has no library but Rust's own. `strace` on one run, and the list of its system functions, show the same.
- **At build time** nothing runs: no `build.rs`, no macros of its own, no dependency. It builds offline in 11 seconds without a warning.
- **The scripts** in `compare` start the two evaluators, `cargo` and, in `build_reference.py`, the OCaml tools. They write to a temporary folder, or to a new folder that must lie outside the repository. `deep_and_long.py` traces a process that it started itself, to read its memory use. None uses the network.
- **The unsafe code** (memory.rs 35-50) is an allocator that passes each call on unchanged and counts the bytes. It is right: sizes and layouts go through as they come, and a wrong count could only move the memory limit. It is needed for what it promises: Rust ends a process whose allocation fails, so stopping earlier takes a count.

## 2. The thirty rules

Listed from the page and committed before I opened the source. **None is wrong or missing.** 80 hand-worked documents, all right on both evaluators. A fault planted for each rule was noticed by that rule's documents, 30 of 30.

## 3. The sealed set

`check/stored.py` compares ending, result, both amounts, the sample of `linked-exact`, whole reports, the number of grounds, and byte and place of a reader's refusal. **434 documents, 868 runs, 0 differences.** The contributor's report doesn't name this set, which is newer than its tests. The claim that all match comes out.

Nine kinds of false answers were planted in the comparison, in every run that they fit. All were noticed.

*What it can't see:* names of values, origins, holds, the order and number of events, the lines between them, and whether a document is refused for the right reason.

## 4. Drawn programs

| What | Programs or documents | Runs on each evaluator | Differences |
|---|---:|---:|---:|
| `drawn.py`, seeds 0 to 3999: all forms, wrong kinds, rules, analyses, recursion | 4,000 | 21,464 | 0 |
| `wide.py`: numbers of up to 10,000 binary digits, 150 calls deep, against answers worked out from the page | 2,847 | 2,847 | 0 |
| the same, this evaluator alone: 3,000,001 binary digits, 100,000 calls deep | 12 | 12 | 0 |

- 3,434 of the programs came to an end of their own. Each ran again with exactly its price, with one work less, and with one construction less if it used any. `drawn.py` works out from the events where each must stop, and that agreed too. Each program also had one stop by the schedule.
- **No difference, so nothing to reduce.** The unchanged program gives 0 differences in 1,613 runs of the first 300 programs. Of 22 faults planted against the rules of a run, 21 show there. The one that doesn't (two binders with one name) shows in `thirty.py`.
- One program was not compared at the full grant: seed 3247 calls itself inside an argument without end, and the reference needs over 20 seconds. With grants of 100, 200, 400 and 800 both agree.

## 5. Refusals and reports

`check/faults.py`: 1,092 documents under both observers with due answers from the page, and 1,500 texts with damaged bytes. **0 differences, all due answers met.** It covers:

- each of the 21 causes alone, and every pair of causes that can stand together: the grounds add up;
- 64 document errors, alone, and in a part of the pairs with a cause or with each other: the document error always comes first;
- the screen for analyses as operands: it always comes last;
- bytes that aren't text, repeated members and 13 odd forms of numbers, each with the refused byte and its place.

In my first run 14 due answers weren't met, and then 2: three mistakes in my own test, which I corrected. The two evaluators had agreed on all of them.

## 6. Its own tests

They run: 19 unit tests and 8 scripts, all pass, in about 9 minutes. Its 28 planted bugs are all found and the copy without a bug shows none, so the comparison can fail.

**What none of them sees.** I put five faults into one copy at once. All 19 unit tests and 7 scripts still passed, with the report's own seeds. (`planted_bugs.py` builds its own copies: NOT RUN on it.)

| Fault | Why it isn't seen |
|---|---|
| a FILE argument loses its last byte | every script uses standard input |
| Compare and Sub look only at the first 3,840 binary digits when they order two numbers | no longer numbers that differ lower down |
| Sub loses a borrow at binary digit 3,904 | the same |
| patterns match anything after six constructors | deep patterns occur only in unused definitions |
| `get` finds nothing from field 64 on | no program reads so far |

So the blind kind is a fault that begins only at a size. `check/blind.py` has a document for each, and the offered program passes them all. Two more faults that I took for invisible are seen: Compare looking only at the first 1,280 digits (by the grant of 1,000 decimal digits), and a wrong name for the variables of rule ten (by starts kept in the repository). The lost borrow at digit 1,536 passes the unit tests, `edition.py` and `small_cases.py`; the other scripts are NOT RUN on it.

*Also invisible to them:* a mistake that the reference shares, except where `checks.json` or the script's own prices speak.

## 7. Its report and the unclear rules

Every number that could be repeated came out (`CLAIMS.md`). Not checkable: the 34,046 runs of the review's scripts, which stand only in the contributor's repository, and that nobody read the OCaml source.

Is each of the twelve questions answered by the frozen page now? Lines are those of `EDITION.md`.

| # | Question | Sentence on the page |
|---|---|---|
| 1 | redeclared and repeated | yes, 118: "A declaration that does both gives two grounds, so option/2 declared twice gives three." |
| 2 | a label twice in `builtin_pool` | yes, 15: "A label may stand in it more than once, and each place is a root of its own." |
| 3 | `builtin_pool` without the constants | yes, 15: "possibly empty", and "then install any absent constant under E3-c" |
| 4 | no parameters | yes, 19: "A definition other than the entry may have an empty parameter list." |
| 5 | a definition or a variable called `entry` | **no**, see below |
| 6 | the order of nested visits | yes, 3: "the inner event has the lower number" |
| 7 | a stop at a hold that never becomes full | yes, 140: "A legal target or phase never reached causes no stop." This is nearer than the line that the report cites. |
| 8 | naturals in the walk | yes, though short, 118: "100,000 visits for the offered and literal roots together, with repetitions". Four runs of the sealed set fail if naturals don't count. |
| 9 | white space, byte order mark | **only after the document**, see below |
| 10 | a line feed at the end | yes, 15: "spaces, tabs, LF and CR after the document are allowed and not needed" |
| 11 | 64 levels, 8,000,000 bytes | yes, 15: "Apply PI 15's reader rules", and there "Opener 65 gives a reader tool error"; "This framing belongs to the standard input of a compiled image" and "No corresponding new reference limit" |
| 12 | an enormous answer | yes, 134: "A tool that can't write the answer ends the run as incomplete." |

**Question 5.** Line 19 forbids `entry` for parameters and keeps it for "occurrence entry". It names definition keys and pattern variables only where it says that they aren't empty. PROGRAM-INPUT.md 56 does the same. So `entry` is allowed for them only because nothing forbids it (INFERENCE). I built an evaluator that refuses it: **it passes all 868 runs of the sealed set**, yet differs from the reference.

**Question 9.** The page speaks of white space only after the document. For the rest it sends the reader to "PI 15", and says that this line number fits commit `856dec422a1c` only. There, line 15 has no word on white space. The sentence "Before the document, between its tokens and after it, the reader skips spaces, tabs, LF and CR" came later. It stands in the file at the freeze commit, and FREEZE.md says that those bytes count. So the answer exists, but the page and its record of the freeze point to two versions of one file. An evaluator that refuses white space before and between tokens fails the set in one document only, by one byte of position.

PROPOSED: one sentence for each in PROGRAM-INPUT.md, which goes on, or in the next edition. And three documents in the next sealed set: a definition called `entry`, a variable called `entry`, and a document with white space before it and between its tokens.

## 8. Fit

- **Licence:** MIT, "and contributors", covers it. PROPOSED, not needed for a merge: `license = "MIT"` in `Cargo.toml`.
- **Origin:** line 3 of its report names the contributor and the tool.
- **Private data:** none in the files. The commits carry only no-reply addresses.
- **Size:** 28 files, 300 kB, nothing generated but the usual `Cargo.lock`. `target/` is ignored.
- **Place:** it only adds `contrib/evaluator-rust` and changes no existing file. It is a folder beside `playground`, which is also a second evaluator.
- **History:** 25 commits, some with files that were later removed (the review and the notes). PROPOSED: merge them as one commit.
- **Pins:** the part of `check_pins.py` that reads the tree finds the same 568 digests in the same 28 files with and without the pull request, and 10,143 entries of at most 20,000. A digest planted in `contrib` shows.

## 9. How this was done, and what was not run

One session did all of it, without subagents. So nobody else has checked my reading. The reference was built from `d2a6cc41` with `linux-quickstart.py` and OCaml 4.14.1 from Ubuntu's packages. It passes the 13 recorded suites.

NOT RUN: Windows, macOS, other processors; `compare/build_reference.py`; the probe image; the sealed set's own `run.py` on this program, since it writes no records and has another command line; compiled programs.

To repeat: set `LOOM_RUST` and `LOOM_REFERENCE` to the two programs, then `python3 -I -B check/stored.py compiler/m2/editions/E3/tests --plant`, and `thirty.py`, `faults.py`, `wide.py`, `blind.py`, `drawn.py 4000` in the same folder. The longest takes about two minutes. `plant.py` builds the faulty copies.

Lessons: to learn what a test suite can't see, plant several faults at once and expect silence; two of my first six guesses were wrong, and only running them showed it.
New ideas: for each question that a reader of the page had to ask, build an evaluator with the other answer and see whether the sealed set still passes it (section 7); this found a rule without a test and could be a step before every freeze.
