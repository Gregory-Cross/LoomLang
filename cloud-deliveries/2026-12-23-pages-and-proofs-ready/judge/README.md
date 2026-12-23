# What the session that joined both parts ran itself

SOURCE, all of it.

- `Judge.lean`: the claim about the remainder by two, written out in full without `Behaves`, `Returns` or `Solves`, and proved from `solves`. Result: `judge.log`, three axioms, no error. With the price one higher Lean refuses it: `judge-plant.log`.
- PROOFS.patch on a clean dcb7e119: builds from nothing with Lean 4.34.0, no warning. `leanchecker` over all files of `LoomE3`: exit 0.
- **Newest main.** While this work ran, main went on to f2d9b04. Both patches apply there one after the other, without a conflict. `newest-main.log`: build and the folder's checks quotes, pins, build, compare all pass there with both patches in. The 13 sets give 936 runs, all PASS. No link is broken. `faults.py` and the walk through every printed command were run on dcb7e119 only.
- The two programs of the second reader, and three starts with a `case_of` inside a call, a tuple and a case: `../part-one/checks/readers/runs.txt`.
- Runs that use up the memory (nested pairs, 20 to 60 deep; a recursion without end): the Linux script says `No answer:`, as the page says.
