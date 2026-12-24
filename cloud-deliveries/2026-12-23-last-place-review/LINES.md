# The patch for main, line by line

Against my own list ([OWN-LIST.md](OWN-LIST.md), written before I opened the patch), the pages of edition 3 with their frozen contract, and DESIGN.md. Marks in brackets are points of that list. Line numbers are those of the tree with the patch. The design is another one than I had in mind: no shared frame, but a small driver for each group. So my C3, C5, G1 and G4 take another form, said below.

**PASS WITH NITS** as a piece of code. Whether it may go into edition 3 is the owner's question ([OWNER.md](OWNER.md)), and a frozen place that the report doesn't name speaks against it.

## Runtime

| Lines | Against | Judgment |
|---|---|---|
| `a1.h` 77–81, comment on `activation` | D1–D3 | right |
| `a1.h` 90–95, `A1_WAITING` | D2, D3, E1; contract 106 "At O6 the witness is the creator's call Commit" | right. I went through every use of `f->call`, `origin` and `caller` in the runtime. `call` is used for names of cells and parameters and must be the last call. The two that mean the waiting call, the return and the open frames, use the macro. No third one |
| `a1.h` 235–236, `handed`, `waiting` | E1, F3 | right. They live from the last move of `a1_hand` to the first receipt, and nothing runs between. An inner call can't overwrite them |
| `a1_records.c` 225 | E3 | right |
| `a1_runtime.c` 983–989, `a1_receive` | D1, G5 | right. It also runs in programs without such calls, on every call. A definition without parameters would skip it, but no call can reach one (EDITION E3-a) |
| `a1_runtime.c` 1000, `a1_return` | E1 | right |
| `a1_runtime.c` 1085–1110, `a1_hand` | B1–B3, C1–C4, C6, C7, F3, F6; contract 106 | right. All checks come before the first move. The payer is right because the ticket still has the old activation when it is received. The argument set is closed one step later than contract 106 says, by the next definition. Nothing can fall between. No memory is asked for |
| the same, `pass[j]=*from` | C3 | **nit 1**: it writes as many places as the call has arguments into an array whose size it doesn't know. The size is right by the printer alone |
| `frame_empty`, 1095–1097 | C1, C5 | right, in development builds only. In a production build a value left behind shows in the count at the end |
| `a1_lost`, 1112 | G5 | right |

## Lowering and its checks (`calls.py`, `arms.py`)

| Lines | Against | Judgment |
|---|---|---|
| `arms.last_calls` | A1, A2; line 85, contract 100 | right: down only through the body of a let, arms, else, bodies of rules. By the number of the definition |
| `arms.groups` | A3, G5 | right. A group is joined in either direction, so it can be larger than a circle needs. That costs room, never a wrong run |
| `lower_body`, `path_tail`, `gone` | B2, C1, E4 | right |
| `verify_definition`, `form`, `check_endings` | B2, C1, C5 | right. After the hand over the frame must be empty in every path |
| `self_tail`, `last_place` | A1 | right. A second way to find such a call, from the site up |
| `longest`, `frames`, `storage`, `subjects` | G1, G2 | right. A frame counts with the most that any later definition of the chain needs. The entry as `root` counts its last calls as calls that wait. Contract 110 speaks of "ordinary edges": the sum over them is kept |
| `verify_wrapper_order` | E4 | right |
| `called_through`, `empty_places`, `print_body`, `verify_body` | C3 | right in what is printed. **Nit 1 again**: the reader takes `room` from the same plan as the printer |
| `verify_drivers` | G5 | looks the ways up anew in the nodes, as DESIGN.md of the delivery says. **It doesn't look up the room anew**, though section 5 there says "the room of the arrays" |
| `_emit`, `entry_called` | H1 | right |

## The check of the image

| Lines | Against | Judgment |
|---|---|---|
| `a1_bundle.generated`, `call_sites`, `handing` | A4, G5 | right |
| `a1_bundle.through`, `stack_walk` | B5, G4 | right. Counted a second time for 160 of my programs, mingw: the same bound |
| `check_image.silent_end`, `checked_driver` | B2, G3, G5 | right for what they claim. What they leave open is said in the delivery |
| `checked_sites` | B2, C1 | right. After the hand over no call until the end, and the answer is yes |
| manifest | contract 102, DESIGN 10.5 | **nit 2**: it lists the functions that jump, not the sites that are handed over |

## Tests and tables

| File | Judgment |
|---|---|
| `a1_hand.py`, `a1_hand.json` | 99 starts, 22 twins: 0 failed here. See [FAULTS.md](FAULTS.md) for what they miss |
| `a1_jumps.json`, `a1_rules.json`, `a1_compared.json` | only the counts of frames and four streams change. Their tests end with 0 |
| `plan_runs.py` | ends with 0. It compares the arguments with the room of the array, but none of its programs would show a wrong room ([FAULTS.md](FAULTS.md), 11) |
| not in the patch: `development/stack_report.py` line 16 | **nit 3**: its pattern `root|definition_\d+|fill` leaves the drivers out, so GCC's own report of a driver's frame is never compared on the PC |

## The nits

1. **The room of the array has no second check.** A wrong `room` passes every check of the build, and then a program writes over its caller's frame. Two of my planted faults show it, and no kept test sees them. PROPOSED: [patches/4-room-check.patch](patches/4-room-check.patch), two lines, or patch 2, which moves the array. **I would not take the patch without one of the two.**
2. The manifest should name the sites that are handed over.
3. `stack_report.py`: `root|definition_\d+|group_\d+|fill`.
4. REPORT.md names line 85 and DESIGN.md 10.5 as what speaks against the change, but not the frozen contract, line 102.
5. No kept test sees a table of tickets or a stack bound that is too small for a row of hand overs. [patches/5-kept-tests.patch](patches/5-kept-tests.patch).
6. The tools of the delivery need `lab.py` and `rig.py`, which aren't in it. So its counts can't be made again from the public files. Mine can.
