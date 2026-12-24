# Is the cure of the proofs' checks enough? No; now it is, for what is listed here

SOURCE, run here with Lean 4.34.0, unless marked. [attack.py](checks/attack.py) plants each way in copies of `reference/lean/E3` and `E4` and runs their check 3 (`checks/build.py`) whole. Each plant is a theorem 1 = 2 that Lean builds without a warning.

| | How the falsehood comes in | Check 3 of after-the-freeze | Now |
|---|---|---|---|
| 0 | nothing planted | pass | pass |
| **1** | **a proof file brings its own `run_cmd`, the command with which the audit looks. It prints the lines that `build.py` wants to read and looks at nothing. Behind it an axiom** | **pass, E3 and E4** | stopped: "the file LoomE3.T has the axiom LoomE3.trick" |
| **2** | **a proof with a hole (`sorryAx`, added by a command, its word and its warning hidden) under a name outside `LoomE3`. The audit asks only names inside** | **pass, E3 and E4** | stopped: "Elsewhere.no rests on the axiom sorryAx" |
| 3 | the lie in a definition marked *partial*, or *unsafe*, which `leanchecker` passes over; the next file uses it | stopped by the kernel: "safe declaration must not contain partial declaration" | stopped |
| 4 | past the kernel, in a folder that is a link, so that the list of files made by Python hasn't got it | stopped: `leanchecker LoomE3` takes every compiled file whose name begins so | stopped |

**Why 1 and 2 got through.** The audit is a Lean file that imports the proofs. Importing them also brings their commands, so a proof file can change what the audit does. `leanchecker` doesn't mind an axiom. The older cure stood inside that same audit.

**The cure** (series 13): `build.py` of both folders runs `E3/checks/Fingerprint.lean` as well, which was there already for the shelves. It imports Lean alone and reads the finished files as data, so nothing of theirs runs. It refuses any axiom in any file, any file of a foreign folder, and any theorem or definition, whatever its name, that rests on more than Lean's three axioms. Both ways are now planted faults in both `faults.py`.

**Did another check stop 1 and 2 before?** In E3 check 5 does (tried with 1), but the older INSTALL.md didn't run it. E4 has no check 5, and its checks 7 and 8 are Lean files beside the proofs like the audit (INFERENCE that they can be silenced in the same way). The guard of `E4-shelf` sees only files that the shelf's proofs import.

**Is a published theorem in doubt? No.** The new search ran over everything that is there: no axiom, no hole.

**What no check stops**, as the README of `E3-shelf` says: a proof file can run any code while it is built, so it could also change compiled files or Lean itself. A changed `lakefile.toml` can bring files from elsewhere, and a changed `lean-toolchain` another Lean (the second is my addition; INFERENCE). Whoever takes proof files from strangers builds them on a machine that is then thrown away, and reads each new file for `run_cmd`, `elab`, `macro`, `syntax`, `notation` and `instance`.
