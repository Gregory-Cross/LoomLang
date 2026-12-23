# How to write a loop that costs few events and few bytes

For the author of a real program in edition 3. Each number is measured (SOURCE: `tools/rules.py`, `results/rules.jsonl`): two programs with the same input and the same answer, run on the evaluator and compiled, with equal records. The loops have 1,000 turns, rule 1 has 435 (30 points).

## What a loop costs

One event writes one line of 2 to 7 KB. Reading a name is an event too. Count on **3 KB for each line** and refine afterwards:

| Line | KB | Line | KB |
|---|---:|---|---:|
| `local`, `literal` | 2.3 to 3 | `add`, `sub` of small numbers | 4.4 to 5.6 |
| `call` | 3.2 to 3.5 | `compare` | 3.4 to 4.7 |
| `get` | 3.5 to 4.4 | the two lines of a `case_of` | 1.1 each |

These are lines with little waiting around them. In program 4, where a whole loop runs inside an argument, each is 0.7 to 1.5 KB longer. `tools/formula.py` computes the size from the start before anything is run. From 1,000 lines on it was off by 0.6% at most.

## Ten rules

| | Rule | Lines | Record, MB | Saved |
|---|---|---:|---:|---:|
| 1 | **Let nothing wait around a loop.** Make a call that loops the *first* argument. What was paid before it is written again in every line of the loop. | 18,582 → 18,582 | 68.1 → 58.4 | 14% |
| 2 | **Computed arguments first, passed ones last:** `walk(i+1, s+tᵢ, t, n)`, not `walk(t, n, i+1, s+tᵢ)`. The reason is the same, inside one turn. | 17,026 → 17,026 | 49.5 → 46.7 | 6% |
| 3 | **Carry only what every turn needs.** Give the sum back and compare it with the claim outside. Each parameter that is only handed on costs a line in each turn. | 17,026 → 16,025 | 49.5 → 47.5 | 4% |
| 4 | **Count down to zero.** Then the length needn't be carried or read. | 16,025 → 15,015 | 47.5 → 43.3 | 9% |
| 5 | **Walk a chain, not an index:** `option.1(⟨entry, rest⟩)`, at the end none. No counter, no comparison, no length. | 16,025 → 12,018 | 47.5 → 33.5 | 29% |
| 6 | **Use `let` for what you need twice.** Here for one `get`, which is the smallest case. The lines stay the same, but longer ones become shorter ones. | 20,025 → 20,025 | 64.8 → 60.2 | 7% |
| 7 | **Branch instead of building a pair.** Keep flag and size as two parameters, and let each branch make the next turn itself. A helper that returns `⟨flag, size⟩` costs a call, a tuple and two `get`. | 37,552 → 29,557 | 116.2 → 75.3 | 35% |
| 8 | **Do two entries in one turn.** The length must be even, or the rest handled apart. | 16,025 → 11,025 | 47.5 → 37.0 | 22% |
| 9 | **Keep numbers narrow.** `add` and `sub` write about 65 bytes for each binary digit of each operand; `compare` writes about 140 for each digit it reads, and reads digits only when both have the same number of them. Here 200 digits against 10. | 16,025 → 16,025 | 70.8 → 47.5 | 33% |
| 10 | **Short names, and a grant of the right size.** Names of 13 to 21 letters against 1 to 4: | 16,025 → 16,025 | 56.3 → 47.5 | 16% |
| | A grant of 10¹⁵ against 10⁶: | 16,025 → 16,025 | 47.5 → 46.1 | 3% |

Rules 2, 3, 5 and 10 (the grant) together: 17,026 → 12,018 lines, 49.5 → 32.3 MB, 35% saved, and half the work (246,293 → 120,674).

## Before you trust a rule

- **Rule 5 has a price.** The start grows from 15 to 80 KB for 1,000 entries, and each entry counts three times against the bound of 100,000 entries. A chain of 33,320 entries ran on both sides; one of 33,340 was refused. A plain list may have about 99,980.
- **Rule 5 forbids jumping.** For lookups by index you need the tuple.
- **Rule 8** makes the program longer and easier to get wrong. Take it last.

## Two shapes to avoid

1. **Two loops that call each other in last place.** Compiled, only a call of a definition *to itself* in last place is free of depth. If the inner loop ends by calling the outer one, each turn of the outer loop opens a frame, and at 64 the image stops. With all pairs of 31 entries it still runs, with 32 it stops (`stack guard`); the evaluator runs on. Let the inner loop *return*, and let the outer one ask: `case_of inner(…) truth [1: outer(…, i+1)] else no`.
2. **Recursion that waits:** `n + down(n−1)`. Each waiting call is written in every line below it, so the record grows with the square: 20 deep 1.4 MB, 60 deep 8.2, 200 deep 75.7, 400 deep 291. Compiled it ends at 64 frames. Carry the sum along instead.

## Will it fit?

At 30,000 lines the four programs wrote 72 to 110 MB. That is ten times what the launcher takes and more than the quickstart's `run` allows. See WALLS.md before the first long run.
