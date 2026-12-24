# Prove a program

*I tried my program on a few inputs. How do I know that every answer is right?*

First do [Run it](RUN.md) on Linux: its `build` makes the evaluator, the program that runs Loom programs, in the folder `../loom-linux`. You also need a little Lean 4: you have seen `theorem`, `induction` and `simp`. If Lean isn't there, its installer `elan` ([how](https://lean-lang.org/install/)) fetches the right one, 4.34.0, by itself. This page takes one small program from a run to a theorem.

## The program

[square.json](prove/square.json) adds the first n odd numbers with one definition, `square`: it gives 0 for n = 0, else `square(n − 1) + (2n − 1)`. Run it with its input 4, in the folder `LoomLang`:

```sh
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/prove/square.json
```

```text
Result: 16
Paid in all: 638 work and 50 construction.
```

1 + 3 + 5 + 7 = 16 = 4². *Work* and *construction* are the two currencies in which each step is paid, for effort and for new values. The *allowance* in the file says how much of each a run may spend.

That was one input. We want: **whatever the input, if a run returns a number, the input was a number n and the result is n²**.

## The program in Lean

```sh
cd docs/start/prove
python3 prepare.py square
```

```text
Same program: 1 definition(s).
SquareGenerated.lean is ready.
```

The first time this takes about half a minute. It writes [SquareGenerated.lean](prove/SquareGenerated.lean): the program as a Lean term, `program`, and for each definition an equation, here `square_value`. Then it reads your file again with other code, and compares the two programs. Three words for what follows:

- `Value` is what a program computes with: a number `.nat n`, a tuple `.tuple [v, w]`, or a labelled value (*case*). Loom's `none`, the answer of a comparison with something that isn't a number, is such a case, `Value.none`.
- `program.value 0 [x]` is what definition number 0 returns on x: `some v`, or Lean's `none` if it returns nothing. Definitions are numbered from 0, in the order of the file.
- `Runs program σ x k o` says: o is the outcome of a run with input x and allowance k (work and construction). σ is the *schedule*: it can say that somebody outside, for example a user who has waited long enough, breaks the run off at a certain step.

## The proof

[SquareProof.lean](prove/SquareProof.lean) has four steps. First, what the written body does for 0 and for n + 1. `rw` puts the body in place of the call, `simp` computes it:

```lean
theorem atSucc (n : Nat) :
    program.value 0 [.nat (n+1)] =
      (program.value 0 [.nat n]).map (fun v => (primEvent .add v (.nat (2*n+1))).2) := by
```

(`primEvent .add v w` is an addition as Loom does it, `.2` its result.) Then the mathematics, an induction in which (n+1)² = n² + 2n + 1:

```lean
theorem valueNat (n : Nat) : program.value 0 [.nat n] = some (.nat (n*n)) := by
```

Third, the other inputs: `valueAll` says that a tuple or a case gives `Value.none`. Last, from the equation to runs. This step is the same for every program; it is `value_of_run`, proved once for all in [Meaning.lean](../../reference/lean/E3-shelf/Shelf/Meaning.lean):

```lean
theorem squareReturnsNat {x r σ k o} (h : Runs program σ x k o)
    (hr : o.result=.returned (.nat r)) : ∃ n,x=.nat n ∧ r=n*n := by
```

Read it as: for every input x, every allowance k and every schedule σ, if the run returned a number r, then x was a number n, and r is n·n. Let Lean check the file. This line must be among what it prints:

```sh
export LEAN_PATH="$PWD/.check"
lean -o .check/SquareProof.olean SquareProof.lean
```

```text
'Square.squareReturnsNat' depends on axioms: [propext, Classical.choice, Quot.sound]
```

These three are Lean's usual axioms. If `sorryAx` stands there, a proof is missing. If Lean stops at an error, see [three mistakes](prove/MISTAKES.md).

**Read the statement, not only the check mark.** `emptyClaim` in the same file is accepted too, but it takes what it promises as an assumption: it says nothing. And "if a run returns" would hold for a program that never returns. So there is `enough`: on every input some allowance is enough for a run without interruption to return.

## The price

```sh
lean SquarePrice.lean
```

It prints the prices for n = 0, 1, 4 and 7. The third is that of our run:

```text
{ W := 638, C := 50 }
```

[SquarePrice.lean](prove/SquarePrice.lean) adds up the prices of all steps: `price n`. `exactPrice` says that a run without interruption returns n² if the allowance is at least `price n` in work and in construction, and pays exactly that; with less of either it is stopped.

