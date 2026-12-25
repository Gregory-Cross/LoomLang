# Prove a program

*I tried my program on a few inputs. How do I know that every answer is right?*

First do [Run it](RUN.md) on Linux: its `build` makes the evaluator, the program that runs Loom programs, in the folder `../loom-linux`. You also need a little Lean 4: you have seen `theorem`, `induction` and `simp`. If Lean isn't there, its installer `elan` ([how](https://lean-lang.org/install/)) fetches the right one, 4.34.0, by itself. This page takes one small program from a run to a theorem. If you only want to know what such a theorem gives you, read [What a proved program is](PROVED.md); it needs no Lean.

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
lean -o .check/SquarePrice.olean SquarePrice.lean
```

It prints the prices for n = 0, 1, 4 and 7. The third is that of our run:

```text
{ W := 638, C := 50 }
```

[SquarePrice.lean](prove/SquarePrice.lean) adds up the prices of all steps: `price n`. `exactPrice` says that a run without interruption returns n² if the allowance is at least `price n` in work and in construction, and pays exactly that; with less of either it is stopped.

## After a change of names

You give sites, parameters or definitions other names, put the definitions in another order, or add new ones. The proof needn't be done again. [again.json](prove/again.json) is `square` under other names, behind a new definition `next`:

```sh
python3 prepare.py again Again
lean AgainProof.lean
```

```text
'Again.againReturnsNat' depends on axioms: [propext, Classical.choice, Quot.sound]
```

The second word, `Again`, is the name space for the new program. So both have a place in one proof: the old one is `Generated.program`, the new one `Again.program`. [AgainProof.lean](prove/AgainProof.lean) has two steps. First Lean compares the two:

```lean
theorem same : Alike { place := fun _ => 1 } Generated.program Again.program := ⟨rfl, by cbv⟩
```

`place` says where the old definition number f stands in the new program: here the only one, number 0, stands at 1. If three definitions now stand at 2, 0 and 1, write `fun f => [2,0,1].getD f 0`; if all stand where they stood, write `{}` for the whole bracket. `cbv` computes both programs without the names of their sites. If they still differ, Lean stops with "unsolved goals" and prints both, on the left the old one with its calls already moved to the new places, on the right what the new one has at those places, in the old order. Look for the first place where they part.

Then `run_before` turns a run of the new program that returned a value into one of the old that nobody interrupts, with the same input, allowance, value and price, and the old theorem does the rest:

```lean
  obtain ⟨_,old,hold,_⟩ := run_before same h hr
  exact Square.squareReturnsNat old hold
```

`returns_after` goes the other way, and brings the price along. `Returns P x v p` says: on the input x the program P returns v with every allowance that covers p, pays exactly p, and with any other is stopped; no interruption is planned.

```lean
theorem againPrice (n : Nat) : Returns Again.program (.nat n) (.nat (n*n)) (Square.price n) :=
  returns_after same (Square.exactPrice n)
