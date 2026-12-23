# Review: the Rust evaluator for edition 3

> **INCOMPLETE.** State of 2026-12-23 07:10 UTC. This is a partial version; the final one will replace it.
> Still running: 29,000 of the 100,000 programs, the third and last round of the review, and the
> repeat of several numbers in `REPORT.md`. Times and counts marked as open can still change.

This reviews `contrib/evaluator-rust` at commit `289d93496578a6c3fd38ea3c9862b855c6773d20` against the written rules of edition 3.
This version was written on 2026-12-23 07:10 UTC on Linux x86-64 with 4 processors and Rust 1.97.0. The reviewers did not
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

- **No wrong answer was found.** 71,000 new programs, half of them from a generator written for this
  review, ran on both evaluators with both observers. Wherever both answered, they agreed.
- **One real bug, medium.** A deep value whose tuples hold the same part twice crashes the program,
  and the answer is lost. Changing one line fixes it (finding 1).
- **One rule is not followed, low.** A document with more than 64 open arrays and objects must be
  refused, and is run. `REPORT.md` says so, but leaves out the sentence that decides it (finding 2).
- Five smaller findings are about memory, time and the wording of refusals.
- Eleven of the twelve readings of unclear rules are justified. The twelfth covers two limits: the
  one of 64 is not justified, the one of 8,000,000 bytes is open. I found no unclear rule missing.
- The numbers of `REPORT.md` that I have repeated so far hold, except for the memory of the long loop.
  Some of its statements do not hold, or only in part; they are listed below.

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
the 14 unit tests pass. Its speed is NOT MEASURED yet.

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
has 100,000 letters. **Expected:** the result 8 in a few MiB; the reference takes 19. **This
evaluator** gives the right answer and takes about 1,000 MiB. With 400,000 letters and 20,000
branches, a document of 1.6 MB needs about 8 GB, and ends with code 134 where less is free. The limit
does not help, because it is first tested at the first event (`machine.rs:232`), after the names are
built. **PROPOSED:** store each name once.

### 4. Every call pays for lets it never reaches (low)

**Rule.** No rule about time or memory is broken, and the answers are right. A new activation gets a
slot for every variable of the deepest nest of lets in its definition, also in branches that it does
not take.

**Program** `dead`: a loop of 50,000 rounds, with 20,000 nested lets in a branch that is never taken.
It takes more than a second, and a few hundredths of one with 10 such lets. Memory grows in the same way when calls wait for each other: 2,000 waiting calls hold 159
MiB with 5,000 such lets, and 3 MiB with 10.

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
every rule. **Program** `long`: a name of 1,000,000 letters and 20,000 parameters take 1.2 seconds,
and 0.03 with a short name. The answer is right. The reference runs out of 5 GB on it.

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
| 10 | The last line feed | justified | E3 11 keeps that framing for the image offer. |
| 11 | 64 levels | **not justified** | E3 11 and PI 18 decide it: finding 2. |
| 11 | 8,000,000 bytes | open | See below. |
| 12 | An enormous result | justified | The edition does foresee it: `projection.bounds` in `descriptor.json` has "encoded record limits" and the stop "incomplete". |

**The 8,000,000 bytes.** E3 11 gives the limit for the image's offer and adds "No corresponding new
reference limit". That supports the reading. Against it, `descriptor.json` has `offer.limits` with
`"bytes":8000000`, which `REPORT.md` does not cite, and the reference refuses 8,000,001 bytes. The
owner should say whom the limit binds.

**Is one missing?** I found none. My model had to choose a reading at every such place, from the text alone. No reading in it was
changed after it first met the two evaluators, and it agrees with the reference on all 71,000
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
| new | `a3a-pair` | 31,000,000–31,018,999 | 19,000 | 18,972 | 0 |
| new | `a3b-pair` | 32,000,000–32,017,999 | 18,000 | 17,974 | 0 |
| `compare/generate.py` | `a3a-pair` | 33,000,000–33,016,999 | 17,000 | 17,000 | 0 |
| `compare/generate.py` | `a3b-pair` | 34,000,000–34,016,999 | 17,000 | 17,000 | 0 |
| **All** | | | **71,000** | **70,939** | **0** |

36 of these programs have more than 64 open arrays and objects. The reference refuses them and
this evaluator runs them (finding 2); they are not counted as disagreements. The `linked-exact` runs paid
1,937,440 events, at least 32,421 of every priced operation.

On one program (31,013,522, `ordinary`) the reference needed more than the 60 seconds allowed, on a busy
machine. Repeated alone it took about 20 seconds and agreed.

The first five columns of numbers count the runs with the `ordinary` observer.

