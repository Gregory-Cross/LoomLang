# What the limit says about storage

PROPOSED text; the proof is INFERENCE. L is the limit of [PAGE.md](PAGE.md), I the cells of the start (counted as in A-c, as if they had been formed, and the digits of W, C and L). F(d) is the most places that a call of the definition d can hold at one time, read off its text. The program P is fixed. A *word* holds a digit, a slot, a name or a count.

## The claim

**For each program P there is an evaluator that never holds more than a·(L + I) + b(P) words during a run, whatever its length. a doesn't depend on P.** This includes the line of the record that is being written, but not the record: that can be as long as the run.

The names of formed values and the counts of events grow with the run. One word for each is an assumption: a run of n events needs words of about log n digits.

## The proof

At each moment A ≤ L: a check passes only if A + g ≤ L, and between events A doesn't grow (A-f.3). So the formed values alive have at most L cells, and the open calls too.

1. **Values.** A cell is a digit, a slot or a header, each a few words. A dying value needs no list of what is still to be let go: it has a cursor to its next slot and a link to the value above it. SOURCE: `advance_drop` in `program.ml`. What died may stay until the next forming, for it was alive at the forming before, so it is among the L cells of that moment.
2. **Calls that wait.** Each has where it waits, 1 word for its cell, and what it keeps, 1 word for each cell. The place in the text says what remains to be done, but for a site that serves both operands: is this its first run or its second? With n such sites inside each other that is n answers, so one bit isn't enough. **The answer isn't stored with the call. In a second run the first result waits, and that is a place of its own, counted and kept.** If it is there, it is the second run.
3. **The running call** holds at most F(d) places. The largest F is part of b(P). L says nothing about them: a program with 200 names for x runs with L = 1.
4. **An event.** Its check comes before anything of the size of its result is stored. The working space of an operation is at most a few times the digits of its operands, which are alive or of the start.
5. **A line** names the operands, and what waits in open calls: a few words for each cell of the calls, and what the text of P bounds.
6. **The answer as a list.** Each entry stands for a value that the answer reaches, so it is alive or of the start: at most L + I cells. The table that finds equal contents has one entry for each. ∎

With the answer written in full, step 6 fails and the claim is false: 55 cells give a line of 126 MB.

## What it needs of an evaluator

| Needed | If not |
|---|---|
| A value goes when its last owner goes, at the latest at the next forming | the store grows with the run |
| The place of a name goes when its scope ends or at a jump, and a waiting call has room for what it keeps, not for what its text could hold | L is multiplied by the size of P |
| **No list of all payments, events, names or visits.** One counter for each site is part of b(P) | the store grows with the run |
| The size of a result is found without storing the result | one large refused event breaks the bound |
| A line is sent and forgotten | as above |
| Letting go needs no storage of its own | a long list dies badly |
| The answer is a list | 2^k |

The page demands the fourth and the last; the others are the business of a build that wants the bound.

## The two evaluators, in bytes

SOURCE, measured here on Linux by a subagent, with four families of runs that grow, 16 times and more (`results/memory.md`, `tools/memory/`). I repeated the first row on the assembled evaluator with L (`results/grow.txt`) and read the cited lines.

| What grows | OCaml on main | OCaml with `2-last-payment.patch` | Rust in contrib/ |
|---|---:|---:|---:|
| turns of a loop, the amount alive constant | **about 3,000 bytes a turn** | 0 | 0, up to 10 million turns |
| small values kept: bytes a cell | 1,100–1,600 | 150–440 | 24 |
| the same, and the list is the answer | 1,400–1,600 | about 1,000 | 32 |
| digits of numbers kept, the widest growing with them | 375–430 | 430–540 | 0.2 |
| digits, the widest constant | 17–30 | 6–20 | 0.2 |
| waiting calls: bytes a cell | 530–7,400 | 250–6,600 | 3–21 |
| the bare process | 8.3 MB | 8.3 MB | 2.2 MB |

- **OCaml on main breaks the claim.** `core.ml`, line 210, keeps an entry for each payment to the end (`reversed_entries`). With the patch the loop stays at 8.2 MB from 250 to 8,000 turns, where it grew from 8 to 28.
- With the patch the claim fits all measured families with **a of about 6,600 bytes a cell**, b about 8.4 MB. The worst family is a deep recursion with 3 cells for each call. Most of it is no store but the line: it names every waiting call, is built whole as a tree and then as text, about 320 bytes of text for each call. A collector set to work harder (`OCAMLRUNPARAM=o=20`) brings a to about 3,800.
- **Rust holds it in these families and breaks it in two others.** Each call gets room for the deepest nest of lets in its text, also in a branch not taken (`machine.rs`, line 421): 3,276 bytes for each waiting call with 200 unused lets, against 95 with one. And a value whose let is over stays until the call returns: 1,171 bytes a call for a dead sum of 8,193 digits. `patches/rust-slots.patch`, 37 lines, ends both; all 434 documents of edition 3 give the same answers. It is a stranger's code, so this is a proposal to its author.
- The two columns don't compare the languages: the Rust evaluator writes no record.
- So for L = 1,000,000 the patched evaluator needs up to 6.6 GB for waiting calls and some 0.2 to 1 GB for values. For the shelf, with at most 185 cells, the bound says nothing: the process alone is larger.

**This shows growth, it proves nothing about other families.** The factors belong to these builds and must not go into the page. NOT RUN: rules, sizes above 20,000 waiting cells in OCaml, OCaml 5.5, Windows, the observer linked-exact, compiled programs.
