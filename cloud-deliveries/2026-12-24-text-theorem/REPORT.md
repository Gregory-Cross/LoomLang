# A theorem about compiled texts: 0619 read, a road, a first step

- **0619: true, but not about compiled texts.** No C text occurs in its proof, so it holds whatever the emitter writes. Of five changed texts that change the record, its proof notices none and its Python script three.
- **My road: read the C text by a proved reader, and compare each text with the layout.**
- **The first step is done, with its proof:** for programs made of the parameter, literals, `add`, `sub` and `compare`, nested to any depth, and for the text that the emitter really wrote. Three real texts are through.

## Still open

1. **Nobody but me has read it.** What to read first: `lean/Text/Assumed.lean` (22 suppositions) and the function `print` in `CText.lean`. Everything else is checked by Lean.
2. **The 22 suppositions are about C and the runtime and aren't proved**, only tried: 1,184 of 1,184 records of compiled images equal the evaluator's byte for byte.
3. **The record is that of `LoomE3`:** events, prices, balances, end. The other members of a line (fragments, accesses, waiting operands) are outside; the step from there to JSON is compared, not proved.
4. **Not covered:** `let`, tuples, choices, calls, rules, one site at both places of a `prim`, names in octal, and edition 4, on which 0619 stood. The order is in [04](04-road.md); calls are the hard piece.
5. NOT RUN: Windows, the pinned compiler, GCC other than 13.3, the runtime of the development build.

Written 2026-12-24T16:46:58Z. SOURCE, run or read here, unless marked.

## What 0619 proves, in two sentences

Take a machine that computes a + b, where a and b are each the input or a fixed number, paying a known price for each of four steps out of a budget; the machine's rules are given by a general step function. 0619 proves that for every input, every budget and every planned interruption the run of this machine is the one that you get by making the four payments one after the other and stopping at the first that fails. It says nothing about any program text that a compiler writes.

## What my first step proves

Given a C text as characters and a source program of the kind above. If a certain computation on the two answers yes, then for every input, budget and interruption the text writes the same record as the program's run, provided that C and the runtime's functions do, call by call, what 22 named sentences say. For three texts from the emitter the kernel has done the computation.

| | |
|---|---|
| Size | 1,252 lines of Lean, 440 of them the proof; 40 s from nothing; Lean's three axioms |
| Not empty | a machine that satisfies all 22 is there |
| Emitter's texts accepted | the three, and 240 of 240 random programs of the kind |
| Small changes of the three texts | 38,969 tried; 550 accepted, all in the document's digest, which the runtime checks itself |
| Changes of question 7 | 6 of 6 noticed |
| Lean's runs against the evaluator | 592 starts, 3,381 events, no difference |

## Where to find it

| Question | File |
|---|---|
| 1 | [01-statement.md](01-statement.md), pushed before I opened 0619 |
| 2, 3 | [02-what-0619-says.md](02-what-0619-says.md), [03-worth-keeping.md](03-worth-keeping.md) |
| 4 | [04-road.md](04-road.md) |
| 5, 6, 7 | [05-first-step.md](05-first-step.md); [lean/](lean); as a patch [E3-text.patch](E3-text.patch) |

The patch adds the folder `reference/lean/E3-text` and changes nothing else. SOURCE: it was applied and built from nothing on the base of the task (its `reference/lean` has the tree `a1abaf74` that proofs-joined names). It needs only `reference/lean/E3`. PROPOSED, not meant for main yet.

The scripts in [tools](tools) take the repository's tree, with the patch and the three writer patches applied, and a built evaluator as their first two arguments.

## Three things found on the way

- **A first version of my build didn't notice a changed text file:** Lake knows only Lean files as inputs. The fault run showed it; `lakefile.toml` now names the folder `texts`.
- **Building from nothing showed a second one:** the audit used a module that the default build doesn't make.
- **A forgotten `a1_release` changes neither the record nor the exit** ([log](logs/leak.txt)); only the live account sees it. A theorem about records can't replace that account.

Lessons: a theorem about compiled texts is one only if a changed text can break its build; plant the change in the text file itself, since that also shows whether the build knows the file as an input.
New ideas: PROPOSED · let the build of an image ask `textcheck` for every program of the kind, and count how many texts of the sets are covered, so that the road has a number (compiler/m2/development) · give the runtime's functions the 22 sentences as comments, so that whoever changes one sees what a proof rests on (compiler/m2/runtime) · a small C test that calls `a1_step`, `a1_release` and `a1_move` one at a time against `r_step`, `r_release` and `r_move`, since the panel tries them only together (compiler/m2/development).
