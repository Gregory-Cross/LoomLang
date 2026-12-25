# Does each step arrive whole?

**Yes.** Nothing that the list says it takes is lost. SOURCE unless marked. The list at `e2562bc2`, all nine yes, on main `24500252`; end tree `427fef25`.

## The frozen files

[checks/frozen.py](checks/frozen.py), my own, takes the tables out of main's two FREEZE.md and compares Git name, SHA-256 and the bytes on the disk.

- 41 comparisons, **0 differ**, with all nine yes, with none, and with my patches on top. A blank planted in edition 3's set and a line in MEMBERS.md: 7 differ.
- *Goes on*: the evaluator's sources, `run.py` and PROGRAM-INPUT.md are as on main. They were changed on main after edition 3's freeze, as its page allows.
- The four Windows images aren't in Git: NOT RUN.

## Step by step

| Steps | Against the delivery |
|---|---|
| 1–15, 17, 19, 20, 23, 24; program 22 | the same patch, byte for byte ([checks/steps.py](checks/steps.py)) |
| 16, 18, 21, 22, 25, 26, 29 | the same lines come and go; only the places moved |
| 27 | one list of digests written anew |
| 28 to 32, the nine questions, the shared pages | compared by line: 40 patches, 22,863 lines. 466 weren't in the end state as they stood; each has a reason (dropped on purpose, or put in place of) |
| the other way | 161 lines of the end state stand in no delivery. All read |

- All fingerprints of the deliveries are there with the same number, but for one that the report names, and 12 of a program that was dropped on purpose. All planted faults are there; two are now covered by a wider one.
- **After every one of the 45 steps** the quick checks were run ([checks/between.sh](checks/between.sh)). At steps 6 to 17 `E4/checks/edition3.py` says no; from 18 on all is well. So don't stop at 6 to 17 with `--until`. The other checks at the steps between: NOT RUN.

## Findings

| | Where | What | Mend |
|---|---|---|---|
| 1 | the list | **The second patch for the judge isn't in**, and no page of the list mentions it. The review of the judge asks for it. It came an hour before the list was done. As delivered it doesn't apply: one line in a list of fingerprints moved | [33](patches/33-judge-22-fitted.patch), fitted |
| 2 | `reference/lean/E4-shelf/README.md`, row of 12 | "exactly the right certificates get it" holds for two of the three answers. For the product, edition 4 has only "a yes is right"; the other half (`product_iff`) is proved for edition 3 alone | 39 |
| 3 | `examples/README.md` | "Is this number a prime? 08, for any below 300": for 8 it only says "not shown" | 39 |
| 4 | the same page | "The prices can't be read off their pages": since question 8 they can, for 09 and 13 | 39 |
| 5 | `docs/start/YOUR-OWN.md`, `EDITION-4.md` | speak only of the programs that their own delivery knew | 39 |
| 6 | `LIST.md` | `git rev-parse HEAD^{tree}` without quotation marks fails in PowerShell. Tried in 7.4 | [INSTALL-PC.md](INSTALL-PC.md) |

Rewordings by the joiner that no document names, all right as I read them: two sentences on page `examples/README.md` (who made 19 and those above 22; "say on their pages what each answer means", which replaced a longer list), "this page" for "these pages" in WRITE.md.
"x⁵ − x − 1 modulo 3 … compiled it runs through" on the page of 12 had no log for this program: tried, true, 87,350,015 equal bytes.
