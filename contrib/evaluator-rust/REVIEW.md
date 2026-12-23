# Review: the Rust evaluator for edition 3

This reviews `contrib/evaluator-rust` at commit `289d93496578a6c3fd38ea3c9862b855c6773d20` against the written rules of edition 3.
It was finished on 2026-12-23 on Linux x86-64 with 4 processors and Rust 1.97.0. The reviewers did not
write the evaluator. No file but this one was added or changed. No agent read `reference/ocaml/src`,
a copy of it, or a file that quotes it.

Results without a label are SOURCE: a rule says it, or a run showed it. *INFERENCE* is my own
conclusion, *PROPOSED* a suggestion.

**Short names.** *E3* is `compiler/m2/editions/E3/EDITION.md` and *PI* is
`reference/ocaml/PROGRAM-INPUT.md`; the number after them is the line. *Contract n* is entry n of
`contract` in E3's `descriptor.json`. Code lines are lines of `src/`. *Start document*, *event*,
*cut*, *ground* and *observer* mean what `REPORT.md` says. A *planted fault* is a change that makes a
copy of the evaluator wrong on purpose, to see whether a test notices.

## In short

- **No wrong answer was found.** 100,000 new programs, half of them from a generator written for this
  review, ran on both evaluators with both observers. Wherever both answered, they agreed.
- **One real bug, medium.** A deep value whose tuples hold the same part twice crashes the program,
  and the answer is lost. Changing one line fixes it (finding 1).
- **One rule is not followed, low.** A document with more than 64 open arrays and objects must be
  refused, and is run. `REPORT.md` says so, but leaves out the sentence that decides it (finding 2).
- Six smaller findings are about memory, time and the wording of refusals.
- Eleven of the twelve readings of unclear rules are justified. The twelfth covers two limits: the
  one of 64 is not justified, the one of 8,000,000 bytes is open. I found no
  whole question missing, only one detail of the tenth.
- The numbers of `REPORT.md` hold, except for the memory of small runs, which is the size of the Python
  process that starts them. Several of its statements hold only in part; they are listed below.

## Findings

*Medium*: a valid program gets no answer. *Low*: a rule or a promise is broken, but no valid program
gets a wrong answer. *Info*: a cost or an inexact statement. The appendix has a script that writes
the programs named here.

| # | Finding | Code | Seriousness | In `REPORT.md`? |
|---|---|---|---|---|
| 1 | A deep value that shares its parts crashes the program | `value.rs:127-133` | medium | no, it says the opposite |
| 2 | More than 64 open arrays and objects are accepted | `json.rs:158` | low | yes, "differs on purpose" |
| 3 | Long choice names use up the memory before the run starts | `code.rs:134-140` | low | no |
| 4 | Every call pays, in time and memory, for lets it never reaches | `machine.rs:413-422` | low | no |
| 5 | Refusals by the reader name the wrong byte | `json.rs:48-50`, `170`, `227-234` | low | no |
| 6 | `--result-limit` also drops results just below the limit | `value.rs:65-74`, `nat.rs:168-170` | info | no |
| 7 | Reading is slow when a definition has a very long name | `document.rs:701`, `729` | info | no |
| 8 | A long natural is converted to decimal again each time it is printed | `value.rs:59` | info | no |

### 1. A deep value that shares its parts crashes the program (medium)

**Rule.** E3 47 prices a tuple with "repetitions included", "even when content is shared", so such
values are ordinary. No rule limits their depth. `docs/spec/evaluator/OUTCOME.md` 53 lists "a stack
overflow without a guard" as an uncontrolled end, whose evidence is incomplete.

**Program** `lost`, in short:

~~~
d(p) = f(66000, p)
f(k, x) = 7 if k = 0, otherwise f(k − 1, ⟨x, x⟩)
~~~