```

Both are in [Renamed.lean](../../reference/lean/E3/LoomE3/Renamed.lean). For a proof of your own, compile the old one first, so that the new one can import it: `lean -o .check/NameProof.olean NameProof.lean`, where `Name` stands for yours.

- **Not covered:** another number, another operation, another order of arguments, of rules or of the branches in a `case_of`. That is another program.
- **A choice of your own with a new name** is covered too, by `run_before_choice`; the input and the answer change with it. An example is program 11 in [Carried.lean](../../reference/lean/E3-shelf/checks/Carried.lean).
- **Run the new file once.** The theorem speaks of runs. A new definition can break a rule for files, and so can a choice that gets another number of cases with its new name. Then nothing runs.

## What this doesn't say

- **Nothing about a compiled program or a machine.** The theorem is about the rules of edition 3 of Loom, as [../../reference/lean/E3](../../reference/lean/E3/README.md) writes them in Lean. That this text says what the edition says is compared, not proved. Nor is anything proved about the evaluator, or about a machine that runs out of memory.
- Nothing about a run that doesn't return: stopped because the allowance ran out, broken off from outside, or never begun because the file has an error ([how a run can end](ENDINGS.md)).

## Your turn

[evens.json](prove/evens.json) adds the first n even numbers, from 2 on: the result should be n(n+1). Nobody has proved it here. For it, or for a start of your own (`NAME.json` in this folder, `Name` with a capital below):

1. `python3 prepare.py NAME` writes `NameGenerated.lean`. The equations are called after your definitions: `evens_value`, with the body `body_evens`.
2. Copy `SquareProof.lean` to `NameProof.lean`. Change the import, and `Square` in `namespace` and `end`. You need the counterparts of `atZero`, `atSucc` and `valueNat`, and then `everyReturn`. If you speak only of inputs that are numbers, let its input be `.nat n` and use `valueNat` in place of `valueAll`; then `answer` and `valueAll` can go. With several definitions, begin with the one that calls no other. Check with `lean NameProof.lean`.
3. For the body, `rw [f_value, body_f]`, then `simp` with `ev, evs, evArms, evElse, primEvent, orderOf, order`; add `getEvent` and `lengthEvent` for `get` and `length`, and `firstMatch, fitHead, Pattern.fit` for a definition by rules. Help it with facts such as `show ¬ n+1<0 by omega`.
4. If a definition carries a sum along, prove more than you need: for every start value s the result is s plus the rest. Then `induction n generalizing s`. If n falls by more than 1, use `induction n using Nat.strongRecOn generalizing s with | ind n ih`.

## An exercise: the greatest common divisor

[euclid.json](prove/euclid.json) computes the greatest common divisor of two numbers with subtraction alone, as Euclid did. `main` takes the pair apart, `euclid` is the loop:

    euclid(a, b) = if a = 0 then b
                   else if b = 0 then a
                   else if a < b then euclid(a, b − a)
                   else if a = b then a
                   else euclid(a − b, b)

For 15 and 6 it goes through (9, 6), (3, 6) and (3, 3), and gives 3. Now prove it for every pair of numbers a and b: **if a run returns a value, that is a number g which divides a and b, and every number that divides both divides g.** For a = b = 0 that is g = 0, since every number divides 0. In Lean:

```lean
theorem everyReturn {a b v σ k o} (h : Runs program σ (.tuple [.nat a, .nat b]) k o) (hr : o.result=.returned v) :
    ∃ g, v = .nat g ∧ g ∣ a ∧ g ∣ b ∧ ∀ d, d ∣ a → d ∣ b → d ∣ g := by
```

Begin with `python3 prepare.py euclid`; in a new terminal, set `LEAN_PATH` again as above. `euclid` is definition number 1, so its values are `program.value 1 [.nat a, .nat b]`. Lean knows the greatest common divisor as `Nat.gcd a b`. Try it before you open a hint.

<details><summary>Hint 1: where to begin</summary>

Write the five lines above as one equation in Lean, with `if`, `program.value 1` in place of `euclid`, and `some (.nat b)` where it returns b. It takes the place of `atZero` and `atSucc`. Go through the cases with `by_cases` before you call `simp`.

</details>

<details><summary>Hint 2: what gets smaller</summary>

In one call a stays, in another b. So neither will do for an induction. What falls in both?

</details>

<details><summary>Hint 3: the mathematics</summary>

If d divides a and b, does it divide b − a? And if a is less than b, and d divides a and b − a, does it divide b? So what happens to the common divisors when a call is made? Lean has this as two theorems already, `Nat.gcd_sub_self_right` and `Nat.gcd_sub_self_left`: ask `#check` what they need.

</details>

<details><summary>Hint 4: the induction in Lean</summary>

`induction hs : a+b using Nat.strongRecOn generalizing a b with | ind s ih`. Then `ih` takes a smaller sum, a proof that it is smaller (`by omega`), the two numbers that have it, and `rfl`.

</details>

One solution is [EuclidProof.lean](prove/solutions/EuclidProof.lean), with some 30 lines of proof. `lean solutions/EuclidProof.lean` checks it after `prepare.py`. Yours is right if Lean accepts it, the statement is the one above, and `#print axioms` names none but the three usual ones. The statement says nothing about a run that is stopped; that enough allowance exists is the theorem `enough` there.

Larger proofs of this kind: [programs of the shelf](../../reference/lean/E3-shelf/README.md). `python3 docs/start/prove/check_page.py`, in the folder `LoomLang`, runs the commands of this page and compares what they print, the Lean lines, the names and the links; it can't check the sentences.
