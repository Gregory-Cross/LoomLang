# What a proved program is

*What does it mean that a program is proved, and what do I get from it?*

[Program 01](../../examples/01-add-and-budget/README.md) of the shelf adds 2 to its input. You can try it on 3 and see 5. But you can't try all numbers, and somebody may hand it a list instead of a number. A proof covers all of them at once. It is about the written rules of Loom, by which the program runs, not about the software on your computer; [what you still have to believe](#what-you-still-have-to-believe) says more. This page shows the whole thing for program 01: a sentence, the statement, the proof, and what the computer that checked it said. You need no mathematics beyond x + 2, and you needn't be able to read the proof.

## The sentence

**Whatever you give it: a number n comes back as n + 2, and for anything else the answer is `none`, provided that you allow the run enough. If you allow it too little, it stops and says so. By the rules of Loom it never gives a wrong number.**

A *number* here is 0, 1, 2 and so on. Loom has no others: −5 or 2.5 can't be handed in at all. "Anything else" is a list, for example. `none` is an answer like any other, not a failure: Loom's way to say "there is no number here".

Each run has an *allowance*: how much it may spend, counted in *work* (steps) and *construction* (new values). These are not seconds, and not memory.

## The statement

The same sentence, written for Lean, a program that checks mathematical proofs. It stands in the file [First.lean](../../reference/lean/E3-shelf/Shelf/First.lean), with the program and the proof. First, what the answer should be, for each kind of input:

```lean
def answer : Value → Value
  | .nat n => .nat (n + 2)
  | _ => .none
```

Read: for a number (`.nat`) the number plus 2; for everything else (`_`) `none`. Then what it should cost:

```lean
def price : Value → Pair
  | .nat n => ⟨3 + (addQuote n 2).work, bits (n + 2)⟩
  | _ => ⟨7, 0⟩
```

Read: for a number, 3 work for starting, reading the input and reading the 2, and then the work of the addition, which Loom's price list sets by the length of the numbers (`addQuote`). Construction: one for each binary digit of n + 2. For the input 3 the addition takes 29 work, so in all 32 work and 3 construction. For everything else it is 7 work and no construction: the same 3, and 4 for the attempt to add.

And the claim:

```lean
theorem whole (x : Value) : Returns program x (answer x) (price x) := by
```

`(x : Value)` means: for every input x. `program` is program 01, step by step; another check, `checks/check.py` in the folder `reference/lean/E3-shelf`, compares it with the program's file. `Returns` is one word for two promises:

- If the allowance is at least the price, in work and in construction, the run gives `answer x` and spends exactly `price x`.
- If it is smaller in either, the run stops at the first step that it can't pay. Nothing comes back, and the run names one, work or construction, that was too small. If both are too small for the same step, it names work.

## The proof

These lines follow the claim:

```lean
  have h := program_returns_whole (P := program) (x := x) rfl rfl (computes_prim (computes_loc rfl) computes_lit)
  cases x with
  | nat n => exact h.cast (Pair.ext' (Nat.add_assoc 1 2 _).symm ((Nat.zero_add _).trans (Nat.zero_add _)))
  | _ => exact h
```

The first line puts the run together from its steps: read the input, read the 2, add. Each step has a rule that was proved before, once for all programs. Then two cases: x is a number, or it is something else. In each, what came out of the first line is what was claimed.

You need not be able to follow these lines. If they didn't prove the claim, Lean would refuse them. Somebody who wants to cheat could write commands around them that hide a gap. Against that there is `checks/check.py`, the check of the whole folder: it hands every proof once more to Lean's kernel, the small part of Lean that decides whether a proof holds. **It vouches only for files that somebody has read:** building a Lean file runs code in it, on your computer, and that code could tamper with the check too. So don't build a stranger's file that nobody has read. [Its page](../../reference/lean/E3-shelf/README.md) says how to run it.

## What the checker said

If you want to see it yourself, install [Lean](https://lean-lang.org/install/), which brings the command `lake`, and type in the folder `LoomLang`:

```sh
cd reference/lean/E3-shelf
lake build Shelf.First
lake env lean ../../../docs/start/prove/AddTwo.lean
```

```text
whole : ∀ (x : Value), Returns program x (answer x) (price x)
'LoomE3.First01.whole' depends on axioms: [propext, Classical.choice, Quot.sound]
```

`lake build` checks the proof in First.lean; if a step were wrong, it would end in an error. That the program in it is that of the program's file, these commands don't look at: `checks/check.py` does. The last command asks two things. What was claimed? That is the first line, the same as above. And what does the proof take for granted? These three names are basic rules of mathematics that come with Lean, and most proofs in Lean use them. Any other name there is a reason to ask. `sorryAx` means that somebody left a gap in the proof.

Now change the program in First.lean so that it adds 3, and leave the claim as it is. The proof no longer passes, and no other proof would: for the input 0 the program gives 3, and the claim says 2. If you change `answer` and `price` too, you can prove the new claim, but then it is about another program, and the comparison with the program's file fails.

## What you still have to believe

- **That the statement says what you want.** Lean checks the proof, not whether the claim is worth having. So read the statement; that is why it stands above in full.
- **That the rules are written down rightly.** The proof is about the rules of Loom's edition 3, the version for which this program is written, as [a text in Lean](../../reference/lean/E3/README.md) states them. That text is compared with the program that really runs Loom, on many examples. That isn't a proof.
- **That the program proved is the program in the file.** `checks/check.py` compares the two; that comparison is itself software.
- **That Lean and your computer work.**

The claim says nothing about how many seconds a run takes, how much memory it needs or how long its record gets. And it is about runs that are left alone: if somebody interrupts a run from outside, no answer comes back.

There is a newer version, edition 4. For it the same is proved of this program: the same answers at the same prices ([its proofs](../../reference/lean/E4-shelf/README.md)).

## Go on

The other small programs, 02 to 05, are proved in the same way. For nine larger ones less is proved. Most of these check a claim, such as "this number is prime", and answer yes or no; for all of them but one, 11, it is proved what a yes tells you: [what is proved](../../reference/lean/E3-shelf/README.md). To prove a program of your own: [Prove a program](PROVE.md).
