# 7 · after-the-freeze at 70ab9a5

SOURCE. **Its series fits both forms.** No file is in both. `apply.py --rehearse --owner all` went through with the second form in place of the first, all twelve and all nine, in 10 s ([log](results/after-the-freeze.txt)). For that, two entries of its `plan.json` must name this branch and commit; without `--rehearse` nothing changes.

**`linux-compile.py` doesn't tell a visitor plainly what happened, in neither form.** It compares while both run and stops at the first other byte, so it never gets to the exit. [One start](checks/deep-560.json) that needs more open calls than the 536 that fit ([log](results/linux-compile.txt)):

| | It says today | With the patch |
|---|---|---|
| first form | `DIFFERENT. 136164621 bytes agree before the first difference`, compiled exit -9 | `BROKEN OFF: no room for more, stack guard. 136164621 bytes agree` |
| second form | the same `DIFFERENT`; behind it, if the program ended before it was stopped, `exit 3 … m1 child: stack guard` | the same as above |

`DIFFERENT` is wrong: the edition calls such a run incomplete. Edition 3 has it too.

**PROPOSED, two patches on top of after-the-freeze**, for both forms: [1-script.patch](visitor/1-script.patch) (script and test) and [2-page.patch](visitor/2-page.patch) (half a sentence in COMPILE.md; only if the owner's `g` is in, which brings that page). The idea and nearly all lines are from `cloud-2026-12-24-many-compilers`, patches 1 and 2, which bring `--cc clang` too. **If those go in, leave mine out: they touch the same lines.** It goes by the line and not by the exit, since edition 3 keeps 0.

Tried: `linux_compile_test.py` with the evaluator, `All passed`, four new cases; with the old script two of them fail. `check_pages.py`: 162 as printed, 0 not.
