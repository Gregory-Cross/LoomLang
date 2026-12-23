# How deep may a compiled program go

**Verdicts**

- SOURCE: nobody derived the 64. The owner decided on *a* provisional number, and the 64 came with the code. 64 frames of ordinary size use some 26,000 of the 1,048,576 bytes that the check of the image leaves for them.
- PROPOSED, built: **the compiler computes the number for each program of edition 3 from its measured frames**, within the stack that is reserved anyway. In the examples that gives 1,187 to 3,436, and never less than 261. Editions 1 and 2 stay at 64, and their C text is unchanged.
- SOURCE: **the certificates for the primes of 33 and 50 digits now end with the evaluator's whole record**, byte for byte, for both observers. So do those of 100 and 200 digits for the ordinary one. They need the drafted patches for the seven operations.
- SOURCE: 2,414 runs that didn't stop at the guard before give the same bytes. All 591 planned checks at the limit end as they should, 394 of them at the guard, with the right words and everything given back.
- SOURCE: a larger number alone is not enough. The printer of records took 11 s for 800 open calls. Repaired: 0.3 s.
- SOURCE: 1,000 open calls suffice for nearly all the contributor's examples. The deepest needs 998.

**Still open**

- **For the owner: a number for each program (my lean), or 261 for all?** The best argument against the lean: two builds of one program may stop at different calls. See [OWNER.md](OWNER.md).
- **The launcher cuts a stream at 8,000,000 bytes, and the certificate for 33 digits writes 38,777,070.** I started the programs directly. Through the launcher it would still be cut (INFERENCE, by reading).
- A program with very long names or wide tuples can now meet the 4,000,000 bytes of a record before the guard. It ends cleanly, with exit 3.
- `development/stream_compare.py:351` should take the limit from the manifest. As it is, its test of a stop is weak for the new images.
- The drafted patches for the seven operations don't compile for Windows: they have a member `far`, a word that `<windows.h>` makes empty.
- NOT RUN: the pinned compiler, a real Windows (I used mingw and wine), the reader of the assembly, `check_pins.py`, the launcher. The patch has had one reader inside this session and needs an independent review.

**What is here**

| | |
|---|---|
| [OWNER.md](OWNER.md) | the page for the owner |
| [NOTES.md](NOTES.md) | the seven answers, with the ways compared and the numbers |
| `patches/` | `1-depth.patch` and `2-tests.patch` for the base commit, to go in together. `1-depth-after-seven.patch` replaces the first where the seven operations are in |
| [checks/](checks/README.md), `results/` | the programs and what they printed |

Lessons: before raising a limit, run far beyond it once, because what the limit hid may cost more than the limit did; here it was a walk with the square of the depth in every record (`results/options.txt`).

New ideas: PROPOSED: (1) let the compiler say when a start can't meet the guard, since every open call has paid one unit of work (compiler); (2) once living memory has a limit, derive from the frames when the guard can't fire (edition after 3); (3) let a record name only the waiting operations that are new since the last one, since they make deep records grow with the square (editions); (4) compile every draft once with mingw, which found the member `far` in seconds (team tools).
