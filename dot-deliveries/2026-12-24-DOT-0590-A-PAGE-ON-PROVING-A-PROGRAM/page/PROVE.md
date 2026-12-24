# Prove your program

We have a program that adds the first n odd numbers. Try n = 4: 1 + 3 + 5 + 7 = 16. We want to know that **every run that returns a number returns the square of its natural input**.

## Run, then read

From the repository root, with the Linux evaluator built as in [Run it](RUN.md):

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/prove/start-4.json
```

Expect `Result: 16` and 638 work, 50 construction. This is one example, not a proof.

Use Lean 4.34.0 with the E3-shelf proof files installed. Stay at the repository root:

```sh
cd docs/start/prove
python3 prepare.py
export LEAN_PATH="$PWD/.check"
python3 generate.py square.json SquareGenerated.lean
lean -j1 -o .check/SquareGenerated.olean SquareGenerated.lean
lean -j1 CheckSource.lean
```

The last line says `Same program: 1 definition.` The generator gives a Lean expression and an equation called `square_value`. The check compares the whole resolved program with a separate reader. Neither has proved a square yet.

## Give a meaning

Open [SquareProof.lean](prove/SquareProof.lean). A *value* is a natural, a tuple, or a case. `answer` says what we expect: n*n for a natural, the built-in none for anything else.

- `atZero` unfolds the generated equation. The comparison chooses the zero arm.
- `atSucc` unfolds the same equation for n+1. The call obtains square(n), and the other operand is 2n+1. It is an equation, not an assumption.
- `valueNat` is the induction. The smaller answer is n*n; adding 2n+1 gives (n+1)*(n+1). `valueAll` deals with the other kinds.

```sh
lean -j1 -o .check/SquareProof.olean SquareProof.lean
```

Look for `Square.everyReturn` and `Square.squareReturnsNat`, with only Lean's usual axioms (propext, Classical.choice, Quot.sound). The latter concludes `∃ n, x = .nat n ∧ r = n*n` from the run and a returned natural r. A `Runs` hypothesis is one complete run, with input, schedule, grant and outcome. `value_of_run` connects a run that returned to the generated value. No adequate-grant assumption was needed. `enough` also proves that a return is possible with finite allowance and no interruption.

Read `emptyClaim`: it takes the very thing it promises as its last argument. That proof says nothing new. Check the statement, not just the green checkmark.

## What does it cost?

```sh
lean -j1 SquarePrice.lean
```

`Returns` means: without interruption, the exact pair is enough, any larger pair is enough, and if either coordinate is below the price it cuts. The file adds the prices of the written operations by induction. The four examples end at 28/2, 158/9, 638/50 and 1191/106.

See [three mistakes](prove/MISTAKES.md) if Lean stops. Your turn: [evens.json](prove/evens.json) adds 2n instead of 2n-1. Generate `EvenGenerated.lean` and compile it to `.check/EvenGenerated.olean`. Copy CheckSource.lean to CheckEvenSource.lean: change the import to EvenGenerated and the filename to evens.json; run the check. Copy SquareProof.lean to EvenProof.lean, change its import to EvenGenerated and its namespace (and final end) from Square to Even. Now prove n*(n+1). Check each meaning equation before changing the induction.

None of this proves a compiler, hardware speed, or that a malformed document enters. An interruption need not return. A different raw value may return the built-in none; do not call that a natural.

The page check is `python3 docs/start/prove/check_page.py`, from the root with the evaluator built as above.
