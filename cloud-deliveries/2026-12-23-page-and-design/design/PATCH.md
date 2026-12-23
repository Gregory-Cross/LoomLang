# The patch to DESIGN.md

SOURCE · Base: commit `93fdc265`, `docs/design/DESIGN.md`, SHA-256 `fee84f03000032ef0308749b10e16b89710a7665009dae3f3876ae8db5f2713d`. After the patch: `4908aaf280ff4173e9d11bfbddb1d79f7b85a8b9f5cd44fc77cad9ec110a0de2`. DEC is `docs/design/DECISIONS.md`. DEC is a register. The owner records behind it are not public, so I could not read them (NOT RUN).

## What goes in

| # | DESIGN line | Change | Decision, with its words | Why there |
|---|---|---|---|---|
| 1 | 1226, §8.8 | The form of the whole document is checked first. A badly written field is always an input error, also in an unused declaration. The order of reporting two faults stays open. | DEC 878: "A badly written field in an admission document is always an input error, checked before anything else is judged." DEC 876: "which one is reported first stays open in the design". | §8.8 already lists which questions about reports are open. |
| 2 | 1526, §10.9 | The count of values still held at the end of a run, in a record of its own. One detailed cleanup recording for each new kind of cleanup. | DEC 874: "Every compiled program reports, in a separate end-of-run record, how many values it still holds; zero means cleaned up." DEC 875: "one detailed cleanup recording per new kind of cleanup, while every test still matches the answer key". | §10.9 is about counted boxes. |
| 3 | 2228, §19.3 | The provisional depth limit of milestone 2. | DEC 879: "a fixed provisional limit on the depth of compiled recursion, named in every build's manifest, and revisits it later. The separate depth policy of DESIGN.md §19.3 stays open." | The same paragraph lists the depth policy as open. |
| 4 | 2815, list of open questions | The question no longer asks which C compiler and version. It keeps the settings, maps and linker. | DEC 877: "GCC 16.2.0, the version M1 already uses, answers the open C compiler question of DESIGN.md §19.3 for now." | §19.3 has the answer. The list still asked. The contributor missed this one. |

Each new sentence stands after the last mark of its paragraph. So its `[decided]` cannot cover older proposed text. No line is added or removed, so no line number moves.

## Checks

- `git apply --check` on `93fdc265` passes, and on a scratch copy the patch gives the hash above. Applying it a second time is refused (control).
- 3,025 lines before and after, LF only, four changed lines.
- No file of the repository contains the SHA-256 of DESIGN.md. `compiler/check_pins.py` binds `DESIGN-TEXT-R20.md`, not DESIGN.md. No program found in the repository reads DESIGN.md. Four Python and OCaml files only name it in comments.
- Line numbers: DECISIONS.md (16), FRONT-PAGE.md (26) and compiler/VALUES.md (4) link to lines of DESIGN.md. This patch moves none. Some of these links were wrong before: DEC 879 names line 2204 for §19.3, which is at 2223, and the link to line 1044 for §7.8 misses too. Descriptor E3 also names lines, but of the older commit that E3-a states.
- NOT RUN: `compiler/check_pins.py`.

## The contributor's patch, piece by piece

| Piece | Follows from a decision? | Disposition |
|---|---|---|
| Form first, §7.1 | Yes, DEC 878 and 876 | Kept, reworded, moved from "Signatures" to §8.8 |
| Live count and cleanup recording, §10.9 | Yes, DEC 874 and 875 | Kept, closer to the recorded words |
| Output counts of the frozen G2, §15.9 | Yes, DEC 896 | **Dropped.** It is a rule for reading one frozen test result. It already stands in `compiler/m2/OPEN-ITEM.md`, where DEC 896 points. In DESIGN "G2" means something else (line 2435). |
| Depth limit, §19.3 | Yes, DEC 879 | Kept, moved into the paragraph on the bound |

**The contributor's file must not be applied as it is.** It has no context lines. Plain `git apply` accepts it without an error and puts all four paragraphs at the end of the file, at lines 3026 to 3033. I ran this. With `--unidiff-zero` they land where they were meant. The fourth then runs into the next paragraph, since a blank line is missing.

## Decided, but not yet in the register

The task names newer decisions of the owner: seven operations in one edition; digits read as ranges; a computed zero is a value like any other, and only the zero in (0, n) is a standing constant; the exact price of division; quotient and remainder as one operation, and no negative remainder for integers. **DECISIONS.md has no row for any of them.** Its newest rows are of 2026-12-21. So they are not in the patch.

No line of DESIGN.md contradicts them. Line 1967 already says that arithmetic builds a natural even if zero is in the pool, and that only the tuple is new when the divisor is zero. Lines 1865 and 2065 already have `divmod` as one operation.

PROPOSED · First the rows in DECISIONS.md. Then these additions, each naming its record:

- After the rule for `divmod(a, 0)` in §16.6: "Quotient and remainder are one operation. For integers the remainder is never negative."
- In the price table of §15.12: "Divide, positive divisor, a ≥ b: a+b+R+T+γ, with B = b+1, K = a−b+1, R = a+4, T = B+8p, γ = 2B+2K(3B+1)+2b+3. Construction 3+bits(q)+bits(r)."
- In §15.9: "From the edition with the seven operations on, the record of that profile shows the digits that were read as ranges."
- In §15.11, line 1967: mark the sentences on the computed zero and on division by zero as decided.

DESIGN.md also cites three owner records that the register lacks: `owner-record-2026-11-25-design-r6-shortfall.json` (line 1948), `owner-record-2026-11-29-math3-leans-take-all.json` (line 1973), `owner-record-2026-12-22-memory-and-unit.json` (line 2007).