**Expected**, and given by the reference after 123 seconds: the result 7. **This evaluator** prints
nothing on standard output and ends with code 134: "thread 'main' has overflowed its stack".
Programs that are cut or interrupted lose their answer in the same way (`double`). If the deep value
is itself the result, the line marked `incomplete` comes out and then the crash.

**Cause.** `Drop for Tuple` hands its fields to the loop in `free` only if one of them is held once
(`is_last`). In ⟨x, x⟩ the part x is held twice. So Rust's own code drops the two fields one after
the other, the second drop frees x, and the same happens one level further down, inside the first
call. The crash starts at about 65,400 levels with the usual stack of 8 MiB, and at about 1,870 with
the 256 KiB of test 4 in `REPORT.md`. That test has no deep value of this shape.

**Fix, PROPOSED.** In `value.rs:129`, ask whether a field is a tuple or a case, not whether it is
held once. In a copy with this change, both programs give the right answer, also with 256 KiB, and
the 14 unit tests pass. The programs
of test 4 run as fast as before, within what the clock can tell.

### 2. More than 64 open arrays and objects are accepted (low)

**Rule.** PI 18: "Opener 65 gives a reader tool error." E3 11 makes that a rule of the edition:
"Apply PI 15’s reader rules". (E3 cites older line numbers of PI; line 15 is now line 18.)

**Program** `open65`: a rule that nobody uses, whose pattern nests 29 constructors. **Expected:**
exit code 2; the reference says "nesting bound reached (reader tool limit) at byte 1063". **This
evaluator** runs it and returns 8. With 28 constructors (`open63`) both return 8.

Only documents that must be refused are affected, so no valid program gets a wrong answer.
`REPORT.md` calls the limit "provisional", as PI 18 does. But PI 20 names what would reopen it, and
until then it stands. The evaluator does apply the other provisional limits, those of 100,000 on the
walks. **PROPOSED:** count the openers in `json.rs:158`, or let the owner drop the limit in PI.

### 3. Long choice names use up the memory before the run starts (low)

**Rule.** No rule sets a limit on names or on memory. `REPORT.md` 199 promises that a run stops when it
holds more than `--memory-limit`, and 204 that reading takes memory "in proportion to its length".

After the reading, `Tags::number` stores the whole choice name again for every case number that the
program writes. **Program** `names`: 587 kB, one analysis with 10,000 branches on a choice whose name
has 100,000 letters. **Expected:** the result `option.0(⟨⟩)` in a few MiB; the reference takes 19. **This
evaluator** gives the right answer and takes about 1,000 MiB. With 400,000 letters and 20,000
branches, a document of 1.6 MB needs about 8 GB, and ends with code 134 where less is free. The limit
does not help, because it is first tested at the first event (`machine.rs:232`), after the names are
built. **PROPOSED:** store each name once.

### 4. Every call pays for lets it never reaches (low)

**Rule.** No rule about time or memory is broken, and the answers are right. A new activation gets a
slot for every variable of the deepest nest of lets in its definition, also in branches that it does
not take.

**Program** `dead`: a loop of 50,000 rounds, with 20,000 nested lets in a branch that is never taken.
It takes 0.95 seconds, and 0.01 with 10 such lets.
The reference had not finished after 50 seconds, so this size is NOT COMPARED. Memory grows in the same way when calls wait for each other: 2,000 waiting calls hold 159
MiB with 5,000 such lets, and 3 MiB with 10.

The memory limit does not always catch this. A full list is doubled in one step, and the limit is tested
only afterwards. With 5,000 such lets, 20,000 waiting calls and 1.9 GiB of address space,
`--memory-limit 1500` still ends with code 134 and no answer. With 900 it ends with code 3, as promised.

### 5. Refusals by the reader name the wrong byte (low)

**Rule.** PI 68: "A reader refusal reports the first byte after which no suffix could make the
document valid, or the end offset if input ended too soon." It also asks for a JSON Pointer to the
place, which is never given (`document.rs:19-22`).

