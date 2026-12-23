# Loom

Loom is a small, unfinished language for exact computations. Each step of a run has a price. The run stops when its allowance is used up, and it leaves a record of every step and what it cost. The aim is that others can check a run from its record; today you can check part of it.

It is a research project, not a tool for daily work. Nothing is proved, nothing is accepted, and any rule may still change.

## Run something now

Download this repository (**Code**, then **Download ZIP**) or clone it, and open `playground/index.html` in a browser. There is nothing to install. It runs **edition 3**, the newest set of rules. Choose the example "2. Adding two numbers" and press **Forward**.

You see this program compute x + 2, one priced step at a time. The example sets x to 5 and `two` to 2:

```json
"sum":   ["prim", "add", ["left", "right"]],
"left":  ["local", "main.x"],
"right": ["literal", "two"]
```

The result is 7. It costs 36 units of **work** (effort) and 3 of **construction** (room for new values). With less work allowed, the run stops before the addition and says why. That is a proper ending, not a crash.

## Read on

Five short pages, in this order:

1. [Run it](docs/start/RUN.md): in the browser, or with the reference evaluator on Linux. It ends with a program that checks a claim about equations.
2. [Write a program](docs/start/WRITE.md) of your own.
3. [Read a record](docs/start/RECORD.md): what a run leaves behind, and what you can check in it.
4. [What the messages say](docs/start/MESSAGES.md), when a program is refused or stops.
5. [Edition 3 on one page](docs/start/SHEET.md): all expressions and prices, to look things up in.

## Who made it

*(Here stands, unchanged, today's paragraph on who made Loom and how.)*

The folder [playground](playground/README.md) is the exception: it is an outside contribution, and the paragraph above does not speak for it.

## What works today

| Part | State |
|---|---|
| Reference evaluator ([reference/ocaml](reference/ocaml/README.md)) | Runs. It and the rules of the edition decide what a program means; where they differ, that is a fault to report. It has whole numbers, groups of values (tuples), labelled values (cases), functions and loops. An early version had an independent review. What was added since has only its [authors' tests](reference/ocaml/README.md#receipt-and-standing) and a comparison with the playground. |
| Compiler ([compiler](compiler/m2/OPEN-ITEM.md)) | Turns some small programs into Windows programs, whose runs are compared with the evaluator. Unfinished: the linked list of open items includes runs that still differ. It can't be built from a clone of this repository. |
| Playground ([playground](playground/README.md)), by SpysyWeeb on GitHub | A page that steps through runs of edition 3 in the browser. It is a second evaluator, for looking and learning: the edition's pages and the reference evaluator decide. |
| Written syntax | None yet. Programs are JSON files. The code samples in the design documents are invented and have never run. |
| Specification ([docs/spec](docs/spec/README.md)) and [edition 3](compiler/m2/editions/E3/EDITION.md) | Drafts. |
| Proofs | "Nothing is proved in Loom" ([DESIGN.md](docs/design/DESIGN.md), §14). The two main theorems are still owed. |

**PARTIAL**, a word you will meet in many documents, marks a stage where some checks are done and the open ones are listed. It is not acceptance.

## Where it wants to go

The design is much larger than what runs. Programs, theorems and compiled output are to be entries in one store, and each fact about them a *claim* that carries its evidence. There are no types. Five separate views take their place: meaning, effects, usage, representation and evidence. A faster way to run a program is to be allowed only with evidence that it gives the same answers.

The longer-term aim is called **SkeinLab**: to use the same machinery to describe hard problems in other mathematical structures, such as a geometry, and to look for the connections that such a description reveals.

- [Ideas worth taking](docs/about/IDEAS.md): ten ideas of the design in plain language, with a glossary.
- [Design and specification, explained](docs/about/DESIGN-EXPLAINED.md): a long guided tour.
- [DESIGN.md](docs/design/DESIGN.md): the full design. Every item is tagged `[decided]`, `[proposed]` or `[open]`.
- [Where to pick up](docs/about/WHERE-TO-PICK-UP.md): open items and next steps.

## A note on paths

Many documents cite files as `C:\Users\...\.codex\reviews\<dated folder>\...` or `_relay\inputs\owner-record-...json`. Those are the team's sealed work folders and the owner's decision records, which are not in this repository. They are kept as provenance, and the links will not resolve for you. `ARCHIVE.md` names the private repository that holds the previous version. Its public copy is at [Gregory-Cross/LoomLang-previous](https://github.com/Gregory-Cross/LoomLang-previous).

## License

*(Here stands, unchanged, today's licence paragraph.)*
