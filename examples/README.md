# 7. A shelf of small programs

*What do Loom programs look like, and what is one good for?*

Any computer algebra system proves these small facts at once. The point here is the record: every run leaves a list of its steps and what each cost, and somebody else can check that list, today [in part](../docs/start/RECORD.md#what-you-can-check).

You need the evaluator from [page 1](../docs/start/RUN.md#the-reference-evaluator-on-linux). In the folder `LoomLang`, type:

```sh
python3 examples/run.py all
```

It runs 15 programs with two inputs each and prints 30 lines like these:

```text
01-add-and-budget input-1.json | Result: 5 | 32 work and 3 construction | MATCH
01-add-and-budget input-2.json | Stopped: work ran out | 3 work and 0 construction | MATCH
```

`MATCH` means that ending and price are those in the folder's `answers.json`. For one program, put its name in place of `all`.

| Program | What it shows |
|---|---|
| [01-add-and-budget](01-add-and-budget/README.md) | an addition, and the same one with 1 work too little |
| [02-larger-number](02-larger-number/README.md) | a choice: only the chosen branch is run |
| [03-recursive-sum](03-recursive-sum/README.md) | a definition that calls itself |
| [04-tuple-sum](04-tuple-sum/README.md) | a walk through a tuple of any length |
| [05-first-rule](05-first-rule/README.md) | a definition by rules, the last of which takes everything |
| [06-check-a-double](06-check-a-double/README.md) | a check: is n = 2q? |
| [07-exact-difference](07-exact-difference/README.md) | rules that don't take everything, so that a run ends in a failure |
| [08-prime-proof-tree](08-prime-proof-tree/README.md) | a certificate that a number is prime |
| [09-shortest-walk](09-shortest-walk/README.md) | a certificate that no walk in a graph is shorter |
| [10-pell-least-solution](10-pell-least-solution/README.md) | a certificate for the least solution of x² − d·y² = 1 |
| [11-planar-triangle](11-planar-triangle/README.md) | a certificate that a graph can be drawn without crossings |
| [12-irreducible-polynomial](12-irreducible-polynomial/README.md) | two kinds of certificate that a polynomial has no factors |
| [13-code-distance](13-code-distance/README.md) | the least distance of a binary code, by going through all words |
| [14-changing-table](14-changing-table/README.md) | a table with changes and reads at any place, kept as a tree with four branches at each fork |
| [15-divisible-by-three](15-divisible-by-three/README.md) | a machine with three states that call each other, in edition 4 |

## What an answer of programs 08 to 13 means

Each gets a question and a certificate, and only checks. None of them searches for a certificate.

- `shown`: the certificate was accepted, so the claim in the question is true, if the program is a correct checker, `run.py` passed on your question faithfully, and the evaluator ran the program correctly. All three have been tested, none is proved.
- `not shown`: the certificate was rejected. That says nothing about the claim: a prime with a bad certificate is still prime.
- `nothing shown`: the run stopped, or it answered another question than the one you asked.

The programs reject in more than one way: with `truth.0(⟨⟩)`, with 0 or with `option.0(⟨⟩)`. If a line begins with `Nothing compared:`, `run.py` refused the input and nothing was run, for example because a question isn't of the kind that the program takes.

The prices of these programs can't be read off their pages. Run one on something small first: with larger numbers they grow fast.

## Try your own input

Copy an input, for example `examples/01-add-and-budget/input-1.json`, to `my-input.json` in the folder `LoomLang`. Change `data`, or the allowances `W` and `C` under `grant`. Say the ending before you run it:

```sh
python3 examples/run.py 01-add-and-budget --input my-input.json
```

There is no `MATCH` now, because nothing is compared. Don't change the files of the shelf themselves: `run.py` notices and refuses.

An input is a short form. `[5, 3]` is a tuple, and `{"case": "option", "number": 1, "payload": 7}` is `option.1(7)`. In the questions and certificates of programs 08 to 13 a number may have a minus sign where its page allows it; `run.py` turns it into a pair or a case, because Loom itself has no negative numbers. For program 14 it turns each position into the way to it in the tree. `run.py` makes a whole [start](../docs/start/WRITE.md#the-parts-of-a-start) of it and of `program.json`. To see the starts and the records, name a new folder:

```sh
python3 examples/run.py 08-prime-proof-tree --records my-records
```

With `--prepare` added and another new folder, it writes only the starts and needs no evaluator. Open one [in the browser](../docs/start/RUN.md#in-the-browser-on-any-system) with **Open a file** to step through it, but not one for edition 4 (15): the browser runs only edition 3. That way needs only Python. It was tried on Linux only.

A run may take 30 seconds and write 64 MiB. That is soon used up, since a record has about one line for each step, and long ones. In our trials program 08 finished for every prime below 300, but not for 1009, and the second input of program 12 wrote 53 MiB. Beyond the limit the line says `No answer:`, whatever the allowance.

## Where they come from

An outside AI model wrote the programs, except 07, 14 and 15. Other AI sessions read them. They tried programs 08 to 13 with right, false and damaged certificates, and no false claim was accepted. Those tests aren't in this repository, so you have only our word for it. No person has read the programs.

Next: [a page for a language model](../docs/start/MODEL.md).
