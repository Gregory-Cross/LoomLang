# The rule for an open call, attacked

**Verdict.** The rule holds. I found no amount that depends on how an evaluator is written, and none that a compiler can't know. One sentence of the page is too narrow, and one property should be said openly: only waiting calls are charged for names.

Runs: `attack.txt`, made by `tools/attack.py`. INFERENCE unless marked.

## Keeps much and isn't charged

| Program | `largest_alive` | What happens |
|---|---:|---|
| 200 lets, each `let v = x`, then `x` | 1 | 200 names are held by the running call and count 0. It runs with L = 1 |
| the same, then `id(x)` | 203 | the call at the end makes them count: 1 + 1 + 201 |

So a call of an identity function takes the amount from 1 to 203. This is the largest gap that I found, and the text of one definition bounds it, since only one call runs at a time. A *waiting* call hides nothing: its growth at the Commit is exactly its places. Arguments of the call itself aren't charged either; again the text bounds their number.

This is no error, but the page calls A "what is alive", and that is false by up to b(P). PROPOSED sentence in PAGE-FIXES.md.

## Depends on how the evaluator is written

A is only read at checks. I went through what may happen between two of them (release of operands, end of a let, choice, match, return, jump): each order gives the same A at the next check. SOURCE for the only choices that matter: E3-b and E3-c fix when a name ends. Sharing is fixed too: `get` hands on the field itself, and the dividend in ⟨0, x⟩ is x itself, while the remainder of a short division is a new number.
Evidence: my counter adds up from the places at every check, the evaluator counts up and down. 30,164 runs on 2,000 programs, no difference.

**Beware of this:** two definitions that call each other in last place are charged, one that calls itself isn't.

| 1,000 turns | `largest_alive` |
|---|---:|
| `a` calls `b`, `b` calls `a`, both in last place | 10,983 |
| one definition with a jump | 49 (the loop of attack.txt) |

A compiler may well turn the first into a loop. It must still count 10,983. The number is defined by edition 3's jump, so this is a cost, not a hole.

## Can't be known by a compiler

- **What a call keeps.** For each written call the number is known, *plus one for each enclosing operation with one child for both positions that is in its second run*. The page's words fit one such operation. With `S+S`, `S = T+T`, `T = f(x)` (program 4), the one place `f(x)` keeps 1, 2, 2 and 3. A compiler needs one count per call that it steps, or a copy of the code for each run.
- **Values.** Their end follows from the names' ends and the number of owners, so a compiled program with counted owners knows it. SOURCE: `a1_runtime.c` has such counts, as the author's RESULT.md reports; I didn't open it.
- **What it costs an optimizer.** A program that no longer builds a tuple, or frees it early, must go on counting it until its reference end. That is more bookkeeping, not an optimization ruled out for good. It should stand on the page, since AGENTS.md asks for the cost of such choices.
