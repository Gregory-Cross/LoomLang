# How a proof file could make the check say yes to a weaker statement

Written 2026-12-24T12:41:40Z, before I opened pins.patch or guard-final.patch. Pushed before them too.
**Not blind:** I had read REPORT.md of the second reader and of the proofs-go branch. They name: an instance, a notation, a macro that skips the examples, a string that hides `implemented_by`, a reader of programs in the proof folder, a scoped instance, `@[init]`, a proof file that defines `Reader.read`, and the audit changed on the disk. Those are marked (read). The rest is mine. All INFERENCE until planted.

"The pin" is an `example` in `checks/Audit.lean`. The audit imports `Shelf`, so whatever a proof file leaves in the environment is there when the pin is read.

## 1. The text of the pin gets another meaning

1. An instance of `Dvd Nat`, `LE Nat`, `HMul`, `OfNat`, `Membership`, `GetElem?`, `Coe` (read, in part). A scoped or `default_instance` one is the same way.
2. A notation or macro for `∣`, `≤`, `∃`, `↔`, `List` (read), or a `term_elab` on a kind of Lean's own syntax: nothing in the text of the pin changes.
3. **A name nearer than the meant one.** The audit has `open LoomE3` and opens six namespaces. A proof file that defines `LoomE3.ShelfPrime.Nat`, `ShelfCode.List`, `ShelfPlanar.distance` or an `export` takes the short name away from the meant one. No instance, no notation.
4. An `@[app_unexpander]` or a delaborator: changes only what is printed, so only a check that compares printed text.
5. `@[reducible]`, `@[simp]`, `@[macro_inline]`: can make a pin pass that shouldn't elaborate, but the statement is still the one that is written. No harm.
6. An auto-param or an `outParam` default in a proof file's own definition: the pin that doesn't name it doesn't see it. (An old fault, noticed today.)

## 2. The pin isn't checked

7. A macro or `command_elab` for `example` that does nothing (read); one for `run_cmd` or for `theorem`; one that closes the file early (`#exit`).
8. An option set from an `initialize` (`debug.skipKernelTC`, `warn.sorry`) or a linter that swallows messages.
9. `@[init]` or `initialize` code that runs at import and ends the process with exit 0, or prints the lines that `check.py` looks for (read: `@[init]`). **check.py believes text**: "axioms: N theorems" and "program: X is that of the theorems" are only strings.

## 3. The pin is right, and what it names is weaker

10. A definition of the folder that no pin explains: `GoodRows`, `Least`, `Walk`. The audit pins the ones it names today; a new one nobody has to pin.
11. A definition of `../E3` (`Runs`, `Returns`, `Program.enters`). Out of reach for a file of this folder, unless it lies there: `lakefile.toml` could take another `../E3`.
12. `@[implemented_by]`, `@[extern]`, `@[csimp]`, `unsafe` (read): the program that is compared isn't the one that is proved about.
13. The module name. `Shelf` may hold a module called `LoomE3.X`, or one called `Lean.X`/`Init.X`: the axiom count skips every module whose root is neither `Shelf` nor `LoomE3`, and `leanchecker` gets only `Shelf/**`. An axiom there is still found through `collectAxioms`; a theorem past the kernel isn't.
14. A theorem that went in past the kernel: the audit believes the environment. Only `leanchecker` sees it, so it must read **every** module that a pin's proof uses, and those of `E3` too.

## 4. The check itself

15. Code that runs while a proof file is built (`run_cmd`, a macro, an `elab`) can write any file: the audit, `check.py`, an `.olean`, the shelf's `program.json` (read, in part). In a copied folder the originals are safe, the check's answer isn't.
16. A file that isn't built: a proof file that `Shelf.lean` doesn't import is counted by nobody, and nothing says so.

## What no check inside Lean can notice

- **9 and 15**: whoever runs in the same process, or before it on the same disk, can answer in the check's place. Every report from inside is only text.
- **14**: a kernel that was asked nothing can't complain; the audit must be told by another process.
- **1, 2, 3 and 7** *can* be noticed inside, but only in an environment that the proof files haven't prepared: the statement must be read before their signs, instances and names are there, and then compared as a finished term.
- **10**: no check at all notices it. A reader must.

## The shorter way that I would try

A second process with only `../E3` and the definitions of the folder reads the pins and writes each as a finished term. A plain reader of the `.olean` files, started from Lean's own library alone, reads the constants of the proofs as data, runs none of their code, and compares term with term. It never loads a proof file's signs, instances, macros or `initialize`. That is 1, 2, 3, 7, 8, 9 and 12 at one stroke; 14 stays with `leanchecker`, 15 needs the check to run from a copy that the build can't write.
The price is that the pins must not name definitions that live in proof files, or that those are read as data as well.
