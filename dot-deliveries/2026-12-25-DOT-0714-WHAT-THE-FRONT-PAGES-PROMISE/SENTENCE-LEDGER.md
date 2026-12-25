# Sentence ledger

SOURCE: exact numbered passages from base. INFERENCE: T = true at explicitly stated level of claim (including reported tests), M = true core but potentially misleading, F = false if read literally. Mixed rows are annotated; prose quoted in full where it shares context. “Reported” is a source assertion, not an independent rerun. Pure syntax examples and neutral navigational instructions are omitted unless they express a capability, advantage, correctness/safety or future promise.

## README.md:3 — M
> L3: Loom is a small, unfinished language for exact computations. You give a run an allowance, and it pays for each operation from it. The prices stand in a fixed list; some steps are free, such as choosing between branches and naming a value. The run stops when what is left doesn't cover the next price. It leaves a record of what was done and what it cost. The aim is that others can check a run from its record; today you can check part of it.

INFERENCE: State and records; “unfinished” suggests future feature delivery; RECORD 18,67–80 limits record checking. Card Why and 0711 final paragraph limit discovery.

## README.md:5 — M
> L5: Why prices? Under the rules, every run ends. Only calls can keep it going indefinitely, and each costs at least one unit of a finite work allowance. A run's cost follows from fixed rules, not from the speed of a computer, so it is the same on every one. It says nothing about seconds, memory or the size of what a run writes: a run for 132 work can write 128 MB. And whoever gets a result also gets a list of what was done for it.

INFERENCE: SHEET 19–46 prices a call; ENDINGS 16,34 distinguishes external interruption. Not a termination theorem for arbitrary Loom design (DESIGN §1.41). Fixed prices are semantic; RECORD 43–55 physical resources not covered.

## README.md:7 — T/M
> L7: It is a research project, not a tool for daily work. Neither the evaluator nor the compiler has been proved correct, and the project hasn't passed its own final checks. An *edition* is one fixed set of rules and prices. [Edition 3](compiler/m2/editions/E3/FREEZE.md) and [edition 4](compiler/m2/editions/E4/FREEZE.md) are frozen: any change to their rules or prices makes a new edition. Edition 4 is edition 3 with seven more operations, among them a product and a division; what was there before keeps its price. Everything outside a frozen edition may still change.

INFERENCE: Research/not daily tool and absence of qualification retained; DESIGN §14 and COMPILE 3. Edition claim matches EDITION-4 5. Last sentence implies future maintenance; patch.