| Outcome | new, a3a | new, a3b | `generate.py`, a3a | `generate.py`, a3b | All | All, `linked-exact` |
|---|---:|---:|---:|---:|---:|---:|
| returned | 3,494 | 3,045 | 8,956 | 9,245 | 24,740 | 23,837 |
| failed, no rule matches | 0 | 261 | 0 | 466 | 727 | 702 |
| cut, on work | 7,384 | 6,591 | 5,781 | 5,219 | 24,975 | 24,229 |
| cut, on construction | 1,729 | 1,533 | 1,314 | 1,147 | 5,723 | 5,568 |
| interrupted | 1,643 | 1,586 | 949 | 857 | 5,035 | 4,906 |
| refused: the document's form | 1,938 | 1,848 | 0 | 66 | 3,852 | 3,852 |
| refused: not readable | 486 | 444 | 0 | 0 | 930 | 930 |
| refused: several grounds | 969 | 823 | 0 | 0 | 1,792 | 1,997 |
| refused: a walk is too long | 29 | 31 | 0 | 0 | 60 | 60 |
| refused: an analysis inside a primitive | 0 | 221 | 0 | 0 | 221 | 217 |
| report: `branch-number-out-of-range` | 0 | 116 | 0 | 0 | 116 | 108 |
| report: `built-in-choice-redeclared` | 113 | 71 | 0 | 0 | 184 | 173 |
| report: `case-number-out-of-range` | 130 | 68 | 0 | 0 | 198 | 186 |
| report: `choice-descriptor-outside-program` | 99 | 61 | 0 | 0 | 160 | 148 |
| report: `duplicate-branch-number` | 0 | 97 | 0 | 0 | 97 | 90 |
| report: `duplicate-choice-declaration` | 104 | 58 | 0 | 0 | 162 | 155 |
| report: `duplicate-pattern-variable` | 0 | 147 | 0 | 0 | 147 | 146 |
| report: `empty-rule-definition` | 0 | 125 | 0 | 0 | 125 | 118 |
| report: `incomplete-case-coverage` | 0 | 126 | 0 | 0 | 126 | 122 |
| report: `missing-operation-row` | 455 | 0 | 0 | 0 | 455 | 415 |
| report: `missing-required-grant` | 137 | 63 | 0 | 0 | 200 | 179 |
| report: `pattern-alternative-out-of-range` | 0 | 137 | 0 | 0 | 137 | 125 |
| report: `root-case-number-out-of-range` | 60 | 21 | 0 | 0 | 81 | 75 |
| report: `rule-head-arity` | 0 | 133 | 0 | 0 | 133 | 120 |
| report: `structural-selection` | 0 | 0 | 0 | 0 | 0 | 189 |
| report: `unadmitted-handle` | 130 | 64 | 0 | 0 | 194 | 185 |
| report: `undeclared-analysis-choice` | 0 | 128 | 0 | 0 | 128 | 122 |
| report: `undeclared-choice` | 99 | 76 | 0 | 0 | 175 | 159 |
| report: `undeclared-pattern-choice` | 0 | 126 | 0 | 0 | 126 | 121 |
| report: `unknown-occurrence` | 0 | 0 | 0 | 0 | 0 | 1,590 |
| report: `visit-zero` | 0 | 0 | 0 | 0 | 0 | 176 |
| the reference took over 60 seconds | 1 | 0 | 0 | 0 | 1 | 0 |
| **All** | 19,000 | 18,000 | 17,000 | 17,000 | 71,000 | 71,000 |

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
ground, each refusal. The 71,000 programs reached 455 of them; the new generator alone 455, `generate.py`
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
| Interruptions at every point, on 91 programs of the edition, run by a refuting agent (runs) | 4,608 | 0 |
| Bytes that are not a document: is it refused? | 26 | 0 |

## The numbers of `REPORT.md`

| Lines | Number | Repeated |
|---|---|---|
| 57–59 | 180 examples, 20 predictions, 38 witnesses, 26 reports, 12 interruptions, 438 runs | holds |
| 122–124 | 49 small documents | holds, 0 failed |
| 32–34 | about 3,700 lines, no libraries, no floating point, `unsafe` only in `memory.rs` | holds: 3,741 lines |
| 149–150 | The reference: 18 prepared sources with the hashes in `run.py`, 13 suites, 904 runs | holds |
| 31, 103 | The long loop takes 11 MiB | **does not hold**: the evaluator itself takes 2.3 MiB. 11 MiB is the size of the Python process that starts it. |
| 65–80 | 5,000 random programs per profile | NOT RUN yet |
| 86–92 | 20 planted bugs, 147 price controls | NOT RUN yet |
| 101–115, 184–195 | Times of long loops, deep values and large numbers | NOT RUN yet, needs a quiet machine |
| 119–121 | 12,000 documents with faults | NOT RUN yet |
| 151 | The probe image | NOT RUN yet |
| 30 | 47,829 runs compared in all | open until the rows above are done |

**Statements that do not hold, or only in part**

- Lines 32–33, "No function recurses over a document, a program or a value": freeing a value does
  (finding 1).
- Line 199, "A run stops when it holds more than 4096 MiB": not before the first event (finding 3).
- Lines 199–200, a result is left out "when its text is longer than 1024 MiB": also when it is
  slightly shorter (finding 6).
- Line 206, the time for a natural "grows with the square of its number of digits": it grows more
  slowly. Twice the
  digits took about 3 times as long, not 4.
- Line 177, for an enormous result "E3 116 gives no limit": true of E3 116, but `descriptor.json` does
  foresee it (row 12 above). Lines 171 and 176 also leave out the sentences that decide rows 6 and 11.

## How the review was done

- **Nine areas:** the reader and the shape of a document; names and binders; grounds and reports;
  analyses, rules and the screen; prices; evaluation; observation; numbers and sizes; unclear rules.
- **Two agents per area and round**, who did not know of each other. They had the written rules and
  `src/`. `compare/` was kept from them, and `REPORT.md` until their own list was written.
- **A third agent per area** tried to refute every claim, with both evaluators. I checked each claim
  that survived again myself.
- **Rounds.** Three rounds are planned and no more. Round 1 is complete and gave the findings above. Round 2
  is complete except for two refuters, and has nothing new that stands. Round 3 is still running, and
  its reviewers so far report nothing new.
- **Claims that fell**, for example: that the sample (0, 0) after a stop at `--memory-limit` breaks a
  rule (`LINKED-EXACT.md` 6 covers that end), and that a call deeper than 64 must stop (contract 102).
- **Rules kept.** I searched the transcripts of the agents of rounds 1 and 2: each reviewer wrote the list before
  opening `REPORT.md`, and nobody opened a forbidden path. As a further safeguard,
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
import json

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
~~~
