# Does the whole gate refuse a driver that goes past the carry on one way?

**Verdict.** Image changed, assembly not (case a): yes, refused more than once. Assembly and image changed together (case b, as if the compiler had
written the wrong branch): **no**. SOURCE: before the repair `check_image.main` said MATCH. `checked_driver` was the only check that could see it.
The repair closes this and the demonstrated neighbours. Two limits stay open (addresses and arguments; work left out before a payment).

**How it was run (SOURCE).** Start `pass-on`, all seven units built and linked to a Windows image with GCC 13.2 for Windows (Ubuntu's package, unpacked in
`mingw/` here only). `whole_gate.py` runs the real `check_image.main`, `edition` with every hash, `finish`, `parse_map`, `link_bytes`, `collect`,
`compare_source`, `check_unwind`, `control_edges` and every `planned_*`. Stand-ins: `decode` is a copy of the unit loop of `compare_production`; objdump's
text is respelled as dumpbin's; the reader took program, m1_nat, m1_runtime and live (in the others 13.2 writes sections that the loop has no place for).
One more flag, `-mmemset-strategy=libcall`, since 13.2 else clears a frame by `rep stosq`, which the reader refuses.

| Check (paths under `compiler/`) | a | b | Basis |
|---|---|---|---|
| Hashes of image, manifest, report: `m2/machine/production_profile.py:60,72,87,128`, `m1/machine/machine.py:310` | sees, unless made anew | no | SOURCE; 128 (`decide`) INFERENCE |
| Units regenerated from the start: `production_profile.py:71-72,89-103`. It compares C, not what the compiler made of it | no | no | SOURCE |
| Build report: `m1/machine/production_build.py:189` (`validate`): tools, commands, the .s and .o by hash. It trusts the compiler | hashes | no | INFERENCE |
| Linked bytes against the object: `m2/machine/reader/production_assembly.py:223` | sees (`range byte`) | no | SOURCE |
| Decoded instruction against the assembly: same file, `:225` and `compare_source:427` | sees, also with object and map changed | no | SOURCE |
| Unwind, and a jump that stays in its function: same file, `:570-573`, `check_unwind` | no | no: the target is a good label | SOURCE |
| `planned_labels`, `_frames`, `_bound`, `_reserve`: `check_image.py:24,46,78,452`. Labels, sizes, list of calls | no | no: same calls, same frame | SOURCE |
| `planned_jumps`, calls of text and image: `check_image.py:416` | no | no | SOURCE |
| `checked_driver`: `check_image.py:217` | not reached | **took it before, refuses it now** | SOURCE |
| Integration: `m2/integration/p2_gate.py:11-14` says that nothing there reads the image's code. `p2_receive*`, `p2_verify` read the offer and the record | no | no | INFERENCE |
| Launcher: `m2/machine/launcher.py:225,254-255,307-308` wants the MATCH and the same image | by hash | no | INFERENCE |
| The run itself: the stream is compared with the frozen one. Only for the starts that are run, and only if they take the bad way | - | perhaps | INFERENCE |

At run time a way without the carry gives `a1_receive` an array nobody filled, and it writes through that array's ticket number unchecked
(`m2/runtime/a1_runtime.c:1021`). So no runtime check is sure to stop it (INFERENCE).

**Repair** (`check_image.py` only)
| Finding | Before, whole gate, case b | Decision |
|---|---|---|
| Carry gone past on one way | MATCH | Repaired: a flag in the state of each path, false at the start, set by `a1_carry`, needed at every other call and at the return (`:237`, `:264`) |
| A silent refusal may turn for ever, or leaves without its answer on one way | MATCH | Repaired: `silent_end` follows the last answer of each path and refuses a loop (`:191`) |
| The answer of `a1_lost` written over | MATCH | Repaired in the same place |
| Yes after a paid call, without release and transfer | MATCH | Repaired: `waits` in the state of `checked_sites`, ended only by the transfer or by a helper's no (`:310`) |
| New: a refused hand over goes back into the body. The search for loops had no edge there | taken at -O0 (`a1_hand.py` text) | Repaired: that path is now walked like any other |
| New: a driver that says no at its end was seen only behind `jne` | taken (`a1_frames.py`) | Repaired, also behind `je` |
| Wrong room of the carry; another member of the run read | MATCH, **still MATCH** | Reported only: this needs a check of the data flow of arguments, a design of its own. `checked_driver` says that it does not do it |
| New: a definition says yes before its first step, nothing paid | MATCH, **still MATCH** | Reported only: `checked_sites` never asked that a yes follows `a1_return` or a transfer. A rule for it touches every function |

One text is now taken that was refused: a carry on each of two separate ways. Each path still carries exactly once.

**Healthy texts (SOURCE).** Every start in `development/*.json` that prints, and 1,000 random E4 programs, both build modes, at `-O0`, the project's only build level:
9,556 functions, 270 of them drivers, 302 that hand over, 1,982 that jump: good before and after, none newly refused (`panel.txt`). At -O1, -Os, -O2, -O3 on
`a1_hand.json` and `a4_compared.json` no verdict changed (`panel-levels.txt`). There the check refused the drivers before too, as its page allows.

**Kept tests.** `a1_frames.py`, part `jumps`: 21 new cases (no compiler needed). `a1_hand.py`: 3 wrong texts for the definition, 3 for the driver.
| | Before the repair | After |
|---|---|---|
| `a1_frames.py` | exit 1, 14 failed | exit 0, `failed 0`, 300 cases |
| the texts of `a1_hand.py`, five levels (`hand_texts.py`) | exit 1, `differ: 5` | exit 0, `differ: 0` |
| the texts of `a1_jumps.py` (`jumps_texts.py`) | not run | `rows: 115 differ: 0` |

Both runs are in `both.txt`. The sixth new text, a refusal that may never end, was refused before too, for another reason. Its fault is shown by `a1_frames.py`.

**NOT RUN.** The pinned GCC 16.2 and dumpbin; `decode`, `decide`, `validate` and `compare_production` as they stand; the launcher and any run of a changed
image; the images of `a1_hand.py` and `a1_jumps.py`; `a1_checker.py` (needs Windows); `plan_runs.py` (does not call this check). Before use, the right
texts of `a1_hand.py` must pass once with 16.2: if it rewrites the answer after `a1_lost`, the stricter `silent_end` would refuse a good driver.
