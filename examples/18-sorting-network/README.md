# Does a sorting network sort every input?

A sorting network is a fixed plan for putting numbers in order. Each number travels on a wire. A *comparator* `[i,j]` with i < j looks at wires i and j, puts the smaller number on i and the larger one on j. In the end the smallest should be on wire 0, and so on upwards. Here are four wires and five comparators, done from left to right:

```text
[0,1] [2,3] [0,2] [1,3] [1,2]
```

Take 4, 3, 2, 1. The first two comparators make it 3, 4, 1, 2, the next two 1, 2, 3, 4, and the last changes nothing. But does it work for every input? The program answers that. You need the evaluator from [page 1](../../docs/start/RUN.md#the-reference-evaluator-on-linux). You give the program only the number of wires and the comparators: no inputs, and no *certificate*, as the other programs of the shelf need it to check a claim.

- `sorting.0(⟨⟩)`, **yes**: the network sorts every list of natural numbers.
- `sorting.1(x)`, **no**: here is an input that comes out unsorted. Write x in binary; its lowest digit goes on wire 0, the next on wire 1, and so on. So `sorting.1(1)` with four wires is the input 1, 0, 0, 0.
- `truth.0(⟨⟩)`: this isn't a network, for example because i < j fails, or a wire doesn't exist. It says nothing about sorting.

If the run stops because an allowance ran out, that says nothing either.

The first two inputs in this folder are the network above, which gets a yes, and the same without its first comparator, which gets `sorting.1(1)`. Check the no by hand: put 1, 0, 0, 0 through `[2,3] [0,2] [1,3] [1,2]`. You get 0, 0, 1, 0: the 1 stands before a 0.

## How it works

**Zeros and ones are enough.** Suppose some input comes out with a larger number u before a smaller one. Write 1 for every number that is at least u, and 0 for the others. This never reverses the order of two numbers, so each comparator does the same as before, and a 1 comes out before a 0. So if all inputs of zeros and ones come out sorted, everything does.

**All of them at once.** With n wires there are 2^n such inputs. The program numbers them from 0 and gives each wire one long number: its digit at place x is what input x puts on that wire. For four wires these are four numbers of up to 16 digits. For zeros and ones, the smaller is `and` and the larger is `or`. So one `and` and one `or` carry out a comparator for all inputs together. In the end the program compares each wire's number with that of the next wire. Where the first has 1 and the second has 0 at the same place x, input x isn't sorted. If there are such places, it finds one by asking again and again which half of the digits holds one.

In [program.json](program.json), `column` and `build` make the long numbers, `valid` checks the comparators, `step` does one of them, `bad` collects the unsorted places and `find` picks one.

## What that gains, and what not

Every run writes a **record**, a file with about one line for each step and what was paid for it. *Work* pays for effort, *construction* for new values.

[case-by-case.json](case-by-case.json), by another author, answers the same question on edition 3, without long numbers. Each wire holds 0, 1 or *free*, which means it can still be either. Only where two free wires meet in a comparator, the program goes through two cases: wire i gets 0 and wire j stays free, or both get 1. That covers all outcomes: either the smaller number is 0, and the larger can be either, or both are 1. Of u free wires the first case leaves u − 1 and the second u − 2, and a network that sorts goes on until one is left at most. So the number of cases is a Fibonacci number for every such network: 987 for 15 wires, instead of 32768 inputs.

| Wires, comparators | This program, work and lines of the record | Case by case, edition 3 |
|---|---|---|
| 4, 5 ([input-1](input-1.json)) | 12110; 2250 | 3314; 1924 |
| 5, 9 ([wires-5](wires-5.json)) | 25275; 4093 | 10822; 6080 |
| 8, 19 ([wires-8](wires-8.json)) | 176876; 11090 | 52638; 34592 |
| 12, 42 ([wires-12](wires-12.json)) | 4766301; 30963 | 470791; 335917 |

The four networks are Batcher's *odd-even merge sort* (K. E. Batcher, *Sorting networks and their applications*, 1968): sort each half of the wires, then merge the halves. [network.py](network.py) writes this network for any number of wires, and `python3 examples/18-sorting-network/network.py 12` prints the last file. The allowance that it writes is enough up to 12 wires. There are networks for 12 wires with fewer comparators.

In none of our runs, from 4 to 14 wires, did the long numbers save work: edition 3 pays less, at 12 wires a tenth. **What they save is record, if the network sorts:** in our runs it is shorter from 5 wires on, at 12 wires 11 times, and there the run takes about 3 seconds instead of 35. If one doesn't, the other program can stop at the first bad case. If that comes early, it wins in both.

To see the row with 8 wires, in the folder `LoomLang`:

```sh
python3 examples/run.py 18-sorting-network --input examples/18-sorting-network/wires-8.json
python3 examples/18-sorting-network/case-by-case.py examples/18-sorting-network/wires-8.json my-cases.json
python3 docs/start/stream-loop.py ../loom-linux my-cases.json
```

The last command must say 52638 work and 34592 lines. The first one shows the work only. For 5 wires write `wires-5.json` instead, in both places.

With each further wire the long numbers get twice as many digits. `run.py` ends a run after 30 seconds, and also when its record reaches 64 MiB. In our runs 9 wires went through and 10 didn't: `No answer: stdout-cap`. For more wires `run.py` only writes the start, into a new folder, and `stream-loop.py` runs it without keeping the record. So for 12 wires:

```sh
python3 examples/run.py 18-sorting-network --input examples/18-sorting-network/wires-12.json --prepare --records my-net-12
python3 docs/start/stream-loop.py ../loom-linux my-net-12/18-sorting-network-wires-12.start.json
```

It says 4766301 work and 30963 lines, after about 3 seconds. The other program takes `wires-12.json` in the way shown for 8 wires.

## Your own network

Copy `input-1.json`, change the wires and comparators and add `--input` with your file. Say yes or no before you run it. If you get `Stopped`, raise `W` and `C`, the allowances for work and construction.

What yes and no mean here has been [proved](../../reference/lean/E4-shelf/README.md) with the proof checker Lean, for every network and every number of wires, if the program is run by the rules of edition 4 as they are written down in Lean. That the evaluator follows these rules, and the program `case-by-case`, have been tested, not proved.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json), the network above | `Result: sorting.0(⟨⟩)` | 12110 work and 1050 construction |
| [input-2.json](input-2.json), without its first comparator | `Result: sorting.1(1)` | 12348 work and 1099 construction |
| [wires-5.json](wires-5.json), 5 wires and 9 comparators | `Result: sorting.0(⟨⟩)` | 25275 work and 2422 construction |
| [wires-8.json](wires-8.json), 8 wires and 19 comparators | `Result: sorting.0(⟨⟩)` | 176876 work and 22206 construction |

```sh
python3 examples/run.py 18-sorting-network
```

Back to [the shelf](../README.md).
