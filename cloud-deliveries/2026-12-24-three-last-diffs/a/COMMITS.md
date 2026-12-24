# The commits of package A, in order

First three-installs 01, 02, 03, 05, 06, 07, 08 (not 04, and not its 09 to 12). Then, from `a/package` of `claude/cloud-2026-12-24-two-last-readings`:

| Patch | Message | Proved or tested |
|---|---|---|
| 09 | Prove how a run is made of the runs of its parts, for every program | proved |
| 10 | Prove what program 06 of the shelf answers | proved, for every input |
| 11 | Prove that a yes of program 08 of the shelf means prime | proved, for every input |
| 12 | Prove that program 10's yes means the least solution | proved, for inputs of the documented form with a fourth field 0 |
| 13 | Say what is proved of programs 06, 08, 09 and 10, and check it | the check ran from nothing |
| 14 | Add the programs of the shelf to the list of theorems | a page |
| 15 to 19, each if the owner says yes | Say on the shelf's page which programs are proved · Say on the page of program 08 what is proved · Name the authors of the criterion on the page of program 08 · Say on the page of program 06 what is proved · Say on the front page what is proved of three example programs | pages |

The messages are those of the `.msg` files, without their two last lines. None says too much.

One message of three-installs does: 08, "Prove in Lean that program 09's answers are right". PROPOSED instead: "Prove what the three yes answers of program 09 mean, on inputs of the documented form".

**Optional, after 14, once somebody has read it:** [more-pins.patch](more-pins.patch), "Pin the definitions under the theorems on programs 06, 08, 09 and 10 too". It touches `checks/Audit.lean` alone. With it the name of `reference/lean` is `89400136f6073a29adef1c17976b75c09ec8da9c`, without it `b895186a673246e37b7dc69d89dcc13da9ad00f4`.
