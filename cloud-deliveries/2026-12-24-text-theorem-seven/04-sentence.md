# The public sentence

Written 2026-12-25T02:01:28Z. PROPOSED, resting on [02](02-suppositions.md) and [03](03-proofs.md).

## Word by word

| Words of text-theorem-six | The theorem | Verdict |
|---|---|---|
| "programs that the language admits" | a premise. `textcheck4` doesn't ask for it: it accepts a text whose document the language refuses ([02](02-suppositions.md), names) | true; must stay |
| "any number of definitions that call each other and themselves" | `calls_beside`, `rounds` | right |
| "each with one body or with rules of which one fits every call" | a rule with variables only | right; plainer: "of which one takes every call" |
| "of literals, `let`, ... cases and choices" | all forms | right, and more than a visitor needs: it is all of the language |
| "a small checking program" | some 1,300 lines of definitions behind `accepts` | "small" is a matter of taste: leave it out |
| "whose yes is proved in Lean to be enough" | `text_right` is about the function `accepts`. The program is that function compiled by Lean | right; Lean's compiler is believed too, but for the texts that the kernel computes |
| "accepts a C text for a start document with such a program" | `belongs`: program and digest | right |
| "that text is run" | behind six `#define` lines that the bundle puts in front, with edition 4's runtime in its production form | **missing**: "with edition 4's runtime" |
| "on any start, with any allowance and any planned interruption" | for all of them | right |
| "ends with exit 0 and a last line of the kind" | both are needed | right |
| "exactly the payments" | place, visit, row, work, construction of each | right. Not: names of values, activations, digits read |
| **"the balances"** | those behind each payment | **misleading beside "a last line"**: that line's `available` isn't the balance at the end. Say "the balance after each payment" |
| "the end" | value, axis of the refusal, or interruption | right |
| "supposes, by name, 30 things ... that were tried and aren't proved" | now 29 | right |
| "each single payment, with its price and its arithmetic, is right" | `r_step`, `r_call` | right, and the most important words |
| "the checking program reads the document rightly" | not proved in general; joined in [07](07-join.md) | right |

## The shortest true sentence for a visitor

> **Loom compiles a program to a C text. If our checking program says yes to that text, and a run of it with edition 4's runtime ends with exit code 0 and a last line of the kind `public-projection`, then the run made the payments that the language prescribes, one after another, and ended as it prescribes. This is proved in Lean, for programs that the language admits, from 29 stated assumptions about the C compiler and the runtime. The assumptions are tested, not proved. One of them is that each single payment is computed correctly.**

A program with a definition by rules that may match nothing has no text yet, so nothing need be said of it.

## What you must believe, on one screen

| | Why | Could it be less? |
|---|---|---|
| **The 29 assumptions.** 4 about C: the lines run in their order, functions are called and return. 22 about what one call of a runtime function does. 3 about the start: how exit code and last line tell a run from a report | nobody has proved a C compiler or this runtime correct here. Some 20,000 random runs and 223,000 checks of whole states found no breach | yes: a verified C compiler takes most of the 4; a proof about the runtime the 22 |
| **Each payment is right in itself:** price, sum, product, quotient | it is inside one of the 29. The proof shows that the *right steps* are asked for in the right order, on the right values | yes, by a proof about `a1_nat.c` and `a4_nat.c` |
| **The checking program read your document rightly** | it has a reader of its own | nearly done: a neighbour has proved another reader ([07](07-join.md)) |
| **The start that ran was made from your document** | a Python program makes it, with its digest. The compiled program compares only the digest | |
| **The Lean text says what the page of edition 4 says** | a person must compare | no |
| **Lean**: its kernel and three axioms; its compiler too, when you use the checking program | | the kernel alone, for the texts in the folder |
| **The operating system** wrote what it said it wrote | | no |

**You need not believe** the emitter, which made the C text.

**What it doesn't say:** that your program does what you want; that a run ends with exit 0 at all (each limit of the machine may stop it); anything about speed.
