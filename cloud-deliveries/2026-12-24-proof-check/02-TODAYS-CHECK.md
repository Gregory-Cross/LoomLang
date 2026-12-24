# Today's check with series/17, against the page

*Search*: `E3/checks/Fingerprint.lean`, which reads compiled files as data. *leanchecker*: Lean's own replay. *Audit*:
`checks/Audit.lean`, a Lean text that imports the proofs. Read from the text of the checks and of Lean 4.34.0 (SOURCE);
"passes" means planted and run here. The tree: main at `9100b7f1`, the ten patches of last-form, `e3/01` to `e3/05`,
the twenty of third-reader. All 35 apply without a change.

**Verdict: series/17 does not hold.** It closes the case it was made for. In the real folder `E3`, with one file more,
`theorem LoomE3.wrong : 1 = 2` passes check 3 and check 5 whole ([log](logs/series17-E3.txt)). No axiom, no option,
no second file, and the kernel itself said yes.

| | Condition | Today |
|---|---|---|
| K1 | kernel, every constant | **Tested, but on terms as they lie in the file.** Lean notes in each term whether it has open variables; the kernel believes the note. A false note gives 1 = 2. `leanchecker --fresh`, everything from nothing, passes it too |
| | | **In the shelves only their own files are read again**: 1 = 2 taken from a false `../E3` passes `E3-shelf/checks/check.py` whole ([log](logs/series17-shelf.txt)); `E3`'s own check would stop that one |
| K2 | one name, one constant | Partly. Lean lays files together and keeps one of two theorems of one name; the search asks each file for axioms, `leanchecker` reads each file by itself |
| K3 | sorts are remade | Tested for constructors and computation rules. The record of the sort itself (its flags) isn't compared; I found no falsehood that way |
| K4 | no ring | Follows from the order of the imports; nobody tests it in the shelves for the files under them |
| K5 | the bottom is Lean's library | **Taken from a name.** A file counts as Lean's own if its name begins with `Init`, `Std` or `Lean`. A changed `Nat.lcm`, and a file `Std.Evil` with 1 = 2, pass both parts |
| A1, A2 | axioms from what the kernel took, Lean's three | Walked by the search, by *name*. Not from what `leanchecker` accepted: two programs, two readings, and each hole so far lay between the two |
| A3 | no compiled code | Tested: it needs an axiom, and the search sees it |
| S1 | a theorem, and there | Tested for names in a list |
| S2 | the statement the page shows | Tested by fingerprints in `E3` and both shelves. **In `E4` only by a hash of 32 bits**, made in a file that runs beside the proofs |
| S3 | the definitions under it | As S2; **in `E4` by nobody**: `Statements.lean` says so itself |
| F1 | all files | Tested: those of the folder, not those under it |
| F2 | the compiled file belongs to the text | Only with `--fresh`. Without it lake's word is taken |
| F3 | the list is the list | Partly: a removed line shows only in `git diff` |
| T1 | nothing of theirs runs in the judge | Search and `leanchecker`: yes. Audit, `Statements.lean`, `Beside.lean`: **no** |
| T2 | the judge's own Lean and paths | **Taken from the folder**: both run under `lake env` |
| T3 | the answer reaches the reader | Sources are compared before and after in the shelves; in `E3` and `E4` nobody did |

**Why single mends don't end.** The check asks two programs two different questions about the same files: "does each
file follow from its imports?" and "is there an axiom in what Lean laid together?". Each case that passed was a set of files
for which both answers are yes and the theorem is false. As long as the thing that was proved and the thing that is searched
aren't one object, another such set is to be expected.
