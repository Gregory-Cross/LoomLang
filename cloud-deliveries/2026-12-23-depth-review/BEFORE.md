# What must be true, written before the patches were opened

Clock: 2026-12-23T21:01:46Z. Base: d2a6cc4. I had seen the file names of the author's folder and the titles of the commits, and the task's own words (a number per program, measured frames, a printer whose time grew with the square). I had opened no file of the branch. This page isn't edited later; what I got wrong is said in REPORT.md.

## A. Who uses the C stack (SOURCE unless marked)

One thread, the main one. From the bottom up:

1. The system and C start-up code, then `main` of `integration/child.c`, `m1_program_run`, `a1_root`.
2. `root`, then one frame of `definition_N` for each open call. These are the only frames whose number depends on the program. A self tail jump adds none.
3. On top of the last frame one chain of runtime helpers at a time. The runtime does not recurse: `release_slots` keeps its stack in the dying blocks, `walk_value` and the walks of the catalogue keep theirs on the heap. So the height of this part is one number for the whole build.
   - paying: `a1_step` > `event_step` > `attempt` > operation > `prepare_stop` > `a1_record` > printers > `append` > `realloc`; also `natural` > `m1_nat_decimal` > `malloc`; `WriteFile`.
   - lines that are no event: `a1_enter`, `a1_select`, `a1_match`, `a1_bind`, `a1_cut`, `a1_unreached` > a line printer.
   - a fault: `fail_holder` and others > `snprintf`. This is the C library's printer, whose frame nobody here measures. In a healthy run it is reached only in image checks (`valid_tag`, `valid_analysis`) at small depth; at the greatest depth only by a fault.
   - clean-up at the greatest depth: the sweep of each function calls `a1_release` > `drop` > `release_slots` > `expire` > `free`, while all frames below are still open. Shorter than the printers, but it has to be measured, not supposed.
   - the projection of a stopped run is printed by `root` after all calls have returned, so not at the greatest depth.
4. In a development build `fill()` is called before each call: its frame stands beside the callee's place, not under it. So it counts once, not once per call.

## B. The condition

For D open frames, the root being the first:

    (1) start-up + main + m1_program_run + a1_root
      + max over chains of at most D frames of the sum of the frames (return address and saved registers included)
      + max(fill, highest helper chain, with the C library and the system calls under it)
      + what the system keeps at the end of the stack (guard pages, the room for an exception)   <=  R, the reserve of the image.

    (2) no frame may pass the guard page unseen: every frame below 4096 bytes, or a probe.
    (3) the frames are those of the very image that is run: same compiler, same options, same mode. A build with another D must have the same frames. (The depth is a constant in the runtime unit, not in program.c, so I expect this to hold; it is to be shown.)
    (4) every table that is made for D open frames is made for the same D: tickets, argument sets, positions, open subjects. One D for the runtime, the emitter and the checks; two values that can differ are a fault.
    (5) the test in the runtime is made before the frame is taken, at the paid call, and the level is counted once per frame: root is 1, so the call at level D stops.
    (6) the stopped run still has to print its stop line, cut lines of open subjects, sweep each frame, print the projection.

## C. What main measures and what it assumes

- Measured: the frames of `root`, each `definition_N` and `fill`, from the image's assembly (`planned_frames`), the calls between them (`planned_bound`), and the reserve R in the header (`planned_reserve`).
- Assumed: everything else, as `STACK_MARGIN` = 1 MiB ("an assumption, so provisional").
- With 64 and frames below 4000 bytes B is below 256,000, so the condition B + fill + M <= R = 2 MiB never could fail. INFERENCE: with a computed D this inequality is no longer a safety net but the thing that decides, so M begins to matter.

## D. What a correct computation of D looks like

D is the greatest number with `bound(D) + S_fill + M <= R`. `bound(D)` grows with D if the program has a cycle of real calls, else it stays, and D has no meaning (nothing can stop there). Traps to look for:

1. The depth for the tables is needed when the source is printed, but the frames are known only after compiling. So a first build must exist with some D. Does the frame change with D? Does the diagnosis of a first build with another D leak into the image?
2. A program without a cycle: D must be finite and the same words must hold.
3. Division by the mean or by the largest frame: the largest frame is safe but poor, the mean is wrong unless the chain's best cycle is taken and the way into the cycle is counted.
4. Rounding, off by one: is the root in the count? D frames or D calls?
5. The production and the development build have different frames and a fill, so two numbers for one program.
6. The time to compute bound(D) for a big D: D times the number of calls.
7. A cap: if D is great, what bounds the tables? Let c be the cells of a frame. A cell has 24 bytes on the stack, so tickets are bounded by B/24 whatever D is. Argument sets are not: f(f(f(...x))) opens one set for each nesting with one cell in all, so sets grow as nesting times D without any stack. The same for open subjects nested in subjects.

## E. Bounds that 64 kept small

1. `preflight` and `a1_select` look for a free ticket from the start: time events times T, and T grows with D.
2. `pending` goes to the callers from the root down and starts again from the top for each: D^2 for one record (INFERENCE from the text; surely the printer of the task). Inside one definition the same pattern goes down the lexical ancestors: the square of the nesting of a body, and this doesn't come from D.
3. The length of one record: each waiting call prints its finished arguments, so a record grows with D and the stream with D times the events. The 4,000,000 bytes of a line and the 8,000,000 of the stream are reached far earlier. A full descent of D calls prints about D^2/2 waiting sites: at some hundreds of bytes for one, 8,000,000 is reached between D = 150 and 300. INFERENCE: beyond that the launcher's cut, not the stack, decides what can be compared.
4. `a1_cut` prints one line for each open subject, each with the whole context: D times the nesting.
5. Counters: `level`, `depth`, `used`, `number` are 64 bits wide. `cell.gen` has 32 bits and wraps; it is the number of times a ticket was used, not of the depth, but longer runs come nearer. No narrow field holds a depth (to be checked).
6. Checks that use the number 64: `stream_compare` (a stack stop below activation DEPTH is no permitted stop), `plan_runs`, `arm_shapes`, `a1_frames`, call_twins. After the patch these must take the number of the image that ran.
7. The runner of the edition's tests builds compiled programs itself on Linux. It must not change, so the patch must leave its way of building intact.
8. The launcher's 12 seconds.

## F. The stop is no agreement

E3-g and CONFORMANCE.md: a stop for want of room is incomplete, never agreement and never a mismatch by itself. "D is the compiled depth limit named in the image manifest." So the manifest must name it, and a comparer must read it there.