## README.md:11 — T/M
> L11: Download this repository (**Code**, then **Download ZIP**) or clone it, and open `playground/index.html` in a browser. There is nothing to install. It runs both editions, and so does the evaluator on Linux. **Begin with edition 4** for programs of your own: it has all of edition 3 at the same prices, and a product and a division besides. [One word in the file](docs/start/SHEET.md#edition-4-seven-more-operations) chooses it. Most examples here were written for edition 3; they give and cost the same in edition 4. Choose the example "2. Adding two numbers" and press **Forward**.

INFERENCE: RUN 7–17,48–56 reports browser/Linux; EDITION-4 5 shared prices, not universal record identity. Most examples shared retained as stated; no new browser run.

## README.md:13,21 — T
> L13: You see this program compute x + 2, one priced step at a time. The example sets x to 5 and `two` to 2:
> L21: The result is 7. It costs 36 units of **work** (effort) and 3 of **construction** (what is newly built: here the three binary digits of 7). Of the work, 33 is for the addition, by a rule about the number of binary digits, and 1 each for entering the program, reading x and reading the 2. With 35 units of work allowed, the run stops before the addition and says why. That is a proper ending, not a crash.

INFERENCE: RECORD 65 and SHEET 19–46: 33+3=36 work, 3 construction; stop distinct from crash ENDINGS 20–34.

## README.md:23 — T/M
> L23: The browser shows the steps, and under **Alive** how much the run holds at each of them: a count that costs nothing and that no edition limits yet. The reference evaluator, which you can build on Linux, also writes them down as a [record](docs/start/RECORD.md).

INFERENCE: RECORD 43–55 Alive count draft and not bounded; reference records priced steps, not necessarily Alive itself.

## README.md:25 — M
> L25: A more useful program [checks a claim about equations](docs/start/RUN.md#a-program-worth-running). Somebody says that three equations have no solution and gives three numbers as evidence. The program checks the evidence, and you needn't trust whoever found it.

INFERENCE: RUN 68–74 says original program tested, not proved; independence from finder is conditional on correct checker, faithfully supplied instance and correct evaluator (examples 39).

## README.md:27,33–39 — T
> L27: **You have a solution already?** [Check a solution of your own](docs/start/YOUR-OWN.md): for a cheapest walk, one small file and one command.
> L33: 1. [Run it](docs/start/RUN.md): in the browser, or with the reference evaluator on Linux. It ends with a program that checks a claim about equations.
> L34: 2. [Write a program](docs/start/WRITE.md) of your own, with [ten patterns to copy](docs/start/PATTERNS.md), from a choice to a search, and [a long loop](docs/start/LONG-LOOPS.md). It needs numbers below 0? [Ten definitions to copy](docs/start/NEGATIVE.md) compute with them, and [nine more](docs/start/FRACTIONS.md) with fractions.
> L35: 3. [Read a record](docs/start/RECORD.md): what a run leaves behind, and what you can check in it. The script there only adds up the payments: a record whose result somebody has changed passes it.
> L36: 4. [What the messages say](docs/start/MESSAGES.md), when a program is refused or stops.
> L37: 5. [How a run can end](docs/start/ENDINGS.md): with a result, with a stop, and in rarer ways, with examples.
> L38: 6. [Everything on one page](docs/start/SHEET.md): all expressions and prices of editions 3 and 4, to look things up in.
> L39: 7. [A shelf of small programs](examples/README.md), from an addition to a certificate that a number is prime, each with its answers and prices.

INFERENCE: YOUR-OWN 56–76, RUN, WRITE, PATTERNS, LONG-LOOPS, RECORD, MESSAGES, ENDINGS, SHEET, examples 14–47 supply the described instructions.

## README.md:40–41 — T/M
> L40: 8. [A page for a language model](docs/start/MODEL.md): give it to a model, and let it write the program.
> L41: 9. [Prove a program](docs/start/PROVE.md), if you know a little of the proof checker Lean: for every input, not only for those you tried. At its end an exercise, the greatest common divisor.

INFERENCE: MODEL 7 cautions model error; PROVE 135–138 restricts theorem to modeled runs. No promise of all-input execution qualification.

## README.md:45,47 — T (reported)
> L45: Loom is the work of one person, Gregory Cross, directing AI agents. No human wrote this version's code or its specification. It has gone through several iterations: the earlier ones took about a year, and this one, a clean-slate redesign run by a team of agents (Claude Code coordinating OpenAI Codex agents), took about ten weeks. This repository is published so the ideas and the work can be read, reused or continued. See [How Loom was built](docs/about/HOW-IT-WAS-BUILT.md) for the process, including what did not work.
> L47: Apart from the two folders named below, the folders [playground](playground/README.md), [examples](examples/README.md) and [contrib](contrib/evaluator-rust/REPORT.md) are the exceptions: they are outside contributions, and the paragraph above does not speak for them. Two tools are described separately here. [contrib/record-diff](contrib/record-diff/README.md) finds the first difference between two records. [contrib/second-set](contrib/second-set/README.md) gives more tests for evaluators.

INFERENCE: Author provenance and reuse intentions not experimentally checkable from bound sources; retained. Related tools linked but not in supplied input.

## README.md:53 — T (reported)
> L53: | Reference evaluator ([reference/ocaml](reference/ocaml/README.md)) | Runs. It and the rules of the edition decide what a program means; where they differ, that is a fault to report. It has whole numbers from 0, groups of values (tuples), labelled values (cases), and functions that can call themselves. Edition 4 adds products, divisions, shifts and operations on binary digits. There are no fractions and no text. An early version was reviewed by other AI agents of the team. That review doesn't cover what was added since, which has [its authors' tests](reference/ocaml/README.md#receipt-and-standing) and agrees with the playground on the runs that were compared. |

INFERENCE: 0302 REPORT §2 finite Linux suite; RUN 48–56 test comparison; no current source/build or independent playground evidence.

## README.md:54 — T/M
> L54: | Compiler ([compiler](compiler/m2/OPEN-ITEM.md)) | Turns some small programs into Windows programs, whose runs are compared with the evaluator. Unfinished: the linked list of open items includes runs that still differ. The Windows build can't be made from a clone of this repository. **On Linux, as a trial with ordinary GCC,** [you can compile a program yourself](docs/start/COMPILE.md) and compare its record with the evaluator's. Of the 895 test starts of edition 4, 699 gave the same record byte for byte, 66 were refused before the run by both, 3 broke off at a limit of the build, and 127 the compiler doesn't take. In a trial of ours a certificate for a 200-digit prime was checked in under a second; the evaluator takes about a minute. With small numbers the compiled programs were only three to four times as fast, and compiling takes a second first. This is a test and no proof. A program with a definition by rules that may fit no rule can't be compiled yet, such as [07](examples/07-exact-difference/README.md) and [14](examples/14-changing-table/README.md) of the shelf, and the trial build has room for a limited number of calls open at once, between 64 and some thousands in our trials, and breaks off beyond it. [a4_real.py](compiler/m2/development/a4_real.py) compiles three larger programs and compares their records. |

INFERENCE: COMPILE 3,11,28 corroborates vector 699/66/3/127 and Linux conditional comparison; older 0302 §3 G28 smoke. Exact prime timing is a reported trial, not independently re-run, and small-number speed must not imply general speed.

## README.md:55–60 — T/M
> L55: | Playground ([playground](playground/README.md)), by SpysyWeeb on GitHub | A page that steps through runs of editions 3 and 4 in the browser. It is a second evaluator, for looking and learning: the edition's pages and the reference evaluator decide. |
> L56: | Written syntax | None yet. Programs are JSON files. The code samples in the design documents are invented and have never run. |
> L57: | Specification ([docs/spec](docs/spec/README.md)), [edition 3](compiler/m2/editions/E3/EDITION.md) and [edition 4](compiler/m2/editions/E4/EDITION.md) | The two editions are frozen ([3](compiler/m2/editions/E3/FREEZE.md), [4](compiler/m2/editions/E4/FREEZE.md)). The rest are drafts. |
> L58: | Proofs | Not proved are the two main theorems of the design ([DESIGN.md](docs/design/DESIGN.md), §14), and anything about the code of the evaluator or the compiler. Proved are statements about the written rules and about programs that run by them. A second text of each edition, written in Lean, comes with proofs about that text ([edition 3](reference/lean/E3/README.md), [edition 4](reference/lean/E4/README.md)). Further proofs say, for every input, what the answers of most programs on [the shelf](examples/README.md) mean by those rules ([edition 3](reference/lean/E3-shelf/README.md), [edition 4](reference/lean/E4-shelf/README.md)). [What a proved program is](docs/start/PROVED.md) shows one, for readers who don't know Lean. |
> L60: **PARTIAL**, a word you will meet in many documents, marks a stage where some checks are done and the open ones are listed. It is not acceptance.

INFERENCE: RUN 17 second evaluator learning; WRITE 5 JSON; PROVED 83–89 model and code caveat; DESIGN §14 two theorem goals. PARTIAL not acceptance. “yet” is unnecessary.

## README.md:64–66 — M
> L64: The design is much larger than what runs. Programs, theorems and compiled output are to be entries in one store, and each fact about them a *claim* that carries its evidence. There are no types. Five separate views take their place: meaning, effects, usage, representation and evidence. A faster way to run a program is to be allowed only with evidence that it gives the same answers. A compiled program must agree with the evaluator; it may stop earlier only for a resource that it declares, such as memory.
> L66: The longer-term aim is called **SkeinLab**: to use the same machinery to describe hard problems in other mathematical structures, such as a geometry, and to look for the connections that such a description reveals.

INFERENCE: DESIGN introduction 9, lines 35–37 marks optimization and facets as design, not implementation. Card Why says project being finished; 0711 explicitly no mathematics-only job shown. Replace future tense with historical design.

## README.md:68–72 — T (reported)
> L68: - [Ideas worth taking](docs/about/IDEAS.md): ten ideas of the design in plain language, with a glossary.
> L69: - [Design and specification, explained](docs/about/DESIGN-EXPLAINED.md): a long guided tour.
> L70: - [DESIGN.md](docs/design/DESIGN.md): the full design. Every item is tagged `[decided]`, `[proposed]` or `[open]`.
> L71: - [Where to pick up](docs/about/WHERE-TO-PICK-UP.md): open items and next steps.
> L72: - `AGENTS.md`, `.agents/`, `.claude/` and `.codex/`: the instructions the agents worked under.

INFERENCE: Retain links/document labels, not a continuation commitment; not all targets supplied.

## examples/README.md:3,5 — M
> L3: *What do Loom programs look like, and what is one good for?*
> L5: Any computer algebra system answers these small questions at once. The point here is the record: every run leaves a list of its steps and what each cost, and somebody else can check that list, today [in part](../docs/start/RECORD.md#what-you-can-check).

INFERENCE: Universal “any computer algebra system” not supported. 0705 standalone Lean actually did six refutations, four completed comparisons; 0711 explicitly no requiring task found; RECORD 67–80 partial check only.

## examples/README.md:14–18 — T/M
> L14: 01-add-and-budget input-1.json | Result: 5 | 32 work and 3 construction | MATCH
> L15: 01-add-and-budget input-2.json | Stopped: work ran out | 3 work and 0 construction | MATCH
> L16: ```
> L18: Every program has two inputs or more. A run pays *work* for effort and *construction* for each new value, out of an allowance that the input sets. `MATCH` means that how the run ended, and what it paid, are those in the folder's `answers.json`. `all` in place of the name runs the whole shelf.

INFERENCE: 01 answers.json records result5 W32 C3, stop W3 C0. Construction counts cells not merely one per value (SHEET price table). Matching is comparison not proof.

## examples/README.md:20–33 — T/M
> L20: **Begin with three:** [01](01-add-and-budget/README.md), an addition, and the same one with too little to pay for it. [19](19-primes-below/README.md), how many primes are below N. [08](08-prime-proof-tree/README.md), a certificate that a number is prime. Then by your question:
> L22: | Your question | Program |
> L23: |---|---|
> L24: | Is this number a prime? | [08](08-prime-proof-tree/README.md), for primes below 300, and [16](16-proth-prime/README.md), for large ones of the form k · 2^e + 1 |
> L25: | How many primes are below N? | [19](19-primes-below/README.md) |
> L26: | Is there no cheaper way from here to there? | [09](09-shortest-walk/README.md) |
> L27: | Can these inequalities or equations all hold? Is this meal the cheapest that has all I need? | [24](24-linear-inequalities/README.md) |
> L28: | How many colours does this map need? | [21](21-colours/README.md) |
> L29: | Is this expression never negative? | [25](25-never-negative/README.md) |
> L30: | Do these two circuits always say the same? | [22](22-circuits/README.md) |
> L31: | Can these conditions, each a choice of yes or no, all be met at once? | [23](23-refutation/README.md), also for a proof that a solver wrote |
> L33: [All programs](ALL.md) are on a page of their own: one for each thing that the language can do, and more questions.

INFERENCE: Corresponding shelf README/answers support bounded tasks; questions identify mathematical tasks, not universal solvability or search. Retain with next certificate scope paragraphs.

## examples/README.md:37–41 — T
> L37: Each gets a question and a certificate, and only checks. None of them searches for a certificate.
> L39: - `shown`: the certificate was accepted, so the claim in the question is true, if the program is a correct checker, `run.py` passed on your question faithfully, and the evaluator ran the program correctly. All three have been tested. The first is [proved](../reference/lean/E3-shelf/README.md) for programs 08, 09, 10, 12 and 13, by the rules as they are written down there. For 11 only [something about the lists of the certificate](../reference/lean/E3-shelf/README.md#the-step-that-isnt-in-lean) is proved, not that the graph can be drawn. The other two are not proved.
> L40: - `not shown`: the certificate was rejected. That says nothing about the claim: a prime with a bad certificate is still prime.
> L41: - `nothing shown`: the run stopped, or it answered another question than the one you asked.

INFERENCE: Program pages 08–13 state certificate checker, examples 39 names input/evaluator premises and 11 exception. PROVED 80–87 repeats proof boundary.

## examples/README.md:43 — M
> L43: Programs 16 to 20, and all with a higher number, say on their pages what each answer means. Some of them check a certificate too, the others answer the question themselves. What a yes means there is proved as well, for the program and the written rules, not for the evaluator.

INFERENCE: EDITION-4 110–112 qualifies 16–19; 23 README, 0705 show soundness scope. Avoid one blanket theorem claim; defer to each actual statement.

## examples/README.md:45,47 — T (reported)
> L45: Programs 08 to 13 reject in more than one way: with `truth.0(⟨⟩)`, with 0 or with `option.0(⟨⟩)`. If a line begins with `Nothing compared:`, `run.py` refused the input and nothing was run, for example because a question isn't of the kind that the program takes.
> L47: For 09 and 13 their pages say how much is always enough. For the others, run one on something small first: with larger numbers the prices grow fast.

INFERENCE: 09/13 README allowance sections; false evidence and caps retained.

## examples/README.md:51,59,61,67,69 — T (reported)
> L51: For a cheapest walk, [check a solution of your own](../docs/start/YOUR-OWN.md) goes through it step by step.
> L59: There is no `MATCH` now, because nothing is compared. Don't change the files of the shelf themselves: `run.py` notices and refuses.
> L61: An input is a short form. `[5, 3]` is a tuple, and `{"case": "option", "number": 1, "payload": 7}` is `option.1(7)`. In the questions and certificates of programs 08 to 13 a number may have a minus sign where its page allows it; `run.py` turns it into a pair or a case, because Loom itself has no negative numbers. For program 14 it turns each position into the way to it in the tree. `run.py` makes a whole [start](../docs/start/WRITE.md#the-parts-of-a-start) of it and of `program.json`. To see the starts and the records, name a new folder:
> L67: With `--prepare` added and another new folder, it writes only the starts and needs no evaluator. Open one [in the browser](../docs/start/RUN.md#in-the-browser-on-any-system) with **Open a file** to step through it. That way needs only Python. It was tried on Linux only.
> L69: A run may take 30 seconds and write 64 MiB. That is soon used up, since a record has about one line for each step, and long ones. In our trials program 08 finished for every prime below 300, but not for 1009, and the second input of program 12 wrote 53 MiB. Beyond the limit the line says `No answer:`, whatever the allowance.

INFERENCE: YOUR-OWN tutorial and source run.py support instructions and explicit capture limits; 0705 two incomplete refutation arms corroborate no answer.

## examples/README.md:73 — M
> L73: An outside AI model wrote the programs, except 07, 14, 15 and 19. 19 and those with a number above 22 are shorter forms that other AI sessions made of programs of that model. Other AI sessions wrote the second programs for comparison and read all of them. You needn't take our word for them: `run.py` repeats the runs of this page, and that a yes is right is proved for each program that checks a certificate, except 11 (above). No person has read the programs.

INFERENCE: PROVED 80–87 enumerates remaining assumptions; provenance reported, not independently verified; change trust wording.

## docs/start/CHECK-A-RECORD.md:3,5,7,9,11,15,27,29,31,33 — T
> L3: This page is about edition 3. A record of edition 4 (`a4-pair`) has other members in places: its rules are on [the edition's page](../../compiler/m2/editions/E4/EDITION.md) and in [its list of members](../../compiler/m2/editions/E4/MEMBERS.md).
> L5: A **start** describes a program, its input and the allowances for work and construction. A **record** is the sequence of JSON lines for one observer. A **Commit** pays for a step and publishes its effect. A **projection** is the last line of a run that reaches entry and finishes with a result, a cut, a failure or a stop of the schedule. A pre-entry report stands alone.
> L7: **Decide what you can claim.** Checking the shape of each line establishes only that shape. For exact agreement, predict each line from the start and what you have already verified. Get E3's own rule file (`descriptor.json`) and verify its digest independently, even if the producer supplies a matching copy. Keep separate evidence that output and cleanup succeeded. See E3-a, Domain and document, and E3-e, Observation and interruption.
> L9: **Check for a run first.** If a [run sheet](RUN-SHEET.md) came with the lines, check it: it checks the named file fingerprints and reported ending, and can repeat the start; it does not prove provenance or correctness. Follow E3-a's input rules for the reference evaluator or the compiled program. For an evaluator invoked by [the E3 runner](../../compiler/m2/editions/E3/tests/README.md#judge-your-own-evaluator), read exactly BYTES bytes and then the end of input (EOF). The runner omits the document file's final line feed (LF). A compiled image instead follows E3-a's LF and EOF framing.
> L11: Validate the whole document, including unused definitions. Then count independent reasons for refusing entry under E3-d, Pre-entry decision and located records. One reason gives one report and exit 0. Several give an exact count in a diagnostic, no record lines and exit 2. With none, apply E3-d's final check (B14) even at zero work. If it rejects, expect no lines and exit 2. Empty output alone proves nothing.
> L15: **Reconstruct each step.** Use E3-b, Charges and timing, E3-c, Identity, continuations and calls, and E3-h, Members of the records. Follow only reached children, in written order. Track each visit, invocation, binding, waiting operation and open analysis. Derive reads, prices, reservations, results and balances. Refusal pays nothing. Number newly formed values from one, even when their contents repeat.
> L27: **Check the ending under E3-e.** When a call to ordered rules runs out of work at its check, expect `rule-selection` with `unreached` immediately. An interruption at the call has no selection line. A stop after Commit keeps the payment. Close still-open analysis subjects innermost first on a stop. If no rule matched, keep the ordered failure arguments and emit no subject cuts.
> L29: Expand repeated values and their accesses at every position in the projection. For a cut or a stop of the schedule, write `[]` for `private_projection_accesses`. Only `linked-exact` adds the selected payment and balances immediately afterward. If that visit never committed, use zero payment and final balances.
> L31: Check E3-d's exact byte spelling, including sorted object keys, array order and one line feed per line. Require one final projection, end of output and exit 0 for a completed run that reached entry. Treat a failed capture as incomplete, even if the last line looks right.
> L33: Keep the bytes received and compare them with the beginning of the expected record. If they match but stop short, E3-e requires evidence of output failure. The run is still incomplete. The runner’s table of exits covers answers only.

INFERENCE: RECORD 18,67–80 sums only; RUN-SHEET 41,45 differentiates same bytes from correctness; manual E3 guide does not assert a complete implemented checker.

## docs/start/COMPILE.md:3,11,13,16–24,28 — T/M
> L3: **What this doesn't show.** The program is built by your own gcc or clang as a trial. For the Windows build, its machine code, its stack and the way it is started must be checked. Here nobody has done that. Equal records speak of one start on one machine. They don't show that the compiler is correct, and nothing is accepted by them.
> L11: **Which compiler?** gcc, if you say nothing; clang with `--cc clang`, a certain version with `--cc clang-18`. Six were tried on the 895 starts of edition 4's test set: gcc 9, 13 and 14, clang 14, 18 and 20, all on Ubuntu 24.04 with an x86-64 processor. Each turned down the same 127 of them (`NOT COMPILED`) and compiled the other 768. Of these, 699 gave the evaluator's record, byte for byte; 66 were refused before the run, by the evaluator too (one of them only for the longer report `linked-exact`); 3 broke off at a limit of the build. None gave another answer. That speaks of these starts, not of yours. With another version, or on another kind of processor, the script says that nobody has tried it, and goes on. A compiler that doesn't report how much stack a function takes, such as tcc, is turned down.
> L13: It writes the C text and the program into the new folder `sum-4`, runs the program beside the evaluator and compares the two [records](RECORD.md) as they are written. It keeps neither. Each side may use up to 4 GB of memory, and the comparison may run for ten minutes.
> L16: |---|---|
> L17: | `SAME` | both ran to an end that the record names, and all bytes are equal. The end can be a result, a failure, a stop because the allowance ran out or because the start orders one, or a refusal before the run |
> L18: | `DIFFERENT` | a byte differs, or one side ended early as if all were well, or only one side refused the document |
> L19: | `BROKEN OFF` | one side gave no answer, for example at a limit of the build. But for a guard, what it wrote agrees so far, and that is all. `no room for more, stack guard`: too many calls were open at once, and how many fit depends on your compiler. Then the last line differs, and the lines before it agree |
> L20: | `CUT OFF` | your `--seconds` are over (600 if you say nothing) |
> L21: | `BOTH REFUSED` | neither ran, so nothing was compared |
> L22: | `NOT COMPILED` | the compiler doesn't take this start. The start may still be right: rules that may not fit are an example |
> L24: Only `SAME` ends with exit code 0.
> L28: Compiling takes one to two seconds. It pays for long runs: a record of 6.5 GB took the evaluator about 150 seconds and the compiled program about 35.

INFERENCE: README 54 same finite counts; 0302 §3 compiled one E3 G28 exact Linux record. 28 reports particular long trial not universal speed; patch to historical.

## docs/start/EDITION-4.md:1,5,7,9,11,13 — T/M
> L1: # What edition 4 is good for
> L5: In Loom every step has a price given by an exact rule: longer numbers cost more. Every run writes a **record**, a file with about one line for each step and what was paid. *Work* pays for effort, *construction* for new values. An *edition* is one set of operations and prices. Edition 3 can add, subtract and compare whole numbers, and its rules can take a labelled value apart for nothing. Edition 4 also has the product, the division with remainder, two shifts, and `and`, `or`, `xor` on binary digits. The old operations keep their prices, so every program for edition 3 runs on edition 4 for the same price.
> L7: Any new program looks good beside a slow old one. So each sentence here stands against the best program for edition 3 that we could write.
> L9: 1. **To multiply two numbers of the same length costs less on edition 4 than with any program for edition 3 that gives the product as one number.** The numbers must have at least 4 binary digits and be longer than every number written in the program, the lengths of its tuples included.
> L11: 3. **To show that a sorting network sorts every input, edition 4 writes a shorter record than our best program for edition 3: 3 times shorter at 8 wires, 11 times at 12.** It pays more work for that.
> L13: The files of parts 1 and 2 also run [in the browser](RUN.md#in-the-browser-on-any-system), which shows the same results and prices but writes no record. To type the commands here you need Linux and the evaluator, the program that runs Loom: [page 1](RUN.md#the-reference-evaluator-on-linux) builds it in the folder `loom-linux` beside `LoomLang`. Type everything in `LoomLang`. Each check takes less than a minute.

INFERENCE: SHEET 19–66 shared tariffs. Product claim is rule-derived within explicitly stated digit and single-natural conditions, not general compiler or clock speed. 39–45 proof argument, 99–105 rival/tradeoff. “Every program” can imply all input/record compatibility; restrict.

## docs/start/EDITION-4.md:39–45,47,73,99–105,110–112 — T (reported)
> L39: **Why no program for edition 3 comes near.** This product has 127 digits. Only an addition can make a number longer than those that are there, and by one digit at most. (`length` gives the number of fields of a tuple, and all tuples get their fields from the text of the program.) So a program that starts with 64 digits, and has no longer number and no tuple of such a length written in it, needs 63 additions, one for each length from 65 to 127. By the [prices of edition 3](SHEET.md#expressions-and-prices), which edition 4 keeps, they cost at least 26216 work together. The product costs what [the page of edition 4](../../compiler/m2/editions/E4/EDITION.md) says for `mul`, and the few steps around it. Add it up yourself: a result of j digits costs at least 4j + 4p, where p is the number of binary digits of 2(j + 2).
> L41: The same sum for other lengths comes out above the price of edition 4 from 4 digits on, and about 6 times above for very long numbers. To double a number, an addition is cheaper than a product: the sentence needs two factors of the same length.
> L43: It also needs a product that is wanted as one number. Edition 3 can keep numbers as chains of digits instead, and then it can be as cheap as edition 4. That leads to the second sentence.
> L45: ## 2. A power
> L47: 6423337 to the power 14089501, modulo 11951133, all numbers of about 24 binary digits. Most of the work of checking that a number is prime goes into such powers.
> L73: A *sorting network* is a fixed plan of comparisons that should put any numbers in order. [Program 18](../../examples/18-sorting-network/README.md) says whether it does so for every input. If not, it gives an input that fails. It needs no *certificate*, that is, no facts found by somebody else that it then checks. Nor does the program for edition 3 below.
> L99: Edition 3 pays less than a third of the work and writes 3 times more lines. Each `and` and `or` of edition 4 acts on all 256 inputs of zeros and ones at once, and these are enough. At 12 wires the difference grows both ways: a tenth of the work, 11 times more lines. If a network doesn't sort, edition 3 often finds that out sooner and wins in both.
> L101: ## Where edition 4 doesn't help
> L103: - **Digit by digit.** If a program must look at every digit anyway, a chain of digits is cheaper, and edition 3 has that. The same holds for a place in a table.
> L104: - **Yes and no.** To join two answers 0 or 1 by `and` costs more than an if-then-else, which is free in both editions.
> L105: - **Less work in general.** Except for sentence 1 we know no proof that edition 3 must pay more. Somebody may find a cheaper program.
> L110: For programs 16, 17 and 18 it has been [proved](../../reference/lean/E4-shelf/README.md), with the proof checker Lean, that a yes is right. For 18 a no is proved right too, and for 19, which counts primes, every answer. What is proved for 20 to 25 stands on their pages. Sentence 1 above has only a proof by hand. This holds if the program is run by the rules of edition 4 as they are written down in Lean; that the evaluator follows them has been tested, not proved.
> L112: The answer 0 in 16 and `truth.0(⟨⟩)` in 17 only reject the certificate. In 18 `truth.0(⟨⟩)` says that the input isn't a network. The programs in `edition-4/` have been tested, not proved.

INFERENCE: Explicit lower-bound assumptions and rival encoding, measured modular/sorting comparisons, no proof of general work advantage. E4 shelf page not supplied for proof rerun.

## docs/start/ENDINGS.md:5,16,20,30,34,64 — T
> L5: A run has four endings, and there are two cases without one. The first column is what the Linux script of [Run it](RUN.md#the-reference-evaluator-on-linux) prints; the page in the browser says the same in words of its own.
> L16: The first four are proper endings: the same start always gives the same one. `No answer:` tells you nothing about the program.
> L20: A price that uses up exactly what is left is still paid. [first.json](first.json) computes 5 + 2 and needs 36 work and 3 construction. Change `grant` in a copy and run it:
> L30: The 3 work are for entering `main` and for the two reads. Nothing is taken for a step that isn't covered, and no later step is tried. If both allowances are too small, the message names work.
> L34: A loop that never ends stops too, because each call costs work. With a very large allowance you may meet `No answer:` first.
> L64: The addition was paid, but the program gave no result. You won't need this for programs of your own. It is there to test what is left behind when a run is cut off.

INFERENCE: SHEET 98–104 defines proper endings; 0705 capture stopped externally; no answer not refutation.

## docs/start/FRACTIONS.md:5,18,61,66–67,72,74 — T (reported)
> L5: Loom has whole numbers from 0 up. But a program can carry a fraction as two of them. [fractions.json](fractions.json) holds nine small definitions that compute with fractions, after the [ten for negative numbers](NEGATIVE.md), which they use. You copy the file and change only its first definition, `main`. It needs [edition 4](SHEET.md#edition-4-seven-more-operations), and says so.
> L18: This is x · x + 1/2 for x = 2/3, so 17/18. **`⟨signed.0(17),18⟩` is 17/18, `⟨signed.1(17),18⟩` is −17/18, 3 is `⟨signed.0(3),1⟩`, and zero is `⟨signed.0(0),1⟩`.** The first number carries the sign, the second is plain and never 0. Every answer is in lowest terms, so two answers are equal exactly if they look the same.
> L61: - **A long sum** can be cheaper if you reduce only at the end: carry numerator and denominator along yourself, then call `fromTwo`.
> L66: - **Never write a denominator 0.** Nothing checks it, and the answers mean nothing. `fromTwo` does check.
> L67: - `2/4` is taken for 1/2 everywhere, but isn't the same value as 1/2: compare with `fracCmp`.
> L72: For each of the nine definitions it is [proved](../../reference/lean/E4-shelf/README.md) with the proof checker Lean that it gives what the table says, for all fractions, in every program that has the nineteen definitions unchanged, wherever they stand in it. The theorems are about the written rules of edition 4; that the evaluator follows them is tested. What a call costs isn't proved.
> L74: `python3 docs/start/fractions_check.py` compares the definitions with Python's fractions on drawn questions, and tries the examples of this page.

INFERENCE: fractions.json contains definitions and fractions_check.py comparator; proof claim explicitly unchanged nineteen definitions and valid fractions; invalid denominator warning preserved.

## docs/start/LONG-LOOPS.md:63,83–84,92,101,103,115,127 — T/M
> L63: - **Trying one input after another.** Put them all into the pool. What isn't used does no harm. Then change only the name in `admissions` between runs.
> L83: - **It never ends.** Ask "is i less than n?", as above, not "is i equal to n?". Some loops begin with i = 1, for example to compare each entry with the one before, at i − 1, which is `["prim", "sub", ["i2", "one"]]`. With the empty list n is 0, so i is never equal to n. The loop then runs on, or ends with none if its answer hangs on an entry that isn't there. Also check that `i` grows in every branch that calls again.
> L84: - **Begin with a small grant.** A loop that never ends then stops with `Stopped: work ran out`. With a very large grant you get `No answer` instead, because the record grows too long.
> L92: **Let nothing wait.** The loop above ends each round with the call: nothing is left to do after it. The loop in [times.json](times.json) is of another kind, `a + times(a, n − 1)`: each addition waits until all later rounds are done. The record, the file that a run writes, has a line for each step, and each line names all additions that wait. So the lines grow longer and longer. For a list of 200 numbers this makes a great difference, though the price is nearly the same:
> L101: **What a round costs** grows with the binary digits of the numbers in it: here the position, the entry and the sum so far. With entries as small as here, the sum of 4 costs about 100 work for each, of 40 about 145, of 200 about 180, of 2000 about 225. With entries of 40 decimal digits, which are about 130 binary ones, it is about 740 and more. So try 10 entries, then 100, before you choose the grant for 10,000.
> L103: **The record** is often longer than the 64 million bytes that the `run` command allows. You then get `No answer`, however large the grant. A line for one step takes some 2,500 bytes in loops like these, so that is after about 25,000 lines, and one round of the loops on this page writes 16 to 21. This command counts the record in place of keeping it:
> L115: It takes a few seconds, and ends a run after 120. [equal-2000.json](loops/equal-2000.json) compares two lists of 2000 entries:
> L127: `truth.1` means yes. A run of a program is a test, not a proof: try the empty list, a list of one entry, and one list for each branch, and say the results before you run it.

INFERENCE: SHEET 19–46 charges calls; ENDINGS 34 distinguishes host stop; loops fixture reports record lengths and rule guidance. 115 timing machine-dependent but beside specific example, retained.

## docs/start/MESSAGES.md:5,13,15 — T
> L5: The messages here are those of the reference evaluator on Linux. The playground checks the same rules in words of its own. This page has the slips that a beginner is likely to make, not every message.
> L13: | `Stopped:` | An allowance ran out: work is `W`, construction is `C`. This is a proper ending, not a mistake. Raise it in `grant` if you want to allow more. If that doesn't help, your loop may never end: check the numbers of the branches in `case_of`, and remember that subtraction stops at 0. |
> L15: | `No answer:` | The run was ended from outside, usually because it took too long or its record grew too large. This says nothing about the program's result. Your loop may never end: check it as for `Stopped:`, or grant less. |

INFERENCE: ENDINGS 16,34 distinguishes logical stop and external cutoff; page scopes Linux messages and does not claim safety.

## docs/start/MODEL.md:3,5,7,92 — T
> L3: *How do I get a language model to write a Loom program for me?*
> L5: Give the model everything below the line, then your task. Save its answer as `my.json` in the folder `LoomLang`, and run it [as on page 1](RUN.md). This page says again what pages [2](WRITE.md) and [6](SHEET.md) say, because the model gets nothing else. If the answer has `a4-pair` in it, it is a program for edition 4, which the browser and the evaluator on Linux both run.
> L7: Test what you get with inputs whose answer you know. A model can get this wrong, and a program that runs isn't yet a right one.
> L92: Before you answer, check: every site is used once; every literal is in the pool; every call has the right number of arguments; the smallest inputs, 0 and `⟨⟩`, end.

INFERENCE: WRITE patterns describe forms; “A model can get this wrong” protects against certainty.

## docs/start/NEGATIVE.md:47,56,62,64 — T (reported)
> L47: The remainder is never negative: −7 = −3 · 3 + 2. Python's `//` and `%` do the same for a divisor above 0.
> L56: - **Don't write minus zero**, `["case", "signed", 2, 1, "zero"]`. The ten definitions never make it. If you do, those that take a signed number take it for 0, but `compare` says that it is less than 0.
> L62: For each of the ten definitions it is [proved](../../reference/lean/E4-shelf/README.md) with the proof checker Lean that it gives what the table says, for numbers of any size, in every program that has these ten definitions unchanged, with their pool entries and the line `declarations`, wherever they stand in it. That minus zero misleads only `compare` is proved too. The theorems are about the written rules of edition 4; that the evaluator follows them has been tested, not proved. What your own `main` does with the ten is yours to check. For the one in the file, Lean has checked that the answer is x² − 10x + 3 for every x.
> L64: `python3 docs/start/signed_check.py` compares the ten definitions with Python's whole numbers on drawn questions, and tries the examples of this page.

INFERENCE: signed.json definitions, signed_check.py checks; stated proof subject to unchanged definitions and pool; canonical zero warning.

## docs/start/PATTERNS.md:5,84,131,141,166 — T (reported)
> L5: Ten small shapes that programs are made of, in the order in which you will want them. Each is a whole file that runs. Open it in the [playground](../../playground/README.md) with **Open a file** and press **Forward**, or run it on Linux from the folder `LoomLang`; [Run it](RUN.md) says how to get there. You need [Write a program](WRITE.md) first: it explains the parts of a file.
> L84: A loop is a definition that calls itself. What changes from round to round is a parameter. The call comes last, so nothing waits for it. `n + sum(n − 1)` gives the same, but there each round waits for all later ones: [what that does to a long loop](LONG-LOOPS.md#when-the-list-is-long).
> L131: Checking one place costs 51 work. The search of pattern 8 costs 269 for the same list, and more the further back the number stands. That is what much of [the shelf](../../examples/README.md) does: somebody else searches, the program checks.
> L141: The first input of each is the one in the file. The second is worth a try.
> L166: The run doesn't check that your input has the right form: give `06-repeat.json` a list, and it answers none.

INFERENCE: Pattern 10 versus 8 finite example at 51 vs 269 work, not general performance. Source fixtures supplied.

## docs/start/PROVE.md:3,36,78,96,107,119–138,159,192,194 — T/M
> L3: *I tried my program on a few inputs. How do I know that every answer is right?*
> L36: The first time this takes about half a minute. It writes [SquareGenerated.lean](prove/SquareGenerated.lean): the program as a Lean term, `program`, and for each definition an equation, here `square_value`. Then it reads your file again with other code, and compares the two programs. Three words for what follows:
> L78: **Read the statement, not only the check mark.** `emptyClaim` in the same file is accepted too, but it takes what it promises as an assumption: it says nothing. And "if a run returns" would hold for a program that never returns. So there is `enough`: on every input some allowance is enough for a run without interruption to return.
> L96: You give sites, parameters or definitions other names, put the definitions in another order, or add new ones. The proof needn't be done again. [again.json](prove/again.json) is `square` under other names, behind a new definition `next`:
> L107: The second word, `Again`, is the name space for the new program. So both have a place in one proof: the old one is `Generated.program`, the new one `Again.program`. [AgainProof.lean](prove/AgainProof.lean) has two steps. First Lean compares the two:
> L119:   exact Square.squareReturnsNat old hold
> L120: ```
> L122: `returns_after` goes the other way, and brings the price along. `Returns P x v p` says: on the input x the program P returns v with every allowance that covers p, pays exactly p, and with any other is stopped; no interruption is planned.
> L124: ```lean
> L125: theorem againPrice (n : Nat) : Returns Again.program (.nat n) (.nat (n*n)) (Square.price n) :=
> L126:   returns_after same (Square.exactPrice n)
> L127: ```
> L129: Both are in [Renamed.lean](../../reference/lean/E3/LoomE3/Renamed.lean). For a proof of your own, compile the old one first, so that the new one can import it: `lean -o .check/NameProof.olean NameProof.lean`, where `Name` stands for yours.
> L131: - **Not covered:** another number, another operation, another order of arguments, of rules or of the branches in a `case_of`. That is another program.
> L132: - **A choice of your own with a new name** is covered too, by `run_before_choice`; the input and the answer change with it. An example is program 11 in [Carried.lean](../../reference/lean/E3-shelf/checks/Carried.lean).
> L133: - **Run the new file once.** The theorem speaks of runs. A new definition can break a rule for files, and so can a choice that gets another number of cases with its new name. Then nothing runs.
> L135: ## What this doesn't say
> L137: - **Nothing about a compiled program or a machine.** The theorem is about the rules of edition 3 of Loom, as [../../reference/lean/E3](../../reference/lean/E3/README.md) writes them in Lean. That this text says what the edition says is compared, not proved. Nor is anything proved about the evaluator, or about a machine that runs out of memory.
> L138: - Nothing about a run that doesn't return: stopped because the allowance ran out, broken off from outside, or never begun because the file has an error ([how a run can end](ENDINGS.md)).
> L159: For 15 and 6 it goes through (9, 6), (3, 6) and (3, 3), and gives 3. Now prove it for every pair of numbers a and b: **if a run returns a value, that is a number g which divides a and b, and every number that divides both divides g.** For a = b = 0 that is g = 0, since every number divides 0. In Lean:
> L192: One solution is [EuclidProof.lean](prove/solutions/EuclidProof.lean), with some 30 lines of proof. `lean solutions/EuclidProof.lean` checks it after `prepare.py`. Yours is right if Lean accepts it, the statement is the one above, and `#print axioms` names none but the three usual ones. The statement says nothing about a run that is stopped; that enough allowance exists is the theorem `enough` there.
> L194: Larger proofs of this kind: [programs of the shelf](../../reference/lean/E3-shelf/README.md). `python3 docs/start/prove/check_page.py`, in the folder `LoomLang`, runs the commands of this page and compares what they print, the Lean lines, the names and the links; it can't check the sentences.

INFERENCE: AgainProof.lean establishes explicit Alike witness; not all changes preserve semantics or admission. 135–138 scopes theorem; no machine code proof. Timing reported, not repeated.

## docs/start/PROVED.md:5,9,11,41,57,59,76,78,82–89,93 — T (reported)
> L5: [Program 01](../../examples/01-add-and-budget/README.md) of the shelf adds 2 to its input. You can try it on 3 and see 5. But you can't try all numbers, and somebody may hand it a list instead of a number. A proof covers all of them at once. It is about the written rules of Loom, by which the program runs, not about the software on your computer; [what you still have to believe](#what-you-still-have-to-believe) says more. This page shows the whole thing for program 01: a sentence, the statement, the proof, and what the computer that checked it said. You need no mathematics beyond x + 2, and you needn't be able to read the proof.
> L9: **Whatever you give it: a number n comes back as n + 2, and for anything else the answer is `none`, provided that you allow the run enough. If you allow it too little, it stops and says so. By the rules of Loom it never gives a wrong number.**
> L11: A *number* here is 0, 1, 2 and so on. Loom has no others: −5 or 2.5 can't be handed in at all. "Anything else" is a list, for example. `none` is an answer like any other, not a failure: Loom's way to say "there is no number here".
> L41: `(x : Value)` means: for every input x. `program` is program 01, step by step; another check, `checks/check.py` in the folder `reference/lean/E3-shelf`, compares it with the program's file. `Returns` is one word for two promises:
> L57: The first line puts the run together from its steps: read the input, read the 2, add. Each step has a rule that was proved before, once for all programs. Then two cases: x is a number, or it is something else. In each, what came out of the first line is what was claimed.
> L59: You need not be able to follow these lines. If they didn't prove the claim, Lean would refuse them. Somebody who wants to cheat could write commands around them that hide a gap. Against that there is `checks/check.py`, the check of the whole folder: it hands every proof once more to Lean's kernel, the small part of Lean that decides whether a proof holds. **It vouches only for files that somebody has read:** building a Lean file runs code in it, on your computer, and that code could tamper with the check too. So don't build a stranger's file that nobody has read. [Its page](../../reference/lean/E3-shelf/README.md) says how to run it.
> L76: `lake build` checks the proof in First.lean; if a step were wrong, it would end in an error. That the program in it is that of the program's file, these commands don't look at: `checks/check.py` does. The last command asks two things. What was claimed? That is the first line, the same as above. And what does the proof take for granted? These three names are basic rules of mathematics that come with Lean, and most proofs in Lean use them. Any other name there is a reason to ask. `sorryAx` means that somebody left a gap in the proof.
> L78: Now change the program in First.lean so that it adds 3, and leave the claim as it is. The proof no longer passes, and no other proof would: for the input 0 the program gives 3, and the claim says 2. If you change `answer` and `price` too, you can prove the new claim, but then it is about another program, and the comparison with the program's file fails.
> L82: - **That the statement says what you want.** Lean checks the proof, not whether the claim is worth having. So read the statement; that is why it stands above in full.
> L83: - **That the rules are written down rightly.** The proof is about the rules of Loom's edition 3, the version for which this program is written, as [a text in Lean](../../reference/lean/E3/README.md) states them. That text is compared with the program that really runs Loom, on many examples. That isn't a proof.
> L84: - **That the program proved is the program in the file.** `checks/check.py` compares the two; that comparison is itself software.
> L85: - **That Lean and your computer work.**
> L87: The claim says nothing about how many seconds a run takes, how much memory it needs or how long its record gets. And it is about runs that are left alone: if somebody interrupts a run from outside, no answer comes back.
> L89: There is a newer version, edition 4. For it the same is proved of this program: the same answers at the same prices ([its proofs](../../reference/lean/E4-shelf/README.md)).
> L93: The other small programs, 02 to 05, are proved in the same way. For nine larger ones less is proved. Most of these check a claim, such as "this number is prime", and answer yes or no; for all of them but one, 11, it is proved what a yes tells you: [what is proved](../../reference/lean/E3-shelf/README.md). To prove a program of your own: [Prove a program](PROVE.md).

INFERENCE: Statement concerns modeled values; caveats 80–87 distinguish proof, encoding comparison, evaluator and reality. Retain actual proof claim, not unqualified runtime correctness.

## docs/start/RECORD.md:5,18,43,53,55,65,69–80 — T/F/M
> L5: The reference evaluator writes a **record** of each run: one line for each priced step, also for one that could not be paid, then one line for the ending. A `let`, a `case_of` or a choice among rules adds lines without a price; the table below leaves them out, so its line numbers can have gaps. It is meant for programs, so the lines are long. After you have run [first.json](first.json) on Linux as in [Run it](RUN.md), this prints the record as a table:
> L18: The sums agree. Not checked: the prices, the result, and which program ran.
> L43: Work and construction say how much a run did in all. How much it held at one time, [alive.py](alive.py) works out from the start and its record:
> L53: Below that it names the four parts: digits and list places still held, unfinished calls, names that waiting calls keep, and what the step asks for. It is a count, not bytes, and the input is free. No edition limits it yet, and the rules of counting are a draft; `--help` shows the open choices. `--svg FILE` draws it. The [playground](../../playground/README.md) shows the same numbers step by step.
> L55: Keep the start for this too. Two programs can write the same record, byte for byte, and hold different amounts, because no line says where a `let` ends: [round.json](alive/round.json) and [waits.json](alive/waits.json) reach 3 and 99. (Both would never end; their allowance of 100 work stops them. With more, the second reaches more.)
> L65: The addition costs 33 work, and 32 was left. Nothing was paid and no value was made. In the record, line 4 says how much was missing: `"deficits":[1,0]`. The second number, or the second part of `requested`, can be `null`: when the work isn't covered, the evaluator doesn't always go on to find the construction price.
> L69: `read_record.py` checks sums: each step starts from what the last one left, what was paid is what is missing, and it is the price that the line names. The last line must be there. Try it: copy the record, change `"event_debit":[33,3]` in line 4 to `[32,3]`, and run the script on your copy.
> L71: You can check more by hand. The [price list](SHEET.md#expressions-and-prices) gives the price of every step: 5 has three binary digits and 2 has two, so the addition costs 33 work, and 3 construction because 7 has three.
> L73: What agreement of the sums doesn't show:
> L75: - that each price is the right one, that no step is missing just before the end, or that 7 is the right answer; the script doesn't look;
> L76: - that the names of steps, sites and values are right, or anything in the lines that the table leaves out;
> L77: - which program ran: the record has the labels from the start, not the program, so keep the start with it, best with a [run sheet](RUN-SHEET.md) to record the observed file fingerprints;
> L78: - that the run took place at all: somebody could write a record by hand.
> L80: If you have the start, you can run it again and compare: the same start gives the same record, byte for byte. That shows that nobody changed the record, but you still have to trust the evaluator. A program that checks a whole record against its start, without running it again, is not in this repository yet.

INFERENCE: Especially false unconditional “That shows that nobody changed the record” since replay byte agreement is not provenance (own bullet says somebody could write record by hand; RUN-SHEET 45). Change. Alive draft and no edition limit retained.

## docs/start/RUN-SHEET.md:5,19,21,30,36–47 — T/F/M
> L5: The lines of a [record](RECORD.md) don't say. Two starts with different programs can even give the same lines. So a **run record** is a folder with the lines, `record.jsonl`, the start, `start.json`, and the **run sheet**, `run.json`. The sheet has the fingerprint (SHA-256) of the start, record and diagnostics, and of the program file observed before and after the run, and how the run ended. Beside them, `stderr.txt` has what the program said, if anything.
> L19: Two more lines give the fingerprints of the `program` and of the `sheet`. Name a folder that isn't there yet, in a place where nobody else writes. The folder above it must be there already. Yours is made after the run. For the record of the observer `linked-exact`, which says more, write that word at the end of the command (not when you check: the sheet knows it). On Windows, write `py -3` for `python3`, and name your `evaluator.exe`.
> L21: If you send somebody the folder, send the fingerprint of the sheet by another way. If they check the folder and see the same one, none of its four files was changed since.
> L30: The first only compares what is in the folder. The second also runs the start again, with your own program, compares every output byte, the exit, whether it was stopped and how far the input file position moved, and says whether your program file has the fingerprint named in the sheet. If the second run agrees, the check says `It gives the same bytes.`, also when your program file is another one; then it says `ANOTHER program` too. The line `program` always gives the fingerprint in the sheet, not that of your file. A run that is `unfinished` isn't run again. For a folder from somebody else, use the second command: the first also passes a record that was changed together with its sheet.
> L36: | `finished` | 0 | The input file position reached the end and the program ended without a complaint. That isn't always a result: the last line has exactly one of `result`, `stop` (an allowance ran out, or the start itself asked for a stop) or `failure` ([no rule fits](ENDINGS.md#no-rule-fits)). Older starts that name a `reading` end in a line `check-reader` instead. |
> L37: | `refused` | 2 | The program gave no lines, or only a report, and says why. Usually the start breaks a rule. Read the reason: running out of memory or disk can look like this too. |
> L38: | `unfinished` | 3 | It broke off, was stopped by the polling limits (60 seconds or 64,000,000 bytes on either output), or left lines that can't be a whole run of this start. That says nothing about the result. |
> L39: | `No:` | 1 | No sheet could be made or found, or something doesn't fit: a folder that is there already, a changed file, or a second run with different bytes or input position. A failed save can leave a partial folder; do not reuse it. |
> L41: **What a check without a `No:` means.** The files are the ones the sheet names, and by the sheet the run ended as it says. After `It gives the same bytes.`: your program gives these very lines for this start.
> L43: **What `No: the new run differs` means.** Your program didn't do the same with this start; the line names what differs. The record was changed or isn't whole, or one of the two runs met trouble, such as too little memory. If the check also said `ANOTHER program`, the two programs may also simply not be alike.
> L45: **What a check without a `No:` doesn't mean.** That the result or any line is right. Without a second run, a line that pays nothing can be missing or stand twice, any number of the last paid steps can be missing, the lines can come from another start with the same names, or the run may never have taken place: anybody can write a sheet. It doesn't cover libraries, or other programs that the program starts. A program can jump to the end of the input file without reading it; this tool cannot tell. A program that lies, or a file exchanged during the run and put back before its end, isn't noticed either: the tool finds mishaps, not deceit.
> L47: It works for the start documents of every edition, and for any program that is called like the reference evaluator (`program-stdin`). The evaluator's older test inputs that are called in another way (graphs, admissions, certificates), scripts and compiled Loom programs can't have a sheet yet.

INFERENCE: 21 temporal “none...was changed since” proves only final fingerprint equality, not history; 45 already explicitly denies provenance. Scope tool and remove future implication.

## docs/start/RUN.md:5,10,13,17,28,48,54,56,58,68,70,72,74 — T/M
> L5: There are two ways. The first takes a minute and needs only a browser. The second builds the reference evaluator, which decides together with the edition's rules what a program means. It needs Linux.
> L10: 2. Open the file `playground/index.html` in a browser. It works from your disk and asks nothing of the network.
> L13: You see x + 2 computed for x = 5. Each step takes its price from two allowances: **work** pays for effort, **construction** pays for new values. Then choose example 3, the same program with less work. It stops before the addition, and says so.
> L17: The playground is an outside contribution and a second evaluator, for looking and learning. It runs edition 3 and [edition 4](SHEET.md#edition-4-seven-more-operations), and names the edition of each file; examples 18 and 19 are of edition 4. If it says "Not finished", the page met a limit of its own: no allowance ran out, and the evaluator on Linux may get further. It shows the steps but doesn't write [records](RECORD.md). If the two disagree, check the edition's rules and report the difference.
> L28: If none of them is there yet, this downloads about 250 MB. Run `ocamlopt -version` and check for 4.14 or later before building. If you get 4.13, you're outside the versions covered by these instructions.
> L48: This isn't the authors' own build, which needs their exact Windows tools ([evaluator's README](../../reference/ocaml/README.md)). You can check that it writes the same records, byte for byte, on the 13 sets of test runs in this repository:
> L54: Expect 13 lines that end in `PASS`. Each gives the name of a set, its number of runs (936 in all), the size and fingerprint (SHA-256) of the records, and the time. Ten of the runs must be refused, and the script checks that they are. It takes a few seconds.
> L56: Tried on Ubuntu 24.04 only, from an empty system. On Windows and macOS, use the browser. On Windows the script can't start. For macOS it was only read, never run: `brew install git python ocaml` should bring the tools, but macOS may refuse the memory limit that the script sets.
> L58: ## A program worth running
> L68: Somebody says no, and gives you the numbers 1, −2, 1. Multiply the equations by them and add. Each unknown disappears on the left, and the right side is 1 − 2 + 2 = 1. A solution would make 0 equal to 1, so there is none. Any other number than 0 on the right would do as well. The three numbers are a *certificate*. You can find such numbers by elimination whenever a system has no solution. To check them takes only a few products and sums, and you needn't trust whoever found them.
> L70: [no-solution.json](no-solution.json) holds these equations, the certificate and a Loom program that does the check. Run it either way. In the browser, press **To the end**. The answer is `contradiction.0(⟨⟩)`: the certificate is right, so there is no solution. It costs 6682 work and 455 construction.
> L72: Now find the line `"multipliers"` in the file, change the last `"+1"` to `"+2"`, and run it again. The answer is `truth.0(⟨⟩)`, which means *false*: the certificate is rejected. That says nothing about the equations, which still have no solution. The program has been tested, not proved.
> L74: [Program 24 of the shelf](../../examples/24-linear-inequalities/README.md) answers the same question in edition 4, for inequalities too. There it is easier to ask about your own equations: you type them as rows of numbers, a script finds the certificate, and it is proved that the program's yes is right, by the written rules.

INFERENCE: 0302 §2 real Linux tests at older pin 904 runs, page reports current936 not rerun. Browser “one minute” and suite timing variable; proof checking independent of finder not of evaluator. 72 explicit tested/not proved.

## docs/start/SHEET.md:3,5,19–46,48–66,98–104 — T
> L3: *Which expressions are there, and what do they cost?*
> L5: A sheet to look things up in. An **edition** is one fixed set of rules and prices. Editions 3 and 4 are frozen: any change to their rules or prices makes a new edition. All of this sheet holds for both, but for [one section on edition 4](#edition-4-seven-more-operations). The rules stand in full on the editions' own pages, [3](../../compiler/m2/editions/E3/EDITION.md) and [4](../../compiler/m2/editions/E4/EDITION.md), which are written for implementers. If this sheet differs from them, the sheet is wrong.
> L19: ## Expressions and prices
> L21: Capitals stand for names of sites. A price is work / construction, on top of the prices of the parts, which are paid first.
> L23: | Expression | Gives | Price |
> L24: |---|---|---|
> L25: | *(entering the program)* | | 1 / 0 |
> L26: | `["local", "d.x"]` | the value of a name | 1 / 0 |
> L27: | `["literal", "five"]` | a pool entry | 1 / 0 |
> L28: | `["let", A, B]` | B, in which this site's name stands for A | 0 / 0 |
> L29: | `["call", "d", [A, …]]` | a definition with its arguments, at least one | 1 / 0 |
> L30: | `["tuple", [A, …]]` | a tuple | s + j + 1 / j + 1 |
> L31: | `["length", T]` | how many fields | 1 + bits(j) / bits(j) |
> L32: | `["get", T, I]` | field I, from 0 | 2 + bits(i) / 0 |
> L33: | `["case", "option", 1, A]` | a case (without the count that the pool has) | h(A) + 2 / 2 |
> L34: | `["case_of", S, "option", [[1, B]], E]` | B if S is `option.1`, E if it is another case of `option`, otherwise none | 0 / 0 |
> L35: | `["prim", "add", [A, B]]` | the sum | a + b + 3(m + 1) + 4p / bits of the result |
> L36: | `["prim", "sub", [A, B]]` | the difference, or 0 if B is larger | 2a + b + 2(m + 1) + 4p / bits of the result |
> L37: | `["prim", "compare", [A, B]]` | `order.0` less, `order.1` equal, `order.2` greater | a + b + 4 + 4p, and 2m more if both have the same number of bits / 2 |
> L39: - **bits(n)** is the number of binary digits; bits(0) = 1.
> L40: - **a, b** are the bits of the two numbers, not the numbers. a belongs to the first operand. m is the larger of a and b, and p = bits(2(a + b + 2)).
> L41: - **h** is the bits of a number, and 1 for a tuple or a case. **j** is the number of fields, **s** the sum of their h. **i** is the position that `get` is given.
> L42: - **`case_of`** has no price of its own: you pay for the subject S and for the one branch that is chosen.
> L43: - **A call** costs 1 on top of its arguments. Entering the called definition isn't charged again.
> L44: - **None instead of an answer** has its own price and costs no construction: add, sub or compare with something that is no number, and get with a wrong position or kind, h + h + 1; length of something that is no tuple, h + 1.
> L46: Example, 5 + 2: a = 3, b = 2, m = 3, p = bits(14) = 4. Work 3 + 2 + 12 + 16 = 33. The result 7 has three bits, so construction is 3. The tuple `⟨3,2⟩`: s = 2 + 2 and j = 2, so 7 work and 3 construction. To compare 5 with 6: a = b = m = 3 and p = bits(16) = 5, so 3 + 3 + 4 + 20 + 6 = 36 work, and 2 construction.
> L48: ## Edition 4: seven more operations
> L50: Write `a4-pair` in place of `a3b-pair` as `profile`, under `descriptors` in `context`. Nothing else in the file changes, and nothing above gets another price. [The browser and the evaluator on Linux](RUN.md) both run it.
> L52: | Expression | Gives | Price |
> L53: |---|---|---|
> L54: | `["prim", "mul", [A, B]]` | the product | ab + 5(a + b) + 8p / bits of the result |
> L55: | `["prim", "divmod", [A, B]]` | the tuple ⟨quotient, remainder⟩ | 3a + 4b + 10 + (a − b + 1)(b + 3) + 8p / 3 + bits of the two results |
> L56: | the same, if B has more bits than A | ⟨0, A⟩ | 3a + b + 8 + 8p / a + 4 |
> L57: | the same, if B is 0 | ⟨0, A⟩ | a + b + 4 / 3 |
> L58: | `["prim", "shl", [A, B]]` | A · 2^B: B zeros at the low end | a + 2b + 2r + 4·bits(2(r + 2)) / a + B, with r = a + 2^b − 1 |
> L59: | the same, if A is 0 | 0 | b + 15 / 1 |
> L60: | `["prim", "shr", [A, B]]` | A without its B lowest digits | a + 2b + 2r + 4·bits(2(a + 2)) / a − B, at least 1, with r = a − 2^(b−1), at least 1 (for B below 2: r = a) |
> L61: | the same, if b is more than bits(a) | 0 | a + b + 2 + 4·bits(2(a + 2)) / 1 |
> L62: | `["prim", "and", [A, B]]` | the digits that are 1 in both | a + b + 2k + 4p + 1 / bits of the result, k being the smaller of a and b |
> L63: | `["prim", "or", [A, B]]`, `"xor"` | the digits that are 1 in at least one; in just one | a + b + 2m + 4p + 1 / bits of the result |
> L65: a, b, m and p are those of the table before. Take the two results of `divmod` with `get`, at 0 and at 1; the `divmod` may stand in the `get` itself. A tuple or a case as operand gives none, for h + h + 1. Examples: 6 · 7 costs 79 / 6, and 17 by 5 gives `⟨3,2⟩` for 95 / 7. More of them: [what edition 4 adds](../../compiler/m2/editions/E4/WORDS.md).
> L98: ## How a run ends
> L100: - **A result.**
> L101: - **Stopped.** An allowance doesn't cover the next step. A price that uses up exactly what is left is still paid. Nothing is paid for the step that isn't covered. If both fall short, work is named.
> L102: - **No rule fits.** The call was paid.
> L104: A start that breaks a rule is refused before the run and pays nothing: [what the messages say](MESSAGES.md). Examples of each: [how a run can end](ENDINGS.md).

INFERENCE: Frozen editions, exact rule tariff distinction, proper stop not runtime guarantee.

## docs/start/WRITE.md:5,49,110,121,123,127 — T/M
> L5: Loom has no written syntax yet. A program is written as JSON, in a file called a **start**: the program, its input and the two allowances. You can run a start [in the browser or on Linux](RUN.md).
> L49: For a program of your own take edition 4: it has a product, a division with remainder, shifts and operations on binary digits. The files of this page are written for edition 3, which can add, subtract and compare, but not multiply; what they show holds in both. To go over, change `profile`, under `descriptors` in `context`, from `a3b-pair` to `a4-pair`: [the seven operations](SHEET.md#edition-4-seven-more-operations). Loops are the same in both. [times.json](times.json) multiplies by adding again and again. In words:
> L110: [Ten patterns to copy](PATTERNS.md) show the shapes you will need: several inputs, a value used twice, a loop, a walk through a list, a clear yes or no.
> L121: You have whole numbers from 0 up, of any size, ordered groups of values (tuples) and labelled values (cases). Subtraction stops at 0: 3 − 5 is 0. There are no texts, input during a run or imports. Negative numbers and fractions aren't built in, but small definitions that you copy compute with them: [ten](NEGATIVE.md), and [nine more](FRACTIONS.md) for fractions.
> L123: If your program checks something, mind values of the wrong kind: an operation on them gives none, `option.0(⟨⟩)`, which is no clear no. Hand the answer to a definition by [rules](SHEET.md#choosing) that passes on your yes and turns everything else into no.
> L127: When you want to know that every returned answer is right, [prove your program](PROVE.md).

INFERENCE: JSON and E4 operations, no separate textual parser; remove “yet”. PROVE 135–138 conditional returned result (already expressed in 127).

## docs/start/YOUR-OWN.md:3,5,50,70–72,78,85,89 — T
> L3: *I have a problem and a solution, perhaps from another program. Is the solution right?*
> L5: A Loom program can check a **certificate**: a few numbers from which the claim follows. It doesn't search. This page does it for one question, **is this the cheapest walk from one point to another?**, with program [09-shortest-walk](../../examples/09-shortest-walk/README.md) of the shelf. You need the evaluator from [page 1](RUN.md#the-reference-evaluator-on-linux). Type everything in the folder `LoomLang`.
> L50: **The checker sees only this file.** It can't know what you meant. A road that you forgot, typed one way only or gave a wrong cost still gets its `shown`, for the wrong map. So before you run it:
> L70: | `shown` | In the file as you wrote it, no walk from `s` to `t` costs less than `distance`, and one costs just that, if the checker is right and the evaluator ran it correctly. That the program is right is [proved](../../reference/lean/E3-shelf/README.md) by the written rules; that `run.py` and the evaluator follow them is tested, not proved. |
> L71: | `not shown` | These numbers don't show the claim, and the program doesn't say which of them is at fault. The claim may still be true. |
> L72: | `nothing shown` | The run gave no answer, or the numbers show another distance than you claimed. |
> L78: **How large?** From about 60 edges on, the line says `No answer: stdout-cap`: the record grew too long to keep. Then count it instead:
> L85: For your own `my-walk.json` the second name ends with `-my-walk.start.json`. Take a new folder in place of `my-start` each time. This prints the result without `shown`. `shortest.0(⟨a,b⟩)` says that the cheapest walk costs a − b: compare that with your claim. (b is 0 unless the cost is negative.) `stream-loop.py` ends a run after 120 seconds. In our trial a map of 60 points and 539 edges took 16.
> L89: Programs 08 to 13, 16, 17, 21 and 23 to 25 of [the shelf](../../examples/README.md) take other certificates in the same way: the page of each says what its numbers mean, and its `input-1.json` is a file to copy. For a problem that has no checker yet, [write one](WRITE.md). A good checker says no to everything that isn't a right certificate, also to a list that is too short or names a place twice.

INFERENCE: Explicit typed file meaning and correctness assumptions, no search, finite limit; last defines desired checker behavior, not a promise of another shipped checker.