| Document | Here | By the rule, and in the reference |
|---|---|---|
| `{"a":1,"a":2}` | 12 | 9, the end of the second name |
| `[nulx]` | 1 | 4, the first wrong letter |
| `["` ED A0 80 `"]`, bytes in hexadecimal | 2 | 3, the first byte that cannot follow |
| `["a` E2 9F, where the text ends | 3 | 5, the end of the input |
| `[1 1,"` FF `"]` | 6 | 3, the first of two faults |

The cause is the order of the checks: the text is first tested for valid UTF-8 as a whole, `null` is
compared as one word, and a repeated name is only noticed when its object closes. The exit code is 2
in every case, so this matters only to someone who looks for the fault.

### 6. `--result-limit` also drops results just below the limit (info)

The test adds up an upper bound of the length of each natural, which can be one digit too long.
**Program** `text`: with `--result-limit 1` its result of 1,048,569 bytes is left out, although the
limit is 1,048,576. The same value over 7 instead of 8 is printed. The answer says that it is
incomplete, and the end and the prices are right.

### 7. Reading is slow when a definition has a very long name (info)

The text of the place, with the definition's name in it, is built again for every parameter and
every rule. **Program** `long`: a name of 1,000,000 letters and 20,000 parameters take 0.8 seconds,
and 0.01 with a short name. The answer is right. The reference runs out of 5 GB on it.

### 8. A long natural is converted to decimal again each time it is printed (info)

E3 116 wants the full text of a result, so a natural that a result holds 500 times is printed 500
times. It is also converted from binary 500 times, which takes much longer than writing it.
**Program** `shared`: a natural of 100,000 digits, 500 times in one tuple, 116 kB in all.
It takes 6.3 seconds, and 0.03 with the natural once. The printed text is right.

## The twelve unclear rules

The questions are in the order of the table in `REPORT.md`.

| # | Question | Reading | Why |
|---|---|---|---|
| 1 | A built-in declared twice | justified | E3 104 counts the two faults "separately", so it is decided. |
| 2 | A label twice in `builtin_pool` | justified | E3 13 keeps "path multiplicity", contract 36 counts it "even at shared labels". |
| 3 | `builtin_pool` without the two constants | justified | E3 11 says "possibly empty", and "install any absent constant". |
| 4 | A definition without parameters | justified | Every passage (E3 11, E3 15, contract 38) forbids only the call. |
| 5 | The name `entry` | justified | E3 15 and PI 56 forbid it for sites and parameters, in sentences that also name the others. |
| 6 | Which visit comes first | justified | Decided, but not by the line cited. `SPAN.md` 3: a visit is the number "among attempts at that event site". `CALL.md` 3 and 13 agree. |
| 7 | Interruption after a hold that is never full | justified | Decided by contract 50 and PI 137: "A stage never reached cannot fire." |
| 8 | Naturals in the walk | justified | Contract 36: "visits counting repetitions". |
| 9 | White space, byte order mark | justified | E3 11 asks for "UTF-8 JSON", which allows the one and not the other. |
| 10 | The last line feed | justified | E3 11 keeps that framing for the image offer. See below for a second line feed. |
| 11 | 64 levels | **not justified** | E3 11 and PI 18 decide it: finding 2. |
| 11 | 8,000,000 bytes | open | See below. |
| 12 | An enormous result | justified | The edition does foresee it: `projection.bounds` in `descriptor.json` has "encoded record limits" and the stop "incomplete". |

**The 8,000,000 bytes.** E3 11 gives the limit for the image's offer and adds "No corresponding new
reference limit". That supports the reading. Against it, `descriptor.json` has `offer.limits` with
`"bytes":8000000`, which `REPORT.md` does not cite, and the reference refuses 8,000,001 bytes. The
owner should say whom the limit binds.

**A second line feed.** The same sentence of E3 11 calls "trailing data" invalid. Row 10 does not say
whether a second line feed at the end is such data. Both evaluators take it as white space and run the
document. I find that reading justified, for the reason of row 10, but no sentence says it.

