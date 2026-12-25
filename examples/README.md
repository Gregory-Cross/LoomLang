# 7. A shelf of small programs

*What do Loom programs look like, and what is one good for?*

Any computer algebra system answers these small questions at once. The point here is the record: every run leaves a list of its steps and what each cost, and somebody else can check that list, today [in part](../docs/start/RECORD.md#what-you-can-check).

You need the evaluator from [page 1](../docs/start/RUN.md#the-reference-evaluator-on-linux). In the folder `LoomLang`, name a program:

```sh
python3 examples/run.py 01-add-and-budget
```

```text
01-add-and-budget input-1.json | Result: 5 | 32 work and 3 construction | MATCH
01-add-and-budget input-2.json | Stopped: work ran out | 3 work and 0 construction | MATCH
```

Every program has two inputs or more. A run pays *work* for effort and *construction* for each new value, out of an allowance that the input sets. `MATCH` means that how the run ended, and what it paid, are those in the folder's `answers.json`. `all` in place of the name runs the whole shelf.

**Begin with three:** [01](01-add-and-budget/README.md), an addition, and the same one with too little to pay for it. [19](19-primes-below/README.md), how many primes are below N. [08](08-prime-proof-tree/README.md), a certificate that a number is prime. Then by your question:

| Your question | Program |
|---|---|
| Is this number a prime? | [08](08-prime-proof-tree/README.md), for primes below 300, and [16](16-proth-prime/README.md), for large ones of the form k · 2^e + 1 |
| How many primes are below N? | [19](19-primes-below/README.md) |
| Is there no cheaper way from here to there? | [09](09-shortest-walk/README.md) |
| Can these inequalities or equations all hold? Is this meal the cheapest that has all I need? | [24](24-linear-inequalities/README.md) |
| How many colours does this map need? | [21](21-colours/README.md) |
| Is this expression never negative? | [25](25-never-negative/README.md) |
| Do these two circuits always say the same? | [22](22-circuits/README.md) |
| Can these conditions, each a choice of yes or no, all be met at once? | [23](23-refutation/README.md), also for a proof that a solver wrote |

[All programs](ALL.md) are on a page of their own: one for each thing that the language can do, and more questions.

## What an answer of programs 08 to 13 means

Each gets a question and a certificate, and only checks. None of them searches for a certificate.

- `shown`: the certificate was accepted, so the claim in the question is true, if the program is a correct checker, `run.py` passed on your question faithfully, and the evaluator ran the program correctly. All three have been tested. The first is [proved](../reference/lean/E3-shelf/README.md) for programs 08, 09, 10, 12 and 13, by the rules as they are written down there. For 11 only [something about the lists of the certificate](../reference/lean/E3-shelf/README.md#the-step-that-isnt-in-lean) is proved, not that the graph can be drawn. The other two are not proved.
- `not shown`: the certificate was rejected. That says nothing about the claim: a prime with a bad certificate is still prime.
- `nothing shown`: the run stopped, or it answered another question than the one you asked.

For programs 08, 10 and 13 [more is proved](../reference/lean/E4-shelf/README.md#from-the-bytes-of-a-file), about the very file that is run. `run.py` writes the program and your question into one file and hands it to the evaluator, the software that carries the program out. With `--records FOLDER` behind your command you keep that file; its name ends in `.start.json`.

- *Proved:* if Loom's written rules, followed exactly on that file, give the answer that is shown as `shown`, then the claim is true of the numbers in that file.
- *Not proved:* that these numbers are the ones you asked about, and that the evaluator follows the rules (that is tested). The numbers you can look up: behind `"admissions"` the file names your input, and `"pool"` says what each name stands for, a number or a group of further names.

Programs 16 to 20, and all with a higher number, say on their pages what each answer means. Some of them check a certificate too, the others answer the question themselves. What a yes means there is proved as well, for the program and the written rules, not for the evaluator.

Programs 08 to 13 reject in more than one way: with `truth.0(⟨⟩)`, with 0 or with `option.0(⟨⟩)`. If a line begins with `Nothing compared:`, `run.py` refused the input and nothing was run, for example because a question isn't of the kind that the program takes.

For 09, 13, 23, 25 and the program of 10 for edition 4 it is proved how much is always enough. `--cap` works that out for your question, runs nothing, and names the theorem; for the other programs it says that it has none:

```sh
python3 examples/run.py 23-refutation --cap
```

For the others, run one on something small first: with larger numbers the prices grow fast.

## Try your own input

For a cheapest walk, [check a solution of your own](../docs/start/YOUR-OWN.md) goes through it step by step.

Copy an input, for example `examples/01-add-and-budget/input-1.json`, to `my-input.json` in the folder `LoomLang`. Change `data`, or the allowances `W` and `C` under `grant`. Say the ending before you run it:

```sh
python3 examples/run.py 01-add-and-budget --input my-input.json
```

There is no `MATCH` now, because nothing is compared. Don't change the files of the shelf themselves: `run.py` notices and refuses.

An input is a short form. `[5, 3]` is a tuple, and `{"case": "option", "number": 1, "payload": 7}` is `option.1(7)`. In the questions and certificates of programs 08 to 13 a number may have a minus sign where its page allows it; `run.py` turns it into a pair or a case, because Loom itself has no negative numbers. For program 14 it turns each position into the way to it in the tree. `run.py` makes a whole [start](../docs/start/WRITE.md#the-parts-of-a-start) of it and of `program.json`. To see the starts and the records, name a new folder:

```sh
python3 examples/run.py 08-prime-proof-tree --records my-records
```

With `--prepare` added and another new folder, it writes only the starts and needs no evaluator. Open one [in the browser](../docs/start/RUN.md#in-the-browser-on-any-system) with **Open a file** to step through it. That way needs only Python. It was tried on Linux only.

A run may take 30 seconds and write 64 MiB. That is soon used up, since a record has about one line for each step, and long ones. In our trials program 08 finished for every prime below 300, but not for 1009, and the second input of program 12 wrote 53 MiB. Beyond the limit the line says `No answer:`, whatever the allowance.

## Where they come from

An outside AI model wrote the programs, except 07, 14, 15 and 19. 19 and those with a number above 22 are shorter forms that other AI sessions made of programs of that model. Other AI sessions wrote the second programs for comparison and read all of them. You needn't take our word for them: `run.py` repeats the runs of this page, and that a yes is right is proved for each program that checks a certificate, except 11 (above). No person has read the programs.

Next: [what edition 4 is good for](../docs/start/EDITION-4.md), or [a page for a language model](../docs/start/MODEL.md).
