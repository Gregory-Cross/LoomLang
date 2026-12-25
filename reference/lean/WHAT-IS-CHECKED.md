# What "proved" rests on here

One page for the five folders beside it: [E3](E3/README.md), [E4](E4/README.md), the proofs on programs, [E3-shelf](E3-shelf/README.md) and [E4-shelf](E4-shelf/README.md), and the proof on the C texts of compiled programs, [E4-text](E4-text/README.md).

**We check**, each time `checks/build.py` or `checks/check.py` runs:

1. *Every proof, once more, from nothing.* One program writes the compiled proofs out as plain text. A second one, the judge (`E3/checks/Judge.lean`), builds each declaration anew from this text and gives it to Lean's kernel, the small part of Lean that decides whether a proof holds. What we use of Lean's own library goes the same way.
2. *No assumption* but Lean's three usual axioms: `propext`, `Classical.choice`, `Quot.sound`. Nobody else may use a name of Lean's library.
3. *No listed statement has changed unseen*, nor any definition under it. For each there is a fingerprint, a SHA-256.
4. *The checks themselves*, by two commands of their own in `E3/checks`, to be run when a check changes: `false.py` gives them small libraries with something false in them, `texts.py` false texts. Each must be refused for its own reason, and the honest ones must pass.

**We trust**, that is, no check of ours would notice an error in:

1. Lean's kernel, with its fast arithmetic;
2. the Lean that was downloaded, its library included. The version is compared with `lean-toolchain`, the files with nothing;
3. the judge and the Python around it, a few hundred lines that you can read;
4. the machine, and SHA-256;
5. whoever read the statements when the fingerprints were written. A fingerprint says "as on that day", not "right";
6. that the Lean text says what the pages of the editions say. That is compared on many runs, not proved;
7. for E4-text alone: [29 stated assumptions](E4-text/THEOREMS.md#6-the-suppositions-in-groups) about C and about Loom's C library. They are premises of its theorems, no axioms, so none of the checks above lists them. They are tested, not proved.

**We don't trust**: the compiled files, the tool that builds them, the program that writes them out as text, or the order of anything. If one of them lies, the judge refuses, or the theorem is true all the same and its fingerprint shows what it says.

**One limit.** Building the proofs runs code from the proof files, on this machine, before the judge starts. Such code could change Lean itself. If you don't trust the author, build on one machine, carry only the text to another, and judge it there.

**Nothing here speaks of** the evaluator or of the compiler as a whole. Of compiled programs only E4-text speaks: of a single C text that its checker has accepted, and only under those assumptions.