## What this doesn't say

- **Nothing about a compiled program or a machine.** The theorem is about the rules of edition 3, the present version of Loom, as [../../reference/lean/E3](../../reference/lean/E3/README.md) writes them in Lean. That this text says what the edition says is compared, not proved. Nor is anything proved about the evaluator, or about a machine that runs out of memory.
- Nothing about a run that doesn't return: stopped because the allowance ran out, broken off from outside, or never begun because the file has an error ([how a run can end](ENDINGS.md)).

## Your turn

[evens.json](prove/evens.json) adds the first n even numbers, from 2 on: the result should be n(n+1). Nobody has proved it here. For it, or for a start of your own (`NAME.json` in this folder, `Name` with a capital below):

1. `python3 prepare.py NAME` writes `NameGenerated.lean`. The equations are called after your definitions: `evens_value`, with the body `body_evens`.
2. Copy `SquareProof.lean` to `NameProof.lean`. Change the import, and `Square` in `namespace` and `end`. You need the counterparts of `atZero`, `atSucc` and `valueNat`, and then `everyReturn`. If you speak only of inputs that are numbers, let its input be `.nat n` and use `valueNat` in place of `valueAll`; then `answer` and `valueAll` can go. With several definitions, begin with the one that calls no other. Check with `lean NameProof.lean`.
3. For the body, `rw [f_value, body_f]`, then `simp` with `ev, evs, evArms, evElse, primEvent, orderOf, order`; add `getEvent` and `lengthEvent` for `get` and `length`, and `firstMatch, fitHead, Pattern.fit` for a definition by rules. Help it with facts such as `show ¬ n+1<0 by omega`.
4. If a definition carries a sum along, prove more than you need: for every start value s the result is s plus the rest. Then `induction n generalizing s`. If n falls by more than 1, use `induction n using Nat.strongRecOn generalizing s with | ind n ih`.

Larger proofs of this kind: [programs of the shelf](../../reference/lean/E3-shelf/README.md). `python3 docs/start/prove/check_page.py`, in the folder `LoomLang`, runs the commands of this page and compares what they print, the Lean lines, the names and the links; it can't check the sentences.

## Exercise · Greatest common divisor

On two whole numbers a,b:

    if a=0, return b
    if b=0, return a
    if a<b, go on with (a,b−a)
    if a=b, return a
    otherwise go on with (a−b,b)

The answer g should divide both a and b, and every common divisor
should divide g. What does that mean for (0,0)? Prove this
algorithm ends and every answer is right.

<details><summary>Hint 1</summary>Trace (15,6). Write the pairs and a natural number that strictly decreases on each call.</details>
<details><summary>Hint 2</summary>For a≥b use a=(a−b)+b in both directions. Write one sentence that stays true about common divisors.</details>
<details><summary>Hint 3</summary>State the induction hypothesis for all pairs with smaller sum; cover the three return lines and both recursive lines. Bound the number of visits.</details>

<details><summary>Solution</summary>

The pairs are (15,6), (9,6), (3,6), (3,3). The positive smaller
number is subtracted at each round, so the sum decreases.
Common divisors do not change, by the two directions in Hint 2.
At a return, the common divisors are precisely the divisors
of the returned value. For both zero, every natural divides zero:
zero is greatest in this divisibility sense, not by ordinary size.

[EuclidProof.lean](prove/EuclidProof.lean) uses induction on the
decreasing sum. Its generated program is exactly the already
proved E3 graph. The proof of the returned answer and its exact
price reuses that graph's theorem.
[A sufficient allowance, with proof](prove/euclid-allowance.md)
covers the finite chain even if you do not know its exact price.

After the page above (in the prove folder):

```sh
cd ../../..
python3 reference/ocaml/linux-quickstart.py ../loom-linux run docs/start/prove/euclid.json
```

```text
Result: 3
Paid in all: 469 work and 32 construction.
```

```sh
cd docs/start/prove
python3 prepare.py euclid
lean EuclidProof.lean
```

```text
Same program: 2 definition(s).
EuclidGenerated.lean is ready.
{ W := 469, C := 32 }
'Exercise.greatest' depends on axioms: [propext, Quot.sound]
'Exercise.everyReturn' depends on axioms: [propext, Classical.choice, Quot.sound]
'Exercise.answer' depends on axioms: [propext, Classical.choice, Quot.sound]
```

E4 could replace subtraction rounds by division with remainder.
That is a different program, proof and price. A cut or host
interruption is still no answer.

</details>
