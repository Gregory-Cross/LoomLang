# Loom

Loom is a small, unfinished language for exact computations. You give a run an allowance, and it pays for each operation from it. The prices stand in a fixed list; some steps are free, such as choosing between branches and naming a value. The run stops when what is left doesn't cover the next price. It leaves a record of what was done and what it cost. The aim is that others can check a run from its record; today you can check part of it.

Why prices? Under the rules, every run ends. Only calls can keep it going indefinitely, and each costs at least one unit of a finite work allowance. A run's cost follows from fixed rules, not from the speed of a computer, so it is the same on every one. And whoever gets a result also gets a list of what was done for it.

It is a research project, not a tool for daily work. Neither the evaluator nor the compiler has been proved correct, and the project hasn't passed its own final checks. ⟦!1⟧Edition 3, one fixed set of rules and prices, is [frozen](compiler/m2/editions/E3/FREEZE.md): any change to its rules or prices makes a new edition. ⟦/⟧⟦1⟧An *edition* is one fixed set of rules and prices. [Edition 3](compiler/m2/editions/E3/FREEZE.md) and [edition 4](compiler/m2/editions/E4/FREEZE.md) are frozen: any change to their rules or prices makes a new edition. Edition 4 is edition 3 with seven more operations, among them a product and a division; what was there before keeps its price. ⟦/⟧Everything outside a frozen edition may still change.

## Run something now

