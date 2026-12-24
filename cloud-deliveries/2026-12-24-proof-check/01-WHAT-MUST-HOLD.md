# What must be true before a listed theorem is really proved

Written before any of the checks was opened. INFERENCE from how Lean 4 works, unless marked otherwise.

Words. The *kernel* is the small part of Lean that decides whether a term has a type. A *constant* is one named
definition, theorem or axiom. A *compiled file* (`.olean`) is a memory image of the constants one text produced, with
extra tables beside them (notations, the compiled-code table, tables of axioms found). An *environment* is the set of
constants in force at one moment. *Core* is Lean's own library as delivered: `Init`, `Std`, `Lean`.

A listed theorem T with statement S is really proved when all of these hold.

## About the logic

**K1. Kernel, every constant.** Each constant that T reaches, through statements and through bodies, was accepted by
the kernel in an environment that holds exactly the constants before it. An `.olean` is no evidence of this: Lean loads
it without checking, and a text can put a constant into an environment without the kernel (`addDecl` with
`debug.skipKernelTC`, `Environment.addDeclCore` with checking off, or a hand-made file).
**K2. One name, one constant.** All files taken together have one meaning for each name. Two files that were each
right with their own `A` prove nothing together when the `A`s differ.
**K3. Inductive sorts are remade.** Constructors, recursors and their computation rules are not taken from the
file but produced again by the kernel from the declaration, and then compared. A false recursor rule alone gives 1 = 2.
The same goes for the four quotient constants.
**K4. No ring.** The order of checking is one in which no proof uses itself, directly or over several files.
**K5. The bottom is Lean's own library.** The first environment contains only core, unchanged, and core is the one
delivered with the pinned Lean. A project file that brings its own `Init.Something`, or stands before core on the search
path, moves the bottom.

## About the axioms

**A1. Axioms are found by walking the constants the kernel accepted in K1**, not read from a table or from an answer a
file has stored about itself.
**A2. Only named axioms**: `propext`, `Quot.sound`, `Classical.choice`. The name is not enough: the *statement* must be
Lean's own. An axiom named `propext` that says `False` has the right name.
**A3. No compiled code as evidence.** `Lean.ofReduceBool`, `Lean.ofReduceNat`, `Lean.trustCompiler` and the axiom each
`native_decide` leaves behind are absent. With them the proof rests on the compiler and on any `implemented_by` or
`extern` that puts other code in the place of a definition. `sorryAx` is absent.

## About the statement

**S1. T is a theorem** (or a definition whose sort is a proposition), it is there, and it is not `unsafe` or `partial`.
**S2. S is the statement the page shows.** What is compared must be the constant's own term, printed with every
name in full and no notation, since a file can change a notation, a coercion, an instance or an `open` and so make
`1 = 2` out of what reads as `2 = 2`.
**S3. The definitions under S are the ones the reader was shown.** The kernel says that S follows, never that S says
what we meant. All project definitions S reaches are part of the statement and need to be pinned and read.

## About the files

**F1. All files.** Every compiled file a listed theorem depends on takes part, over the whole import closure, and no
file is passed over because of its name or folder.
**F2. The compiled file belongs to the text.** It was made in this run from the text a reader sees, by the pinned Lean.
Otherwise the theorem may be proved, but from another text.
**F3. The list is the list.** The names checked are those the page publishes: a missing or doubled name is a refusal.

## About the tool itself

**T1. Nothing from the files under test runs inside the judge.** Importing a file with its extensions on runs its
`initialize` code; elaborating a text after `import` obeys its macros and options. A judge written as a Lean text that
imports the files can be made to say anything. The judge reads the files as data.
**T2. The judge's own Lean is the pinned one**, and its search path, environment variables and options are not taken from
the folder under test (`LEAN_PATH`, `LEAN_SYSROOT`, a `lakefile` that sets options or plugins).
**T3. The answer reaches the reader.** The verdict cannot be printed by a file under test, a crash or no answer
counts as a refusal, and nothing can change the files between reading and verdict.

## What is left to trust when all hold

That Lean's kernel, with its arithmetic library, is right about these files; that the pinned Lean download is the
released one; that core's constants are right (or have themselves been through the kernel); the judge's own few lines; the
machine; and, for S3, a person's reading. Building a text runs arbitrary code of that text, so against an author who
*attacks the machine* during the build only a separate clean machine helps: the judge's process must at least start
after the build, from a program the build could not write.
