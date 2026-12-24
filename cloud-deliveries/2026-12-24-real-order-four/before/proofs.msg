Prove what the yes of programs 06, 08, 09 and 10 of the shelf means

A new folder, reference/lean/E3-shelf, that the checks of E3 don't build. Its
README says what is proved of each program, on which inputs, and what is not.
checks/check.py builds it, audits the axioms, compares the programs with the
shelf's files and lets the kernel read all again; with --faults it plants
faults. In LoomE3/Programs/Pell.lean two definitions and five theorems are no
longer private. The list of theorems has the four programs. Edition 3 is
unchanged.

Co-Authored-By: Claude <noreply@anthropic.com>