Download this repository (**Code**, then **Download ZIP**) or clone it, and open `playground/index.html` in a browser. There is nothing to install. ⟦!1⟧It runs **edition 3**, the newest set of rules. ⟦/⟧⟦1&!2⟧It runs **edition 3**. **Begin with that one:** the browser and the Linux evaluator both run it, and all its expressions and prices stay the same in edition 4. When a program of yours needs a product or a division, [one word in its file](docs/start/SHEET.md#edition-4-seven-more-operations) asks for edition 4, which needs the Linux evaluator. ⟦/⟧⟦2⟧It runs both editions, and so does the evaluator on Linux. **Begin with edition 4** for programs of your own: it has all of edition 3 at the same prices, and a product and a division besides. [One word in the file](docs/start/SHEET.md#edition-4-seven-more-operations) chooses it. Most examples here were written for edition 3; they give and cost the same in edition 4. ⟦/⟧Choose the example "2. Adding two numbers" and press **Forward**.

You see this program compute x + 2, one priced step at a time. The example sets x to 5 and `two` to 2:

```json
"sum":   ["prim", "add", ["left", "right"]],
"left":  ["local", "main.x"],
"right": ["literal", "two"]
```

The result is 7. It costs 36 units of **work** (effort) and 3 of **construction** (what is newly built: here the three binary digits of 7). Of the work, 33 is for the addition, by a rule about the number of binary digits, and 1 each for entering the program, reading x and reading the 2. With 35 units of work allowed, the run stops before the addition and says why. That is a proper ending, not a crash.

⟦!2⟧The browser shows the steps. ⟦/⟧⟦2⟧The browser shows the steps, and under **Alive** how much the run holds at each of them: a count that costs nothing and that no edition limits yet. ⟦/⟧The reference evaluator, which you can build on Linux, also writes them down as a [record](docs/start/RECORD.md).

A more useful program [checks a claim about equations](docs/start/RUN.md#a-program-worth-running). Somebody says that three equations have no solution and gives three numbers as evidence. The program checks the evidence, and you needn't trust whoever found it.⟦9⟧

**You have a solution already?** [Check a solution of your own](docs/start/YOUR-OWN.md): for a cheapest walk, one small file and one command.⟦/⟧

## Read on

⟦!6⟧Eight short pages, in this order:⟦/⟧⟦6⟧Nine short pages, in this order:⟦/⟧

1. [Run it](docs/start/RUN.md): in the browser, or with the reference evaluator on Linux. It ends with a program that checks a claim about equations.
2. ⟦!1⟧[Write a program](docs/start/WRITE.md) of your own.⟦/⟧⟦1&!5⟧[Write a program](docs/start/WRITE.md) of your own, and [a long loop](docs/start/LONG-LOOPS.md).⟦/⟧⟦5⟧[Write a program](docs/start/WRITE.md) of your own, with [ten patterns to copy](docs/start/PATTERNS.md), from a choice to a search, and [a long loop](docs/start/LONG-LOOPS.md). It needs numbers below 0? [Ten definitions to copy](docs/start/NEGATIVE.md) compute with them, and [nine more](docs/start/FRACTIONS.md) with fractions.⟦/⟧
3. [Read a record](docs/start/RECORD.md): what a run leaves behind, and what you can check in it.
4. [What the messages say](docs/start/MESSAGES.md), when a program is refused or stops.
5. [How a run can end](docs/start/ENDINGS.md): with a result, with a stop, and in rarer ways, with examples.
6. ⟦!1⟧[Edition 3 on one page](docs/start/SHEET.md): all expressions and prices, to look things up in.⟦/⟧⟦1⟧[Everything on one page](docs/start/SHEET.md): all expressions and prices of editions 3 and 4, to look things up in.⟦/⟧
7. ⟦!1⟧[A shelf of small programs](examples/README.md): 14 of them, from an addition to a certificate that a number is prime, each with its answers and prices.⟦/⟧⟦1⟧[A shelf of small programs](examples/README.md), from an addition to a certificate that a number is prime, each with its answers and prices.⟦/⟧
8. [A page for a language model](docs/start/MODEL.md): give it to a model, and let it write the program.⟦6⟧
9. [Prove a program](docs/start/PROVE.md), if you know a little of the proof checker Lean: for every input, not only for those you tried. At its end an exercise, the greatest common divisor.⟦/⟧

## Who made it

Loom is the work of one person, Gregory Cross, directing AI agents. No human wrote this version's code or its specification. It has gone through several iterations: the earlier ones took about a year, and this one, a clean-slate redesign run by a team of agents (Claude Code coordinating OpenAI Codex agents), took about ten weeks. This repository is published so the ideas and the work can be read, reused or continued. See [How Loom was built](docs/about/HOW-IT-WAS-BUILT.md) for the process, including what did not work.

Apart from the two folders named below, the folders [playground](playground/README.md), [examples](examples/README.md) and [contrib](contrib/evaluator-rust/REPORT.md) are the exceptions: they are outside contributions, and the paragraph above does not speak for them. Two tools are described separately here. [contrib/record-diff](contrib/record-diff/README.md) finds the first difference between two records. [contrib/second-set](contrib/second-set/README.md) gives more tests for evaluators.

## What works today

| Part | State |
|---|---|
| Reference evaluator ([reference/ocaml](reference/ocaml/README.md)) | Runs. It and the rules of the edition decide what a program means; where they differ, that is a fault to report. It has whole numbers from 0, groups of values (tuples), labelled values (cases), and functions that can call themselves. ⟦!1⟧Edition 3 has no multiplication, no fractions and no text. ⟦/⟧⟦1⟧Edition 4 adds products, divisions, shifts and operations on binary digits. There are no fractions and no text. ⟦/⟧An early version was reviewed by other AI agents of the team. That review doesn't cover what was added since, which has [its authors' tests](reference/ocaml/README.md#receipt-and-standing) and agrees with the playground on the runs that were compared. |
| Compiler ([compiler](compiler/m2/OPEN-ITEM.md)) | Turns some small programs into Windows programs, whose runs are compared with the evaluator. Unfinished: the linked list of open items includes runs that still differ. ⟦!7⟧It can't be built from a clone of this repository. ⟦/⟧⟦7⟧The Windows build can't be made from a clone of this repository. **On Linux, as a trial with ordinary GCC,** eight programs of edition 4 were compiled and run on 60 starts. Each run wrote exactly the record that the reference evaluator writes, byte for byte (our own trial; the list of its starts is not in this repository). A certificate for a 200-digit prime was checked in under a second; the evaluator takes about a minute. With small numbers the compiled programs were only three to four times as fast, and compiling takes a second first. This is a test and no proof. A program with a definition by rules that may fit no rule can't be compiled yet, such as [07](examples/07-exact-difference/README.md) and [14](examples/14-changing-table/README.md) of the shelf, and the trial build has room for a limited number of calls open at once, between 64 and some thousands in our trials, and breaks off beyond it. [a4_real.py](compiler/m2/development/a4_real.py) compiles three of the eight programs again and compares their records. ⟦/⟧|
| Playground ([playground](playground/README.md)), by SpysyWeeb on GitHub⟦!2⟧ | A page that steps through runs of edition 3 in the browser. ⟦/⟧⟦2⟧ | A page that steps through runs of editions 3 and 4 in the browser. ⟦/⟧It is a second evaluator, for looking and learning: the edition's pages and the reference evaluator decide. |
| Written syntax | None yet. Programs are JSON files. The code samples in the design documents are invented and have never run. |
⟦!1⟧| Specification ([docs/spec](docs/spec/README.md)) and [edition 3](compiler/m2/editions/E3/EDITION.md) | Edition 3 is [frozen](compiler/m2/editions/E3/FREEZE.md) since 2026-12-23. ⟦/⟧⟦1⟧| Specification ([docs/spec](docs/spec/README.md)), [edition 3](compiler/m2/editions/E3/EDITION.md) and [edition 4](compiler/m2/editions/E4/EDITION.md) | The two editions are frozen ([3](compiler/m2/editions/E3/FREEZE.md), [4](compiler/m2/editions/E4/FREEZE.md)). ⟦/⟧The rest are drafts. |
| Proofs | "Nothing is proved in Loom" ([DESIGN.md](docs/design/DESIGN.md), §14). The two main theorems are still owed. ⟦!1⟧A second text of edition 3, written in Lean, comes with proofs about that text ([reference/lean/E3](reference/lean/E3/README.md)). For two example programs, a checker of shortest routes and a checker of least solutions of x² − d·y² = 1, it is proved that whenever a run on an input of the documented form ends in yes, the claim is true, by the rules as that Lean text states them ([reference/lean/E3-shelf](reference/lean/E3-shelf/README.md)). The proofs say nothing about the code of the evaluator or the compiler. ⟦/⟧⟦1⟧A second text of each edition, written in Lean, comes with proofs about that text ([edition 3](reference/lean/E3/README.md), [edition 4](reference/lean/E4/README.md)). Further proofs say, for every input, what the answers of most programs on [the shelf](examples/README.md) mean by those rules ([edition 3](reference/lean/E3-shelf/README.md), [edition 4](reference/lean/E4-shelf/README.md)). None of this says anything about the code of the evaluator or the compiler. ⟦/⟧|

**PARTIAL**, a word you will meet in many documents, marks a stage where some checks are done and the open ones are listed. It is not acceptance.

## Where it wants to go

The design is much larger than what runs. Programs, theorems and compiled output are to be entries in one store, and each fact about them a *claim* that carries its evidence. There are no types. Five separate views take their place: meaning, effects, usage, representation and evidence. A faster way to run a program is to be allowed only with evidence that it gives the same answers. A compiled program must agree with the evaluator; it may stop earlier only for a resource that it declares, such as memory.

The longer-term aim is called **SkeinLab**: to use the same machinery to describe hard problems in other mathematical structures, such as a geometry, and to look for the connections that such a description reveals.

- [Ideas worth taking](docs/about/IDEAS.md): ten ideas of the design in plain language, with a glossary.
- [Design and specification, explained](docs/about/DESIGN-EXPLAINED.md): a long guided tour.
- [DESIGN.md](docs/design/DESIGN.md): the full design. Every item is tagged `[decided]`, `[proposed]` or `[open]`.
- [Where to pick up](docs/about/WHERE-TO-PICK-UP.md): open items and next steps.
- `AGENTS.md`, `.agents/`, `.claude/` and `.codex/`: the instructions the agents worked under.

## A note on paths

Many documents cite files as `C:\Users\...\.codex\reviews\<dated folder>\...` or `_relay\inputs\owner-record-...json`. Those are the team's sealed work folders and the owner's decision records, which are not in this repository. They are kept as provenance, and the links will not resolve for you. `ARCHIVE.md` names the private repository that holds the previous version. Its public copy is at [Gregory-Cross/LoomLang-previous](https://github.com/Gregory-Cross/LoomLang-previous).

## License

MIT, copyright Gregory Cross. See [LICENSE](LICENSE). Three skill folders under `.agents/skills/` each carry their own upstream MIT license, in `LICENSE-upstream.txt`.
