# 5. The theorem that makes it worth having

**Enough room, never a failure for lack of it (PROPOSED, not proved).** Let B be a compiled program with text P, and let it name
α, β and γ, which depend on P and on the build and not on the start. For every start with limit L and input of I cells: if the
machine gives B α·L + β·I + γ bytes before its first line, then B writes the whole record of the reference evaluator, or the
beginning of it because of time or of a failing output. It never breaks off for storage or for too many open calls.

A second sentence comes free: **the answer doesn't depend on the machine.** Today "stack guard" and "memory guard" are ends that one
machine has and another hasn't (E4-e). With the theorem, too little room is either known before the first line, or it is the refusal
that every build gives at the same event.

## What it stands on

*Count side.* PAGE.md E5-c and E5-d: before each event that asks for room, values + calls + names + g ≤ L. Between two such events
nothing grows but the names of the running call, which the text bounds. INFERENCE, checked by two counters on the runs of
[results/trial.txt](results/trial.txt). A proof would go by induction over the events in Lean's text of E4.

*Runtime side.* Seven things must be true of the build. Without any one of them the theorem is false.

| | Needed | Today (edition 4's runtime) |
|---|---|---|
| 1 | a formed value takes at most a bytes for each of its cells | **Yes.** One block of 88 bytes, and 8 a field or the words of the digits. The worst is a one-digit number: 92 bytes for 1 cell. SOURCE a1.h, measured below |
| 2 | at most `calls` + 1 frames, each at most F bytes, F from the text | **Yes for the shape**: every last call but the entry's own is handed over (`compiler/m2/machine/arms.py`). E4 only *allows* it; the page must demand it. F isn't told by the build today |
| 3 | a value goes no later than on the page | **Nobody tests it.** A build that lets go late passes every test today (`memory-page`, COST.md). It is the first thing to build |
| 4 | working room of one event is bounded by its operands and its result, and the room of a result is asked for after its size is known and checked | **Yes, INFERENCE** from E4-b: at most a fixed multiple of L + I. This is why β·I is needed: x·x for a long input x needs room before the check |
| 5 | the line of a record needs at most r bytes a cell, or is written in pieces | **It is the largest part.** Each line lists all that waits and is built whole: 32 bytes a cell for waiting calls, 179 for nested cases |
| 6 | letting go of a deep value needs no storage | **Yes.** The list of dying blocks lies in the blocks themselves (`release_slots`) |
| 7 | **free storage can be used again whatever its shape** | **No.** See next |

**7 is a question nobody had asked.** The runtime takes blocks of different lengths from `calloc` and can't move them. For such a store there
is a known lower bound (Robson, 1970s; **from memory, not looked up**): with L cells alive and blocks up to n cells, some orders of asking
and freeing need about ½·log2(n) times L. So with today's allocator no constant α exists, however kind the measurements are.
Three ways out: (a) α grows with log2 L, for a million cells about 10 to 20 times at worst, for no change of the store; (b) blocks of one fixed size, with long numbers and
tuples as chains or trees of them: a constant α, slower arithmetic; (c) values can be moved, by copying (factor 2) or pushing together: a constant α, and every
pointer in a frame must be known. My lean is (a) for a first claim, since it asks nothing of the arithmetic, and (b) if a constant is wanted.

## The real use, measured

RUN here: gcc, `-O0`, Linux; 26 shelf starts and 18 probes that each hoard one kind of thing, every record equal to the evaluator's. The counter is
`count.c` of `show-alive`; it adds up what is asked for, so holes between blocks (7) are **not** in these numbers. The compiled programs know no
L; they are those of edition 4. Bytes for each cell of the count of PAGE.md, from the growth between 100 and 400 turns ([results/room.txt](results/room.txt)):

| What is hoarded | values | stack | line of the record | sum |
|---|---:|---:|---:|---:|
| one long number | 0.2 | 0 | 7 | 7 |
| list of numbers | 17 | 0 | 60 | 78 |
| cases in cases | 48 | 0 | 179 | **227** |
| calls that wait, 1 name each | 9 | 39 | 32 | 79 |
| calls that wait, 13 names each | 9 | 42 | 36 | 86 |
| two definitions in turn | storage and count both stay: 32 cells, 468 + 3,616 bytes | | | |

- **The stated factor.** On everything measured: values and stack ≤ 51·L + 12,700 bytes; with the line, ≤ 227·L + 23,000. These are fits and
  not bounds: a program of one-digit numbers alone can reach 92 a cell for values, and a definition with a huge frame more for stack.
- **The count goes the right way:** no probe grows in bytes while the count stands still, except the line's decimal digits of counters.
- With "a caller waits" (the other answer to question 1) two definitions in turn would count 5,095 where the program keeps the same 4 KB. The bound would still be
  true, but the program would be refused for room that it doesn't need.
- Four shelf starts aren't measured: the compiler doesn't take programs 07 and 14 here.

**NOT RUN:** `-O2`, Windows, other compilers, holes in the store, a build that reserves its room first, the proof.
