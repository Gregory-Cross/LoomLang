# Loom

Loom is a small, unfinished language for exact computations. It records which priced operations were reached, what they cost, and what a complete run returned or why it stopped. A price is fixed by the edition’s rules and the obtained values. Structural choices and bindings add no separate charge. A run stops for allowance when the next price does not fit, not just because its remaining balance is zero. Before-entry refusals and incomplete attempts have different records. The aim is that others can check a run from its record; today you can check part of it.

It is a research project, not a tool for daily work. Its main compiler theorems and full acceptance are still owed; the edition is a draft.

## Run something now

Download this repository (**Code**, then **Download ZIP**) or clone it, and open `playground/index.html` in a browser. There is nothing to install. The playground describes **edition 3**, the current draft in these pages. It is an outside teaching tool; its current behavior was not rechecked after the change to value names. Choose the example "2. Adding two numbers" and press **Forward**.

You see this program compute x + 2, one priced step at a time. The example sets x to 5 and `two` to 2:

```json
"sum":   ["prim", "add", ["left", "right"]],
"left":  ["local", "main.x"],
"right": ["literal", "two"]
```

The result is 7. It costs 36 units of **work** (effort) and 3 of **construction** (new logical cells, not reusable memory bytes). With work 36 and construction 3 the reference rules permit exactly this result; with work 35 and construction 3 it pays only the entry and two reads (3 work), then refuses the addition. With even less work it may stop earlier. The refusal is a proper ending, not a crash. This is what a priced record adds: it distinguishes a paid prefix from an answer, even when you know the mathematical sum. The [first start](docs/start/first.json) and [expected paid-step table](docs/start/RECORD.md) show the details. The browser shows steps; the reference evaluator writes records.

A more useful example is [checking an equations certificate](docs/start/RUN.md#a-program-worth-running): three supplied multipliers make every unknown disappear and leave 1 = 0. You can check the contradiction without trusting whoever found those multipliers.

## Read on

Five short pages, in this order, plus a guide to every kind of ending:

1. [Run it](docs/start/RUN.md): in the browser, or with the reference evaluator on Linux. It ends with a program that checks a claim about equations.
2. [Write a program](docs/start/WRITE.md) of your own.
3. [Read a record](docs/start/RECORD.md): what a run leaves behind, and what you can check in it.
4. [What the messages say](docs/start/MESSAGES.md), when a program is refused or stops.
5. [Edition 3 on one page](docs/start/SHEET.md): expressions and prices, to look things up in.

[How a run can end](docs/start/ENDINGS.md) distinguishes a result, a refusal, a paid failed call and an incomplete attempt.

## Who made it

Loom is the work of one person, Gregory Cross, directing AI agents. No human wrote this version's code or its specification. It has gone through several iterations: the earlier ones took about a year, and this one, a clean-slate redesign run by a team of agents (Claude Code coordinating OpenAI Codex agents), took about ten weeks. This repository is published so the ideas and the work can be read, reused or continued. See [How Loom was built](docs/about/HOW-IT-WAS-BUILT.md) for the process, including what did not work.

The folder [playground](playground/README.md) is the exception: it is an outside contribution, and the paragraph above does not speak for it.

## What works today

| Part | State |
|---|---|
| Reference evaluator ([reference/ocaml](reference/ocaml/README.md)) | Runs. It and the rules of the edition decide what a program means; where they differ, that is a fault to report. It has whole numbers from 0, groups of values (tuples), labelled values (cases), and functions that can call themselves. Edition 3 has no multiplication primitive, fraction values or text-valued expressions. An early version was reviewed by other AI agents of the team. For the scope of the documented tests and comparisons, see [the evaluator notes](reference/ocaml/README.md#receipt-and-standing); these pages have not been rebuilt against the changed implementation. |
| Compiler ([compiler](compiler/m2/OPEN-ITEM.md)) | Turns some small programs into Windows programs, whose runs are compared with the evaluator. Unfinished: the linked list of open items includes runs that still differ. It can't be built from a clone of this repository. |
| Playground ([playground](playground/README.md)), by SpysyWeeb on GitHub | A page that steps through runs of edition 3 in the browser. It is a second evaluator, for looking and learning: the edition's pages and the reference evaluator decide. |
| Written syntax | No conventional source syntax chosen. Programs are JSON files. The code samples in the design documents are invented and have never run. |
| Specification ([docs/spec](docs/spec/README.md)) and [edition 3](compiler/m2/editions/E3/EDITION.md) | Drafts. |
| Proofs | "Nothing is proved in Loom" ([DESIGN.md](docs/design/DESIGN.md), §14). The two main theorems are still owed. |

**PARTIAL**, a word you will meet in many documents, marks a stage where some checks are done and the open ones are listed. It is not acceptance.

## Where it wants to go

The design is much larger than what runs. Programs, theorems and compiled output are to be entries in one store, and each fact about them a *claim* that carries its evidence. The longer design uses five separate views instead of a single type notion: meaning, effects, usage, representation and evidence. A faster way to run a program is to be allowed only with evidence that it gives the same answers. A compiled program must agree with the evaluator; it may stop earlier only for a resource that it declares, such as memory.

The longer-term aim is called **SkeinLab**: to use the same machinery to describe hard problems in other mathematical structures, such as a geometry, and to look for the connections that such a description reveals.

- [Ideas worth taking](docs/about/IDEAS.md): ten ideas of the design in plain language, with a glossary.
- [Design and specification, explained](docs/about/DESIGN-EXPLAINED.md): a long guided tour.
- [DESIGN.md](docs/design/DESIGN.md): the full design. Every item is tagged `[decided]`, `[proposed]` or `[open]`.
- [Where to pick up](docs/about/WHERE-TO-PICK-UP.md): open items and next steps.
- `AGENTS.md`, `.agents/`, `.claude/` and `.codex/`: the instructions the agents worked under.

## A note on paths

Some older documents cite internal work folders and decision records that are not in the repository. Those references are provenance only, not visitor instructions; they will not resolve for you. `ARCHIVE.md` names the private repository that holds the previous version. Its public copy is at [Gregory-Cross/LoomLang-previous](https://github.com/Gregory-Cross/LoomLang-previous).

## License

MIT, copyright Gregory Cross. See [LICENSE](LICENSE). Three skill folders under `.agents/skills/` each carry their own upstream MIT license, in `LICENSE-upstream.txt`.
