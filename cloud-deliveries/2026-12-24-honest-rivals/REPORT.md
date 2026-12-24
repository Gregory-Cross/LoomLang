# Honest rivals for edition 4

## Three sentences that hold (PROPOSED, the owner decides)

1. **To multiply two numbers of the same length costs less on edition 4 than with any program for edition 3 that gives the product as one number** (from 4 binary digits on, the numbers longer than those written in the program). At 64 digits: 4,819 work; edition 3 at least 26,216, our best 89,442.
2. **A power modulo a long number leaves a record many times shorter than our best program for edition 3, for about the same work.** At 24 digits: 739 lines against 50,007, 73,423 work against 74,931.
3. **To find out whether a sorting network of 5 or more wires sorts every input, edition 4 needs no certificate, and if the answer is yes, its record is several times shorter than our best on edition 3.** It pays more work for that. At 12 wires: 30,963 lines against 335,917, but 4,766,301 work against 470,791.

The first is a proof by hand against every program, the other two are measurements against the best rival I could write. How to check each in five minutes: `04-three-sentences.md`.

**Edition 4 saves record. Work it saves for sure only where a long product is wanted as one number.** The sentence that a prime of 10 digits costs "a ninth of the work" should go too: it holds against program 08 only.

## Verdicts

| | Verdict |
|---|---|
| **A**, twelve jobs (0599) | **Its runs are right, most of its ratios aren't.** Of nine gains in work one stands (one place in a packed row, 96 %). Four shrink: decimal digits 99 → 74 %, powers 88 → 48 %, gcd 91 → 47 %, dot product 52 → 36 %. Four are gone: the root, parity from a tuple, membership, and the order of two rows, whose "new" program runs on edition 3 for the same price. |
| A's rules | Six of eight are true as they stand. Rule 3 (tiny roots) is bad advice, rule 7 has nothing to do with edition 4. Mended page: `page-a/PAGE.md`, each price beside the rival's program. |
| **B**, all inputs at once (0600) | **Right, proved in both directions, and it needs no certificate. It is the example for the record, not for the price.** On work it never wins, from 4 to 14 wires; a program for edition 3 needs 987 cases for 15 wires where B carries 32,768 digits. On lines it wins from 5 wires on if the network sorts. If it doesn't, edition 3 won in both in every run with the first comparator missing. |
| B's proofs | Built from nothing, only the three allowed axioms. Five changes that empty a definition or a statement: B's own checks notice none, our pins all five. No price is proved. |

## What is open

- **For the owner:** the three sentences and the page (patch 05). The price list lets a program buy work with rules, since matching is free: a table of 4,434 rules makes edition 3 as cheap as edition 4 for powers. Is that meant? It holds for edition 4 too, whose prices aren't frozen yet.
- **INFERENCE, not run:** that the whole check of a 10-digit prime costs about the same on edition 3 with such rules. I measured the powers only, which are most of it.
- Rivals for programs 16 and 17 as a whole weren't written here. The rivals for sentences 2 and 3 are tested, not proved, and a better one may exist.
- Nobody new has read the last state of the two pages. The second reader broke the first form of the three sentences; they were narrowed after that.
- NOT RUN: Windows; the browser; `compiler/check_pins.py`; the check scripts of the older Lean folders; case by case at 15 wires; 16 wires with long numbers ended without an answer after 100 s. B's bound for the allowance is an argument by hand that nobody here checked.
- Seconds were taken with up to three other runs beside.

## Installing

On main at 8ba9ad83 with the eight patches of `last-lines-four`, then C's 01 and 02, then `patches/03-sorting-network.patch`, `04-network-proofs.patch`, `05-page.patch`. The last takes the place of C's 03 and needs 03 and 04. After each patch `examples/run.py all` gave 36 MATCH. After all three `check_pages.py` found 131 as printed and 0 not; with one digit of a price changed, 1 not. `power-3.json` in patch 05 has 1.2 MB.

## The files

| File | What |
|---|---|
| `01-rivals-first.md` | what I wrote before I opened A's programs (commit ad748b8) |
| `02-twelve-jobs.md`, `page-a/` | A: ratios, rules, the mended page and its start documents |
| `03-networks.md`, `networks/` | B: meaning, mathematics, rivals, prices |
| `proofs/` | B's statements with all definitions, build, planted changes, pins |
| `04-three-sentences.md`, `PAGE.md` | the sentences, why they hold, C's page mended |
| `patches/` | three patches with messages and digests |
| `rivals/`, `results/` | programs, scripts and raw rows. The scripts expect A's `jobs.py` in `rivals/a599/` |

Two parts were done by subagents: the build and the planted changes of B's proofs with the clean patch, and the two readings of the pages. I read the statements, built the clean patch again and repeated two of the changes.

Lessons: a rival must be free to choose the shape of its data; most of the gains vanished when numbers became chains or trees, and a lower bound from the price list, where there is one, ends the search for a better rival.
New ideas: (1) give each price claim a floor where the prices yield one, as for products (shelf pages); (2) ask of every new example how the best program of the old edition with free matching would do it, and write that one first (cards for examples); (3) put pins that unfold every definition into the build itself, as patch 04 does, for all proved programs of the shelf.
