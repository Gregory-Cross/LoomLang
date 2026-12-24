# Sorting networks: 0600 and its rivals

SOURCE unless marked. Raw rows: `results/networks.jsonl`. Seconds were taken with two or three other runs beside, so they are rough.

## What the program says (read before its report)

Input ⟨n, ⟨⟨i,j⟩, …⟩⟩. Wire i gets the smaller, wire j the larger number.

- `sorting.0(⟨⟩)`: i < j < n for every comparator, and the network sorts all 2^n inputs of zeros and ones, so all inputs.
- `sorting.1(x)`: also a right network, and the input whose wire i holds digit i of x comes out unsorted.
- `truth.0(⟨⟩)`: not such a network. No answer about sorting. A pair written the other way round, ⟨j,i⟩, falls under this.

## The mathematics, done again

**Zero-one principle.** Let t be a number and h(x) = 1 if x ≥ t, else 0. h never reverses an order, so min(h(x), h(y)) = h(min(x, y)), and the same for max. By induction over the comparators, the network N satisfies N(h(x₁), …) = h(N(x₁, …)), wire by wire. If N leaves u before v with u > v, take t = u: the input h(x) comes out with 1 before 0. So a network that sorts all inputs of zeros and ones sorts everything. The other direction is trivial.

**Place x of the long numbers is the run on input x.** At the start wire i holds the number C_i whose digit at place x is digit i of x, for x < 2^n: blocks of 2^i zeros and 2^i ones in turn. `and` and `or` act on each place alone, and on single digits they are min and max. So if before a comparator the digits at place x are what the run on x has on its wires, they are afterwards.

**The answer.** x comes out unsorted exactly if some wire k has 1 and wire k + 1 has 0 at place x. The program joins C_k and not C_(k+1) over all k by `or`. The result is 0 exactly for a sorter; otherwise halving finds a place with a 1. All places are below 2^n, since the mask with which "not" is taken has 2^n ones.

## The proofs

A subagent built and attacked them, I read the statements and ran part of it again: the pins on the original (no error), and two of the changes from their differences (7 and 3 errors in the pins, all of B's modules still building). Details, statements and all definitions in full: `proofs/`.

- Built once from nothing: 25 modules, one thread, 54 s, all exit 0. Axioms only `propext`, `Classical.choice`, `Quot.sound`.
- **`check_run_sound`**: any run, with any input and allowance, that returns yes or no is right, for every n. **`typed_returns`**: every right network gets one of the two right answers from some allowance on. **`malformed_no_claim`**: nothing else gets yes or no. Together: a sorter gets its yes, exactly; `yes_iff` in the pins says it in one line, B doesn't.
- **Not proved:** any price. B's bound is an argument by hand, which nobody here checked.
- The program in Lean is the one in the JSON, compared in three ways, one with a planted fault.

| Change, with all proofs still building | B's own checks | Our pins |
|---|---|---|
| "sorted" is never true, so a no says nothing | silent | noticed |
| "right network" means "the program accepted it" | silent | noticed |
| "zeros and ones" holds for every list | silent | noticed |
| the theorem speaks only of runs with allowance 0 | silent | noticed |
| a yes speaks only of inputs that are sorted already | silent | noticed |

As with the two earlier deliveries: the proofs are right, and nothing would notice if a word under them were emptied.

## The rivals

All in `networks/nets.py`. They take the same input, give the same kind of answer and refuse the same (a no may name another x than B's).

- **Case by case, edition 3.** A wire holds 0, 1 or *free*. If a comparator meets one free wire, or none, one of the two orders is right for sure. If two free wires meet, the outcomes are (0,0), (0,1), (1,1): that is "0 and free" or "both 1". The wires stand in a tree with four branches at each fork.
- **Two digits for each wire, edition 4.** The same cases, all wires in one number of 2n digits; a change is one `xor`.
- **Shorter with long numbers, edition 4.** B's idea on the tree.

**How many cases.** A network that sorts leaves at most one wire free. Of u free wires one case leaves u − 1, the other u − 2. So the number of cases is a Fibonacci number, 1, 2, 3, 5, 8, …, for *every* sorting network: 5 for 4 wires, 987 for 15, about 1.62^n. The long numbers have 2^n digits. **So for edition 3 the work grows more slowly, and B can't catch up.**

Networks that sort (Batcher's, as B has them), work; lines of the record:

| Wires | 0600 | Shorter with long numbers | Case by case, **edition 3** | Two digits, edition 4 |
|---|---|---|---|---|
| 4 | 12,110; 2,250 | 6,868; 1,356 | 3,314; 1,924 | 7,927; 1,320 |
| 5 | 25,275; 4,093 | 18,396; 3,535 | 10,822; 6,080 | 16,618; 2,613 |
| 6 | 45,822; 5,904 | 34,662; 4,470 | 18,090; 10,908 | 33,515; 4,953 |
| 8 | 176,876; 11,090 | 149,803; 6,645 | 52,638; 34,592 | 127,600; 16,353 |
| 10 | 921,458; 20,478 | 809,001; 10,668 | 154,696; 107,590 | 456,339; 54,544 |
| 12 | 4,766,301; 30,963 | 4,045,445; 13,953 | 470,791; 335,917 | 1,570,098; 173,247 |
| 14 | 25,156,097; 44,565 | 19,672,806; 17,738 | 1,470,491; 1,064,599 | NOT RUN |
| 15 | 57,803,211; 52,913 | 43,278,340; 19,761 | NOT RUN | NOT RUN |
| Seconds at 12 / 14 | 3.3 / 15 | 1.8 / 17 | 35 / 110 | 18 / – |

With the first comparator missing, case by case stops at the first bad case: at 14 wires 35,838 work and 13,093 lines, against 25,939,602 and 44,939. There edition 3 wins in both at every size that I ran.

**From which n does B win?**
- **On work: never**, measured from 4 to 14, and for larger n by the count of cases (INFERENCE).
- **On lines, for networks that sort: from 5 wires on.** In bytes from 5 on too (11.7 MB against 22.8). In time from 5 on.
- **For networks that fail: not seen**, if the fault shows early.

**Is it the example for edition 4 that needs no certificate? Yes, but for the record, not for the price.** It needs no certificate, both answers are proved, and at 12 wires the record is 11 times shorter (24 times with the shorter program). But edition 3 answers without a certificate too, for a tenth of the work.

**Tests.** 94 random questions with up to 7 wires (49 yes, 32 no, 13 refused), all four programs: none wrong against all 2^n inputs in Python. 24 failing networks with 8 to 16 wires: 23 right each for case by case and two digits, one had no answer in 40 s. Of 24 planted changes 21 were noticed on up to 6 wires, the other three only touch wires from 8 on and were noticed there. `results/networks-*.txt`, `results/planted.txt`.

## On the shelf

`patches/03-sorting-network.patch`: B's program as 18-sorting-network, unchanged in meaning (same definitions and pool, one definition on a line), with the page, a network of 8 wires and the program case by case. `patches/04-network-proofs.patch`: the proofs in a folder of their own, `reference/lean/E4-network`. 305 declarations became 229 and 89 warnings none; B's generated intermediate texts and unused lemmas are gone. `lake build` builds it, and the pins are part of the build: it fails for each of the five changes, planted again in the cleaned files (`proofs/clean/replanted.md`, run by the subagent). `lake exe check` compares the proved program with the JSON of the shelf; with `and` changed to `or` it names `step`, `bad` and `find` (run by me, as was the build).
