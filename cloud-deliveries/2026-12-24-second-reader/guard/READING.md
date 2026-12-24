# The guard of the proofs folder, read line by line

**Verdict: return as given; mended here.** With `guard.patch` the folder's check from nothing fails. One line mends that. Four more ways past the check are open besides the notation. A second patch, `pins.patch`, closes these five and the four of the guard by one means.

SOURCE unless marked. Lean 4.34.0, one thread, way A and `words.patch` (tree of `reference/lean` `397b7ccd`). Tree with `guard-final.patch` and then `pins.patch`: `4d6647da395709d428f114f86af2074f9274635c`.

## 1. The guard fails from nothing

`check.py --fresh` with the patch as given ends in `object file ... LoomE3/Decode.olean ... does not exist`, `audit: failed` ([log](logs/fresh-guard-as-given.txt)). The deleted `Shelf/Pell/ShelfAudit.lean` was the only file under `Shelf` that imported `LoomE3.Decode`, and `lake build` builds only what `Shelf` needs. The author's log says "build: passed in 1 s": that folder was already built, so it couldn't show this.
Mend: `lake build Shelf LoomE3.Decode` ([passes, 2 min 49 s](logs/fresh-final.txt)).

## 2. Each part

| Lines | Right? | Needed? | Short? |
|---|---|---|---|
| README: forty-one faults | yes | yes | yes |
| `Shelf.lean`: Shelf10 for ShelfAudit | yes, but see 1 | yes | yes |
| `loadShelf` moves to `Audit.lean` | the same bytes from `def` to its end | yes | yes |
| its comment, "so that no proof file can change it" | **no**: a proof file that defines `Reader.read` is taken before `LoomE3.Decode.read` (`w-reader` passes) | | reworded |
| `import Lean.Compiler.ImplementedByAttr`, `LoomE3.Decode` | yes | yes | yes |
| `isInstance`, but not for `SizeOf` | half: a `scoped instance` in a namespace that the audit opens later isn't seen (`w-scoped` passes) | yes | yes |
| `getImplementedBy?` | half: `@[init f]` also runs another value than the proved one (`w-init` passes) | yes | yes |
| type names `CommandElab` or `TermElab` | half: a macro on `declaration` skips the examples as well (`w-macro` passes) | yes | yes |
| the audit's head: "no proof file has an instance" | too much; `guard-final.patch` names what isn't looked for | | reworded |
| three new faults | yes; all three noticed for the right reason | yes | yes |

## 3. Does it refuse honest files?

Yes, two common kinds. Results of [ways.py](tools/ways.py): [guard](logs/ways-guard.txt), [pins](logs/ways-pins.txt).

| Honest file | Guard | Pins |
|---|---|---|
| a structure `deriving Repr, DecidableEq` | **refused** | passes |
| `instance : Decidable (Binary n r)`, to use `decide` | **refused** | passes |
| `elab ... : term` | **refused** | passes |
| a string with the words `axiom` and `implemented_by` | **refused**, by the older search for words, not by the guard | passes |
| `local instance`; tactic and term macros; `elab ... : tactic`; other strings; `partial`; recursion by a measure; `@[simp]`; mutual types | pass | pass |

## 4. The fifth way

The proposal as written, a file of pins that imports only the definitions, needs the definitions apart from the proofs. INFERENCE: that would split files such as `Difference.lean`, `Double.lean` and `Period.lean`, which hold both; and a notation in a file of definitions would still reach the pins.

`pins.patch` gets the same end without moving a file. The audit no longer imports `Shelf`. It reads the finished constants and adds them to its own file: definitions whole, theorems as statements (their proofs are read again by `leanchecker`, as before). Notations, macros, instances, elaborators, `implemented_by` and `init` stay behind. The reader is compiled before that. The seven programs are compared by the kernel with the shelf's files and no longer run.

- **Cost:** 110 lines added, 57 removed, of them 17 moved. One example has another proof and `smartUnfolding` is off in the audit, since Lean's notes on `match` stay behind too. The audit takes about 4 s instead of 2.
- **Gone:** the three checks of the guard and the older search for eight words. Each is covered: `sorry` gives a warning in the build, an axiom is found by the audit, a proof past the kernel by `leanchecker`, and replaced code no longer has an effect.
- **Faults:** 42. Out: replaced code on a program of 08 that is itself right, which now changes nothing. New: the notation, the scoped instance, the macro.
- **A new rule:** a proof file may not take a name that Lean's elaborator, `LoomE3.Decode` or the audit has; none does today.

| Wrong file | Guard | Pins |
|---|---|---|
| instance for ∣; examples skipped by an elaborator; `implemented_by` behind a string | noticed | noticed |
| notation for ∣; examples skipped by a macro; scoped instance for ≤; `init`; `Reader.read` | **not noticed** | noticed |
| `LoomE3.Nat`, an empty type, in the theorem on 08 | noticed | noticed |

**Still open with both:** a proof file runs code while it is built and could change files on the disk, the audit too. INFERENCE; no check inside the same folder can close that.

## 5. The checks

| | from nothing | faults |
|---|---|---|
| guard as given | **fails** | NOT RUN |
| `guard-final.patch` | passes, 2 min 49 s | [41 of 41](logs/faults-final.txt) |
| then `pins.patch` | [passes, 2 min 55 s](logs/fresh-pins.txt) | [42 of 42](logs/faults-pins.txt) |

1,724 theorems, 45 files read again by the kernel. After the run from nothing with pins I changed one sign in one fault and ran all faults again.

NOT RUN: Windows; `extern` or `csimp` behind a string; `attribute [instance]` on a definition of `../E3`; unification hints; a wrong file for each of the seven programs.
