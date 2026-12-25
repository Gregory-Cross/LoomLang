# 1. Before opening the folder

Written 2026-12-25T03:26Z, before any file of the delivery was opened. Known then: only the
wording of the task (a theorem about compiled programs, suppositions about the runtime, a proof for
rules that match nothing, a join with a file reader, a checking program, planted faults).
Everything here is INFERENCE from what such theorems usually are.

## What a careful stranger has to be told

1. **Which object the theorem speaks of.** The text the compiler wrote, a syntax tree parsed from it,
   or a model of that tree? "Compiled program" may mean a file of C, or a value in Lean. If a reader
   turns the one into the other, is the reader proved, tested or trusted?
2. **For which programs.** All programs, all that pass a check, or a finite list? If a list: how long,
   who chose it, and does it hold the constructs that are hard?
3. **What "agrees" means.** Same final carrier? Same steps in the same order? Same status? Or only: if
   the compiled run ends well, the reference semantics allows that result?
4. **The direction.** "Whatever the compiled program answers is allowed" (soundness) is not "it finds
   an answer whenever there is one" (completeness), and neither says that it ends.
5. **What is supposed of the runtime.** Each supposition by name, in words, with the C function it
   describes, and how anybody knows it: proved, tested, or read.
6. **That the suppositions can hold together.** A theorem from contradictory suppositions says nothing.
   One exhibited runtime that meets all of them settles it for Lean; it doesn't show that the real one does.
7. **What lies outside.** The C compiler, the machine, memory running out, integer width, undefined
   behaviour, threads, the operating system, the shipped binary.
8. **What the proof rests on.** The axioms, the version of Lean, whether `native_decide` or
   `sorryAx` occurs, and which program judged that.
9. **What ties the theorem to the repository.** A file can change after the proof. What notices it?

## Where such statements promise too much

| Usual words | What is often true | What I'll look for |
|---|---|---|
| "The compiler is proved correct" | These outputs, as read by us, meet a relation | A quantifier over programs or a list |
| "The compiled program does what the source says" | *If* it ends with success and *if* the runtime behaves | Refusal, stop and exhaustion: are they covered or left out silently? |
| "The runtime does X" as supposition | True in the states the tests reach | Full buffers, zero lengths, an earlier failure, aliases, a repeated call, counters at their maximum |
| "No assumptions beyond Lean's axioms" | The suppositions are fields of a structure and so don't show as axioms | `#print axioms` is silent on them; the page must list them |
| "Weaker suppositions" | Weaker in one clause, stronger in another | A machine-checked implication from old to new |
| "A supposition was dropped" | It moved into a definition | Compare definitions as well as fields |
| "Rules that match nothing are covered" | The claim holds emptily when nothing fires | Does the conclusion say that the reference has no firing either? |
| "Checked from the file" | The reader ran on one copy of the file | Is the text in the theorem the text in the repository, byte for byte? |
| "All faults were caught" | Caught for some reason, such as a build error | Which check refused, and for the reason named? |

## Expected answers, fixed now

- A supposition with "for every state" and no invariant is the likeliest to be false. I look there first.
- In a theorem on empty matches, the likeliest gap is a hypothesis which says already that nothing matches.
- In a join, the likeliest gap is that the two sides speak of different programs, tied by a test instead of a proof.
- Copied checks drift. The sound remedy is one file, or a test that compares the copies and fails.
- A visitor who reads "theorem" and "compiled programs" in one sentence will believe that the compiler is proved.
