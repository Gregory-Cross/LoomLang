# Review of four ideas for later editions

| Study | Verdict | The fault that counts, with its smallest example |
|---|---|---|
| **0391** the answer as a table | **PASS WITH NITS** | The table, its proof and its length bound hold. The list of accesses stays explosive without a rule of its own: a pair doubled 14 times and handed back for 2/0 writes 7,372,748 bytes, 131,065 of them the answer; the table has 203 |
| **0392** a table made by a rule | **RETURN** | One price is missing: the reserve (n+1, n+1) needs the value of n, and no event pays for reading it. n = 2 and n = 3 have the same size. Everything else checked holds; `0392/1-count.patch` repairs it |
| **0396** a loop that carries a value | **PASS WITH NITS** | A count that is no natural costs h(n)+1, where DESIGN §16.6 and LOOP.md charge nothing: count ⟨⟩, seed 7, 4 work. The saving of the loop with a condition comes only from an unused argument |
| **0395** integers with a sign | **PASS WITH NITS** | All answers and prices right. LAWS.md says that a/0 isn't forced by the identity; the remainder is forced, only the quotient 0 is chosen: −1/0 |

**Still open**
- **Owner:** the three decisions in [OWNER.md](OWNER.md) (table or text, the list of reads, who pays) and one clause: the remainder is never negative *when the divisor is not zero*, since −7/0 gives (0, −7).
- **Designers:** the three rules on the joined loop in [DESIGNERS.md](DESIGNERS.md).
- **Nobody has built any of it.** The table and the new loop forms exist only as programs beside the evaluator.
- `0391/accesses.patch` is a proposal and not a correction.

## The questions

1. **0391.** [My definition](0391/OWN-DEFINITION.md) was committed (c60d35ec) before a file of the study was opened. Rows, order and references are the same. The study's list of choices and its explicit roots are better than mine. My "one access for each row" was wrong: it must be for each *body*, since two equal bodies are both read. The bound needs start *and* price; the sharper form is L ≤ 73 + (10 + D)·S bytes with S = start + construction + 4. Shared parts in the start don't break it. Making the table takes at most 2 steps for each cell reached, paid or given, and changes no price. What a reader refuses: [0391/READING.md](0391/READING.md) §5; the study's reader had one hole, a table without a root.
2. **The rest of the record** ([record/RECORD.md](record/RECORD.md)). After the last line is cured nothing explosive is left (INFERENCE, a sketch of a proof). The waiting frames still grow with program size × name length × work²: 61 MB from a start of 1.5 KB and a price of 200. The bound of §15.13 needs one more term, g·(I + C₀ + 3); text in `record/design-15-13.patch`.
3. **0392 and 0396.** One form is enough: the counted loop with "last value" or "row of all values". Rebuilt: squares and polynomial sum, sum and Fibonacci, each on the reference evaluator and on a model written apart from the author's. All prices agree.
4. **0395.** 1,041 divisions in each of the two libraries on the evaluator with the seven operations, 0 differences. The sign costs 125 to 360 more work at 3 digits, and at 128 digits 2 to 8 % for products and quotients but 78 to 237 % for sums.

## How it was done
One reader for each study, apart from the others; they are subagents. I wrote the definition, `record/`, both pages and this report. I read all four readings, ran the readers' main scripts again (0391 `real`, `forms`, `reader`; 0392 both; 0396 all but `hand.py`; 0395 `values.py div` and `plant`, `extra.py`) and tested every patch with `git apply --check`. All results came out the same, with one exception: today's run with 40 doublings ended for the reader as "out of memory" and for me at the script's time limit.

The evaluators are builds of this repository's sources with OCaml 4.14.1 on Linux, all 18 files equal to their pins: edition 3 at dcb7e119, and the trial merge M1 of 8e5e418d for the operations of 5bcbe505. The author's scripts were read and not run, except `answer.py`, which is itself the proposal.

Planted faults were seen by the check scripts. `record/grow.py` only measures and has none.

**NOT RUN:** any changed evaluator or compiled program; the pinned Windows compiler; full records and outside stops for the new forms; a measurement of physical memory; the author's 0391 trie, the 0392 append programs, and the library's dispatcher in 0395. Each reading has its own list.

Labels: numbers from runs and all verdicts are INFERENCE, statements about files SOURCE, new rules PROPOSED.

Lessons: when one member of a record explodes, measure the whole line by member before curing it; here the visible answer was under 2 % of the bytes (`record/lastline.txt`).
New ideas: PROPOSED · number definitions, sites and choices once at the head of a record, which takes the name length out of every line · pay a built row slot by slot, so that no quote needs the count's value · before a new form is priced, list for each quote which value or size it reads and which event paid for that (this finds the fault of 0392 by reading alone).
