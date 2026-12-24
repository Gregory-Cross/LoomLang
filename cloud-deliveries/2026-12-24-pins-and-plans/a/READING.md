# A. The guard and the pins

SOURCE, read or run here on Linux with Lean 4.34.0, one thread for each build, unless marked. Base: main at 8ba9ad83, way A, `words.patch`, `guard-final.patch`, `pins.patch` (tree of `reference/lean`: `4d6647da`, as its author says).

**Verdict: `guard-final.patch` PASS; `pins.patch` PASS only together with [names.patch](names.patch).** The idea is right and does what it says about signs. But four of my wrong files got a yes. `names.patch` closes them as planted: 5 lines more in the audit, 5 in `check.py`, and four planted faults. **It needs a reader who isn't me.**

[MY-LIST.md](MY-LIST.md) was pushed before I opened either patch. It wasn't blind: I had read the author's report.

## Line by line

| `pins.patch` | Right? |
|---|---|
| `importModules` without extensions | yes. Lean's own text says that initializers are run only with `loadExts`. So no notation, instance, macro, elaborator or `init` of a proof file acts in the audit |
| `bring`: definitions whole, theorems as statements, each constant after those it uses | yes. The kernel checks each definition again. Unsafe, partial and private ones only if something uses them |
| `reach` and the axioms | yes; also an axiom that is private in a file with `module` |
| "a proof file takes a name that Lean or this file has" | **not enough**, see 1 and 2 |
| the programs compared by the kernel | yes, and better than printing both |
| the search for eight words is gone | right for all but one: `skipKernelTC` in `Shelf.lean`, see 3 |
| `smartUnfolding` off, one proof written anew | needed; no statement changes |
| "What a proof file does to the disk ... is not looked for" | honest, see 4 |

## The four that passed

1. **A name that reads as a field.** The pin says `ShelfDouble.program.enters none x = ...` and means the edition's `Program.enters`. If a proof file defines `LoomE3.ShelfDouble.program.enters`, Lean takes that. Then "the edition lets every start of 06 in" is proved by `rfl` and says nothing. All ten pins on `enters` are open to this.
2. **A short name.** With `open LoomE3`, the audit's `Pell.start` means `LoomE3.Pell.start`, unless there is a `Pell.start` outside: for a name with a dot Lean takes the exact one, without a word. With another first state, "a right certificate for 10 gets a yes" was proved from an impossible premise. (Without a dot Lean says "ambiguous", so that is noticed. Lean's own `List.range` can't be taken away.)
3. **A false theorem in `Shelf.lean`.** `leanchecker` got the files under `Shelf/`, not `Shelf.lean` itself.
4. **A proof file rewrites the audit** while it is built. The author knew it, INFERENCE; now it is run: passes.

1, 2 and 4 pass with the older guard's method too (INFERENCE, by reading: it reads the pins with the same names). None of today's files does any of this.

`names.patch`: a proof file may not define a dotted name outside `LoomE3` that ends a name of `LoomE3`, nor give a definition a name that reads as a field of the type it has; `Shelf.lean` goes to the kernel too; the sources, `../E3` and the examples must be the same before and after the build. **Still open:** code that runs in a build can also change a compiled file, or Lean itself. Only a build on a machine that is then thrown away, checked elsewhere, would close that.

## The runs

| | pins | pins and names |
|---|---|---|
| from nothing, one thread | passes, 5 min 22 s ([log](logs/fresh-pins.txt)) | passes, 6 min 34 s ([log](logs/fresh-names.txt)) |
| the folder's own faults | 42 of 42, the author's run; mine: NOT RUN alone | [46 of 46](logs/faults.txt), the 42 among them |
| my wrong files, [plants.py](plants.py) | **four pass** ([log](logs/second-and-pins.txt)) | all noticed ([1](logs/mine-1.txt), [2](logs/mine-2.txt)) |
| my honest files | 14 pass, 1 refused | the same |

Other work ran beside these builds, so the times are upper bounds. After the run of the 46 I narrowed one rule by one condition; its fault was run again as `w-field`. In my own files the kernel read only the changed modules again.

**Wrong files:** a false theorem past the kernel in `Shelf.lean`, and one in `Difference.lean` as a control; a name that reads as a field; two short names; `attribute [instance]` on a plain definition (here a warning of the build stops it first); `sorry` with its warning turned off; `native_decide`; an axiom private to a file with `module`; a module that ends `leanchecker` with exit 0 when it is loaded (`leanchecker` doesn't run it); a proof file that rewrites the audit.

**Honest files that pass:** the unchanged folder; a nested type; classes with defaults; a quotient; a choice with `Classical`; `unsafe` with `implemented_by`; private names; arguments with defaults; equations of Lean's own functions; `deriving ToExpr`, and `Hashable, Ord` for a type of `../E3`; a file with `module`; `partial_fixpoint` and mutual recursion; an own `LoomE3.List.range`. **Refused:** a helper called `same`, since the audit has one ("has already been declared"). A nit: the reason is plain, and a rename helps. My first rule refused two of these files too; that is why it is narrower now.

## A shorter way?

**Yes, and it is written already:** the fingerprints of the guards-last-lines branch. A second process imports Lean alone, reads the finished statements and all definitions under them as data, and compares a SHA-256 for each theorem. That branch couldn't run it with Lean. I did:

- The unchanged folder: 38 theorems, 0 moved, 5 s.
- It notices every wrong file of mine that weakens a statement: the field, the short name, the attribute, and also the rewritten audit, which it doesn't read for its meaning. It says nothing of the ways that touch a proof only (an axiom, `sorry`, the kernel). Those stay with the audit's search for axioms and `leanchecker`.
- It needs no rule about names, signs or instances, so there is no next hole of that kind.

What it doesn't do: say what a statement means. A number that moves is written anew after somebody has read, and what they read are the pins. So:

**PROPOSED, my lean: both, the fingerprints as the guard and the pins as the text to read.** `fingerprints.patch` applies after `names.patch` but for two lines of `E3-shelf/README.md` to merge by hand; the whole check of the four together passes (audit, 0 moved, 46 files by the kernel). If only one goes in, take the fingerprints with the older audit. Price of pins and names beside them: some 70 lines net and a few seconds, and a rule for proof files about names.

**A warning (INFERENCE):** `fingerprints-and-guard.patch` of that branch holds the guard as first delivered, without the line that builds `LoomE3.Decode`. The second reader showed that this fails from nothing. Take `guard-final.patch` in its place.

NOT RUN: Windows; `check.py --faults` with fingerprints; a proof file that changes a compiled file; unification hints.