**Is one missing?** Apart from that detail I found none.
My model had to choose a reading at every such place, from the text alone. No reading in it was
changed after it first met the two evaluators, and it agrees with the reference on all 100,000
programs.

The reviewers proposed more places where the text might be open. A sentence settles each of them, and
both evaluators follow it:

- a site that no root reaches, or that stands in a definition with an empty rule list (PI 56, "exactly
  one path from one such root");
- an entry that is defined by rules (PI 33, "The entry has a root");
- a parameter with the name of a site (PI 14), also in a definition by rules;
- `get` with the same child in both positions (E3 15 allows it for `add`, `sub` and `compare` only);
- an operation that E3 does not have, such as `divmod` or `mul` (E3 11 and E3 15: a document error);
- the count of a built-in choice that is declared again (PI 62, "denotes no single choice");
- two catalogue cases that differ only in the stored count (contract 32, "Identity is (unique name,
  count)");
- a branch on a choice of count 0 (E3 106: a number out of range, and nothing to cover);
- numerals and binary digits in one document, and binary digits outside the pool (contract 34, E3 13);
- "fresh" labels in the walk over `builtin_pool` (contract 36: only that walk knows labels);
- the call depth of 64 in contract 114 (contract 102: a limit on the compiled call stack);
- the extra `linked-exact` fields of `ADD.md` and `SUB.md` (E3 116 names only two).

## Tests

### New programs

I wrote my own generator, a model of the rules in Python and a list of 457 points of the rules. All
three come from the written rules, and were final before I opened `src/`, `REPORT.md` or a file of
`compare/` other than `build_reference.py`. They are not in the repository. The model gives the
expected answer, so each program was judged three ways: model, Rust and reference. Compared were the
end, the result or failure, both amounts, the sample, the whole report, and the kind of a refusal
with its number of grounds. For the reference, every event was compared with the model too.

| Generator | Profile | Seeds | Programs | Different programs | Disagreements |
|---|---|---|---:|---:|---:|
| new | `a3a-pair` | 31,000,000–31,024,999 | 25,000 | 24,968 | 0 |
| new | `a3b-pair` | 32,000,000–32,024,999 | 25,000 | 24,959 | 0 |
| `compare/generate.py` | `a3a-pair` | 33,000,000–33,024,999 | 25,000 | 25,000 | 0 |
| `compare/generate.py` | `a3b-pair` | 34,000,000–34,024,999 | 25,000 | 25,000 | 0 |
| **All** | | | **100,000** | **99,918** | **0** |

49 of these programs have more than 64 open arrays and objects. The reference refuses them and
this evaluator runs them (finding 2); they are not counted as disagreements. The `linked-exact` runs paid
2,766,194 events, at least 46,730 of every priced operation.

On one program (31,013,522, `ordinary`) the reference needed more than the 60 seconds allowed, on a busy
machine. Repeated alone it took about 20 seconds and agreed.

The first five columns of numbers count the runs with the `ordinary` observer.

| Outcome | new, a3a | new, a3b | `generate.py`, a3a | `generate.py`, a3b | All | All, `linked-exact` |
|---|---:|---:|---:|---:|---:|---:|
| returned | 4,630 | 4,204 | 13,154 | 13,727 | 35,715 | 34,460 |
| failed, no rule matches | 0 | 379 | 0 | 705 | 1,084 | 1,052 |
| cut, on work | 9,723 | 9,178 | 8,522 | 7,544 | 34,967 | 33,902 |
| cut, on construction | 2,249 | 2,158 | 1,927 | 1,665 | 7,999 | 7,773 |
| interrupted | 2,190 | 2,176 | 1,397 | 1,264 | 7,027 | 6,840 |
| refused: the document's form | 2,538 | 2,575 | 0 | 95 | 5,208 | 5,208 |
| refused: not readable | 636 | 623 | 0 | 0 | 1,259 | 1,259 |
| refused: several grounds | 1,266 | 1,117 | 0 | 0 | 2,383 | 2,658 |
| refused: a walk is too long | 37 | 44 | 0 | 0 | 81 | 81 |
| refused: an analysis inside a primitive | 0 | 327 | 0 | 0 | 327 | 322 |
| report: `branch-number-out-of-range` | 0 | 167 | 0 | 0 | 167 | 156 |
| report: `built-in-choice-redeclared` | 151 | 95 | 0 | 0 | 246 | 230 |
| report: `case-number-out-of-range` | 169 | 90 | 0 | 0 | 259 | 243 |
| report: `choice-descriptor-outside-program` | 131 | 83 | 0 | 0 | 214 | 197 |
| report: `duplicate-branch-number` | 0 | 141 | 0 | 0 | 141 | 132 |
| report: `duplicate-choice-declaration` | 131 | 85 | 0 | 0 | 216 | 208 |
| report: `duplicate-pattern-variable` | 0 | 184 | 0 | 0 | 184 | 182 |
| report: `empty-rule-definition` | 0 | 167 | 0 | 0 | 167 | 158 |
| report: `incomplete-case-coverage` | 0 | 161 | 0 | 0 | 161 | 156 |
| report: `missing-operation-row` | 599 | 0 | 0 | 0 | 599 | 543 |
| report: `missing-required-grant` | 170 | 88 | 0 | 0 | 258 | 232 |
| report: `pattern-alternative-out-of-range` | 0 | 182 | 0 | 0 | 182 | 169 |
| report: `root-case-number-out-of-range` | 80 | 28 | 0 | 0 | 108 | 102 |
| report: `rule-head-arity` | 0 | 193 | 0 | 0 | 193 | 176 |
| report: `structural-selection` | 0 | 0 | 0 | 0 | 0 | 245 |
| report: `unadmitted-handle` | 160 | 91 | 0 | 0 | 251 | 238 |
| report: `undeclared-analysis-choice` | 0 | 182 | 0 | 0 | 182 | 172 |
| report: `undeclared-choice` | 139 | 100 | 0 | 0 | 239 | 218 |
| report: `undeclared-pattern-choice` | 0 | 182 | 0 | 0 | 182 | 172 |
| report: `unknown-occurrence` | 0 | 0 | 0 | 0 | 0 | 2,281 |
| report: `visit-zero` | 0 | 0 | 0 | 0 | 0 | 235 |
| the reference took over 60 seconds | 1 | 0 | 0 | 0 | 1 | 0 |
| **All** | 25,000 | 25,000 | 25,000 | 25,000 | 100,000 | 100,000 |

### Can these tests fail?

I planted 29 faults, one at a time, in copies of the evaluator: wrong prices, a sample taken too
early, a missing ground, a wrong depth in a report, a lost carry, and so on. The copy without a fault
showed no difference.

| Programs | Faults seen, of 29 |
|---|---:|
| 3,600 of my generator | 27 |
| 600 of `compare/generate.py` | 11 |

Programs of the main run show the other two as well, one of them only after I had planted it more
widely. The author's generator misses mostly what it hardly writes: documents with grounds and faulty
text. The author's own `planted_bugs.py` covers other faults (see below).

Five more faults were planted in the arithmetic for long numbers. Programs with long numbers saw
four. The fifth leaves a zero on top of the stored allowance. It changed no answer in 1,102 runs with a
grant just above 2^64, of which 573 crossed that number: the later steps cope with such a zero
(INFERENCE).

### Rules that no program exercised

**Points of the rules.** I had listed 457 points that a program can meet: the price and each cut of every
priced operation, each result of each operation, the order of evaluation, each stop, each cause of a
ground, each refusal. The 100,000 programs reached 455 of them; the new generator alone 455, `generate.py`
alone 277. **No program reached these:** `walk.reserved labels`, `doc.rules is not a list`. I then tested
each with a document of its own, and both evaluators refuse it.

**No program can exercise these on this evaluator**, because it prints one line and no records:

- names of values, and which values are shared (E3 59);
- origins, tickets and the check of each assignment (E3 65);
- the lines for `enter`, `select`, matching and let (E3 67, 69), and the order in which values are
  dropped or moved (E3 55, 71);
- the form of the records, receipts and contexts (E3 110, 116, 118, 126);
- the record of an interruption (E3 122, 124), and the comparer B08 (E3 128);
- the report for an unknown profile, which another edition describes.

For the reference I compared the site, visit, order and debit of every event with my model, and
nothing else of these records.

**Lines of the Rust code.** All tests together reached 2,255 of its 2,263 lines. The rest are arms for cases that an
earlier check excludes, such as `unreachable!`.

### Directed tests

| What | Programs | Differences |
|---|---:|---:|
| All documents of the edition, both observers, event by event on the reference | 218 | 0 |
| Naturals of up to 2,500 digits, three ways | 900 | 0 |
| Naturals of up to 40,000 digits, model and Rust only | 240 | 0 |
| The limits of the walks, at 100,000 and at 100,001 | 10 | 0 |
| Counts, visits, case numbers and grants near 2^64, 2^128 and 10^30 | 15 | 0 |
| Grants just above 2^64, so that many runs cross it, model and Rust only (runs) | 1,102 | 0 |
| One document for each refusal that no generated program had shown | 28 | 0 |
| Interruptions, on 196 programs of the edition: up to 8 events each, at all three points, both observers (runs) | 4,698 | 0 |
| Interruptions at every point, on 91 programs of the edition, run by a refuting agent (runs) | 4,608 | 0 |
| Two documents of the edition with a byte removed, added or changed, or a piece cut or doubled | 4,000 | 0 |
| More programs of my generator, seeds 31,025,000–31,025,999 and 32,025,000–32,025,999 | 2,000 | 0 |
| Bytes that are not a document: is it refused? | 26 | 0 |

## The numbers of `REPORT.md`

I ran the author's scripts with their own seeds. The times are from a quiet machine.

| Lines | Number | Repeated |
|---|---|---|
| 30 | 47,829 runs without a difference | holds: 438 + 11,667 + 11,665 + 24,000 + 49 + 10, each part run again |
| 31, 103, 184–195 | 70,000,007 events in 1.3 seconds, 54 million a second | holds: 1.04 to 1.34 seconds |
| 31, 103–115 | 11 MiB for the long loop, and for three more programs | **does not hold**: the evaluator itself takes 2 to 3 MiB, and 9 for the long number. 11 MiB is the size of the Python process that starts it. The values from 75 MiB up hold. |
| 32–34 | about 3,700 lines, no libraries, no floating point, `unsafe` only in `memory.rs` | holds: 3,741 lines |
| 57–59 | 180 examples, 20 predictions, 38 witnesses, 26 reports, 12 interruptions, 438 runs | holds |
| 65–80 | 5,000 random programs per profile, and the table of outcomes | holds, every count is the same |
| 86–88 | 20 planted bugs | holds, all found |
| 90–92 | 146 of 147 price controls | holds |
| 101–117 | Deep values, long loops, large numbers: answers, events, times | holds; times within 0.05 seconds, except for the long loop |
| 119–121 | 12,000 documents with faults, 21 of 21 causes seen alone | holds |
| 122–124 | 49 small documents | holds |
| 149–152 | The reference: 18 prepared sources with the hashes in `run.py`, 13 suites, 904 runs, for both images | holds |
| 189–191 | The reference: about 11,500 events a second | holds: 10,400 to 12,400 |
| 197–198 | 700,000,007 events in 13.00 seconds | holds: 12.76 seconds |

**Statements that do not hold, or only in part**

- Lines 32–33, "No function recurses over a document, a program or a value": freeing a value does
  (finding 1).
- Line 199, "A run stops when it holds more than 4096 MiB": not before the first event (finding 3).
- Lines 199–200, a result is left out "when its text is longer than 1024 MiB": also when it is
  slightly shorter (finding 6).
- Line 206, the time for a natural "grows with the square of its number of digits": it grows more
  slowly. Twice the digits take about 3 times as
  long, not 4 (0.10, 0.29, 0.88 and 2.57 seconds from 250,000 to 2,000,000).
- Line 177, for an enormous result "E3 116 gives no limit": true of E3 116, but `descriptor.json` does
  foresee it (row 12 above). Lines 171 and 176 also leave out the sentences that decide rows 6 and 11.
- Line 201, code 3 "when only the result is left out": if that result is a deep value of the shape in
  finding 1, the line is printed and the code is 134.
- Lines 202–203, "give a lower limit": this helps only if there is room for one more doubling (finding 4).
- Line 204, reading takes memory "in proportion to its length": true of the reader, but not of the step
  after it that numbers the choices (finding 3).
- Line 35, "At twelve places the rules were unclear": the text decides rows 1, 3, 6 and 7, and the 64
  levels of row 11.

## How the review was done

- **Nine areas:** the reader and the shape of a document; names and binders; grounds and reports;
  analyses, rules and the screen; prices; evaluation; observation; numbers and sizes; unclear rules.
- **Two agents per area and round**, who did not know of each other. They had the written rules and
  `src/`. `compare/` was kept from them, and `REPORT.md` until their own list was written.
- **A third agent per area** tried to refute every claim, with both evaluators. I checked each claim
  that survived again myself.
- **Rounds.** The owner asked for rounds until two in a row found nothing new, and later set round 3
  as the last.
  **So that condition is not met.** Round 1 gave findings 1 to 7. Round 2 added finding 8. Round 3 gave no
  new finding, but two details: the second line feed (row 10) and the doubling past the memory limit
  (finding 4). A fourth round might still find small things.
- **Claims that fell**, for example: that the sample (0, 0) after a stop at `--memory-limit` breaks a
  rule (`LINKED-EXACT.md` 6 covers that end), and that a call deeper than 64 must stop (contract 102).
- **Rules kept.** I searched the transcripts of the agents of all three rounds: each reviewer
  wrote the list before opening `REPORT.md`, and nobody opened a forbidden path. As a further safeguard,
  `reference/ocaml/src` and `reference/ocaml/tools` were covered by empty folders while the agents worked.
- **The reference** was built with `compare/build_reference.py`, which shows no source. Its 904
  recorded runs match.

## Not checked

- Everything in the list of rules that no program can exercise, above.
- An error that my model, this evaluator and the reference all share. All three come from the same
  text, and I checked readings only where a reviewer doubted one.
- The order of events in the Rust evaluator, except where it changes the end, the amounts or the
  sample.
- The wording of refusals, and the place they name, except for the reader's bytes in finding 5.
- Naturals longer than 2,500 digits, deep values and long loops against the reference, beyond the
  programs named here: it is too slow or runs out of memory.
- Other editions and profiles, compiled programs, and the image offer.
- Windows, macOS, processors other than x86-64, and other versions of Rust.
- `compare/` itself. I read its scripts after my own list was final, but did not review them for faults.

## Decisions for the owner

1. Is the limit of 64 open arrays and objects a rule for every evaluator of E3 (finding 2)?
2. Does the limit of 8,000,000 bytes bind start documents outside the image offer?

## Appendix: the programs of the findings

This script writes them to the current folder, one start document each.

~~~python
import json, sys

def save(name, sites, pool={}, more={}, W=10**12, profile="a3b-pair", choices=[]):
    start = {"batch": "E3", "start": name, "context": {"admission": "A", "admission_map": "M",
        "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
        "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
        "pool": {"v": 8, **pool}, "admissions": {"h": "v"}, "offered": ["h"], "grant": {"W": W, "C": 10**12},
        "declarations": choices, "program": {"entry": "d", "definitions":
        {"d": {"parameters": ["p"], "root": "r", "sites": sites}, **more}},
        "selection": ["d", "entry", 1], "builtin_pool": []}
    with open(name + ".json", "w") as file:
        file.write(json.dumps(start, separators=(",", ":")) + "\n")

P = ["local", "d.p"]

# d(p) = d(<p, p>), for ever; the grant ends it
save("double", {"r": ["call", "d", ["t"]], "t": ["tuple", ["a", "b"]], "a": P, "b": P}, W=600000, profile="a3a-pair")

# d(p) = f(n, p), and f(k, x) = f(k - 1, <x, x>) down to k = 0, then 7
def countdown(name, n, step, dead={}, arms=[]):
    save(name, {"r": ["call", "f", ["n", "a"]], "n": ["literal", "n"], "a": P},
        {"zero": 0, "one": 1, "seven": 7, "n": n}, {"f": {"parameters": ["k", "x"], "root": "r", "sites": {
        "r": ["case_of", "c", "order", [[1, "end"], *arms], "go"], "c": ["prim", "compare", ["k0", "z"]],
        "k0": ["local", "f.k"], "z": ["literal", "zero"], "end": ["literal", "seven"],
        "go": ["call", "f", ["s", "y"]], "s": ["prim", "sub", ["k1", "o"]], "k1": ["local", "f.k"],
        "o": ["literal", "one"], **step, **dead}}})
countdown("lost", 66000, {"y": ["tuple", ["a", "b"]], "a": ["local", "f.x"], "b": ["local", "f.x"]})

# a pattern of n constructors: 28 open 63 arrays and objects at once, 29 open 65
def pattern(n):
    head = ["con", "option", 1, []]
    for _ in range(n - 1):
        head = ["con", "option", 1, [head]]
    save(f"open{2 * n + 7}", {"r": P}, more={"f": {"parameters": ["x"],
        "rules": [{"patterns": [head], "body": "b"}], "sites": {"b": ["literal", "v"]}}})
pattern(28), pattern(29)

# an analysis with 10,000 branches on a choice whose name has 100,000 letters
name = "c" * 100000
save("names", {"r": ["case_of", "s", name, [[i, f"b{i}"] for i in range(10000)], None], "s": P,
    **{f"b{i}": P for i in range(10000)}}, choices=[[name, 10000]])

# the countdown again, without tuples, with 20,000 nested lets in an arm that is never taken
countdown("dead", 50000, {"y": ["local", "f.x"]}, arms=[[0, "l0"]], dead={"l20000": ["local", "f.x"],
    **{f"l{i}": ["let", f"i{i}", f"l{i + 1}"] for i in range(20000)}, **{f"i{i}": ["local", "f.x"] for i in range(20000)}})

# x1 = <p, p>, x2 = <x1, x1>, ... x17: a result of 1,048,569 bytes
sites = {"r": ["let", "t0", "l1"], "t0": ["tuple", ["a0", "b0"]], "a0": P, "b0": P, "l17": ["local", "d.l16"]}
for i in range(1, 17):
    last = ["local", "d.r" if i == 1 else f"d.l{i - 1}"]
    sites.update({f"l{i}": ["let", f"t{i}", f"l{i + 1}"], f"t{i}": ["tuple", [f"a{i}", f"b{i}"]], f"a{i}": last, f"b{i}": last})
save("text", sites)

# a definition with 20,000 parameters and a name of 1,000,000 letters
name = "f" * 1000000
save("long", {"r": P}, more={name: {"parameters": [f"p{i}" for i in range(20000)], "root": "r", "sites": {"r": ["literal", "v"]}}})

# one natural of 100,000 digits, 500 times in one tuple; "shared1" has it once
sys.set_int_max_str_digits(0)
for name, n in ("shared", 500), ("shared1", 1):
    save(name, {"r": ["tuple", [f"a{i}" for i in range(n)]]} | {f"a{i}": ["literal", "big"] for i in range(n)}, {"big": 10**100000 - 1})
~~~
