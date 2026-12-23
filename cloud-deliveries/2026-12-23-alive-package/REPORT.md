# The limit on what is alive: one package

**Verdicts**

- **The merge with the seven operations is right as far as tested.** My own counter, committed before I opened the merge or its tools, agrees with it on 2,000 drawn programs: 25,668 runs, 297,015 checks, no difference. So do the twelve programs, four long loops and the shelf. 19 planted faults, one in each of the nine phases of a division: all seen. [PATCHES.md](PATCHES.md)
- **The page is one piece**, shorter than before (9,991 bytes, was 10,631), each rule with an example that was run, each open sentence marked. A blind reader worked out 45 checks by hand from it, all right; I then mended the wording they stumbled over. [PAGE.md](PAGE.md), [BLIND.md](BLIND.md)
- **The printed list replaces two decided places of edition 3, not one.** The page names both.
- **The bound holds as a claim, and neither evaluator keeps it today.** OCaml on main grows by about 3,000 bytes a turn in a loop that needs nothing more; one line ends that. Rust in contrib/ breaks it in two other ways; 37 lines end both. With the repair OCaml needs up to 6,600 bytes a cell, Rust with its repair 24 to 32 in the families measured. [BOUND.md](BOUND.md)
- **Compiled programs already let go where the page says.** Missing are two sums, one check and the record: about 185 lines, 120 for the list, 410 for tests. **No test of today would notice a value that goes too late.** [COMPILED.md](COMPILED.md)
- **Lean: the limit can be an addition.** Four files, built, no old theorem changes; A-f.1 is proved for edition 3. [LEAN.md](LEAN.md)
- **The reader's third way for names holds**, and it is in question 2. It helps programs 9, 10 and 13 of the shelf, but not program 8.

**Still open**

1. **Owner:** four questions in [OWNER.md](OWNER.md): what an unfinished call counts, how long a name holds, the answer as a list, the repair of a frozen edition's evaluator. The patches contain an answer to each: 1 A, 2 A, 3 A, and the repair as a patch of its own.
2. The sentences of the page that I changed after the blind reading have had no new reader.
3. The new comparisons in the evaluator have no guard marks, and the source gate is NOT RUN.
4. The tools that read an answer don't know the list yet: `docs/start/read_record.py`, `linux-quickstart.py`, `examples/run.py`, the comparers, the playground.
5. The Lean files speak of edition 3 without a division. Their counting is compared with the page, not proved.
6. The register needs its row that the limit comes after the seven operations.

**The parts**

| Task | File |
|---|---|
| 1 | `tools/alive.py`, commit 8008f55 |
| 2 | [PATCHES.md](PATCHES.md), `patches/`, `results/` |
| 3 | [PAGE.md](PAGE.md), [BLIND.md](BLIND.md) |
| 4 | [BOUND.md](BOUND.md), `results/memory.md` |
| 5 | [OWNER.md](OWNER.md), `results/names.txt`, `results/calls.txt` |
| 6 | [COMPILED.md](COMPILED.md) |
| 7 | [LEAN.md](LEAN.md), `lean/` |
| 8 | [NOT-ASKED.md](NOT-ASKED.md) |

**How far to trust it.** Statements are INFERENCE from my own runs on Linux with OCaml 4.14.1 unless marked. Before my counter was committed I had read the page, its repairs, the reader's notes on calls, bounds and names, and edition 3; for the prices also the evaluator of the seven operations. I had not seen the merge or either earlier counter. Four subagents did the blind reading, the meter in compiled programs, the memory measurements and the Lean files. I repeated the decisive part of the last three with my own counter or a build of my own; the memory table itself rests on single runs by the subagent.

**NOT RUN:** Windows, the source gate, `check_pins.py` to its end, OCaml 5.5, failures of storage or delivery, a compiled image with a live refusal in its record, the accesses of the projection against a second count, the two longest runs of the shelf in Lean.

Lessons: 2,000 programs without a difference said nothing about the pair of a division, since my draw never kept one; only planted faults showed it, so plant before you count (`tools/plant.py`, `results/faults.txt`).
New ideas: PROPOSED · print `largest_alive` in the quick start and keep it in the shelf's answers, since nobody can guess L (docs, examples); a kept test that a long loop needs no more memory than a short one, for both evaluators (evaluator suites, contrib); a kept test that both sums are 0 at the end of a compiled run, which alone saw every wrong share (compiler); read a page blind before its patches are reviewed, as it costs minutes (cards); a rule for what a function needs, "what the caller holds, plus at most …" (SkeinLab certificates).
