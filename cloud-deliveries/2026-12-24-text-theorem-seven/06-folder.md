# The folder reference/lean/E4-text as a visitor gets it

**It can go in, once somebody has read `checks/Judge.lean`.** The patch [folder/E4-text-main.patch](folder/E4-text-main.patch) applies to main e2c7b8b8, adds 1 folder and changes no existing file. The theorem builds and is checked from nothing in 159 s with 2.9 GB; all eighteen texts need 5.5 GB at most, not 12.3. The new check of proofs (the judge) fits and is used.

SOURCE = run or read here (Linux, Lean 4.34.0), unless marked.

## The three questions

| | Verdict |
|---|---|
| Does `21-judge-of-the-proofs.patch` apply to main? | **No.** It is the 21st of a series that isn't on main: `fingerprints.py`, `each_other.py`, `Fingerprint.lean` and the folder `E4-shelf` are missing, and the READMEs and `build.py` of E3 and E4 differ |
| Can its check be used here all the same? | **Yes.** `Judge.lean`, `Export.lean` and `judge.py` need nothing of the series. They stand in `checks/`, byte for byte (git blob equal to that in the patch). `fingerprints.py` isn't in the patch whole, so I wrote my own of the same form |
| When the series comes | PROPOSED: delete the three copies and call `../E3/checks`. The fingerprints here were made by my own rule of joining, so the list must then be written anew |
| Memory | The 12.3 GB came from four files at once. One after another no file needs more than 5.2 GB to build, or 5.5 GB in the judge. `check.py` works so |

## Time and memory (one thread)

| Files | Lines | Build | Judge |
|---|---:|---|---|
| the proof, 12 files (`Chars` to `Kernel`) | 6,317 | 1 to 10 s each, 44 s in all; 1.9 GB | with the next row, 59 s; 2.7 GB |
| `Real`, `Answers`: four short texts | 140 | 21 s, 11 s; 2.7 GB | |
| `Choice`, five texts | in all 250 | 29 s; 2.9 GB | 85 s; 2.8 GB |
| `Called`, three | | 19 s; 3.0 GB | 57 s; 2.8 GB |
| `Twice`, two | | 22 s; 4.0 GB | 67 s; 4.1 GB |
| `Later`, one | | 9 s; 3.1 GB | 43 s; 3.1 GB |
| `Three`, one | | 24 s; **5.2 GB** | 55 s; **5.5 GB** |
| `Ruled`, two | | 16 s; 3.0 GB | 43 s; 3.1 GB |
| the audit | 215 | 16 s; 1.9 GB | |

These single times were taken before the reviewer's change of the suppositions; the whole check and `--fresh` after it. `lake build` with no variable set and several cores: NOT RUN again; the README says to set `LEAN_NUM_THREADS=1`.

## What goes in

| | Size | Why |
|---|---:|---|
| `Text/`, `Text.lean`, `Texts.lean` | 394 kB | the proofs. `Texts` is new: `lake build` makes the theorem and four texts, `lake build Texts` the rest |
| `texts/`, 18 texts and documents | 159 kB | the theorem needs none. `shelf` serves `Answers`; the others show each form once. Small enough to keep all |
| `Check.lean` | 19 kB | kept: the only way to try one's own program |
| `checks/` | 78 kB | new: `texts.py`, `fingerprints.py`, `faults.py`; the judge; `check.py` rewritten; `Audit.lean` with another import |
| `README.md`, `THEOREMS.md` | 16 kB | new |
| **out** | | `Check.lean.orig`, `checks/new.py` (its faults are in `faults.py`; it changed files in place), and from the delivery all of `trial/`, `begins/`, `rules/`, `runs/`: they need a patched tree and are evidence, not proof |

Changes of mine in the `.lean` files of the proof: one comment, in `Source.lean`. All else there is the reviewer's change (29 suppositions, 26 + 3).

## Found on the way

1. **All 18 texts are byte for byte what main's `a1_emit.py` writes** for the documents beside them. That is now the first step of the check (`texts.py`, needs no Lean).
2. `Source.lean` named `compiler/m2/machine/LAYOUT.md` as the source of the rules L1 to L17. **That file isn't in the repository.** The comment now points to the README, which says so. PROPOSED: publish the page.
3. The audit takes part only with `--texts`, since it reads all eighteen programs. The axioms are looked for by the judge in any case.
4. The reviewer's change moved the fingerprints of `text_right`, `model_assumed`, `start_right`, `start_runs`, `whole_starts`, `belongs_right`, `foreign` and all `….right`, and of no `….accepted`: as it should be.

## Planted faults

`checks/faults.py` has 71: the 43 and 19 of before, and a new group of 9 that *build*, which only the judge or a fingerprint can notice. **On the final files 19 were run, and 19 were noticed where due** (`folder/logs/faults.txt`):

| Fault | Noticed by |
|---|---|
| an axiom more; `sorry` with the warning off; `native_decide`; `1 = 2` past the kernel | the judge, each by name |
| **`1 = 2` by a false note in one more file**, the hole of the report on the check of proofs | the judge: "a term with a hole" |
| a supposition more, which the example machine satisfies; a changed definition under a statement; `foreign` with a changed statement; another digest in a text | the fingerprints, each naming the theorems |
| ten of the older ones: suppositions, C's meaning, layout, statement, digest, a driver, two texts | the build, in the file that is due |

The other 52, all older ones: NOT RUN on the final files; each has its old words exactly once in them.

## After a change of a `.lean` file

~~~
bash make.sh TREE [DIFF]      counts the suppositions, writes the fingerprints anew, whole check, patch; 15 min
KEEP=1 bash make.sh TREE      the same without writing the fingerprints: they must agree
bash patch-only.sh TREE       after a change of README.md or THEOREMS.md alone; builds nothing
~~~

`faults.py` holds words of the `.lean` files. If a change touches them, it says NOT PLANTED, and the row must be brought up to date.

## Separate, may be left out

`link-in-README.patch`: one sentence in the row *Proofs* of the main README.md. It is the only change of an existing file. That row doesn't name `reference/lean/E4` either.

## Open

- Nobody else has read `check.py`, `fingerprints.py`, `faults.py`, README.md and THEOREMS.md. The judge has been read by its author only, says its report.
- That `leanchecker` passes the file with the false note is read in the report on the check of proofs, NOT RUN here.
- NOT RUN: Windows, macOS; a machine with really 8 GB; `check.py --texts --fresh` in one go (its parts were run).
