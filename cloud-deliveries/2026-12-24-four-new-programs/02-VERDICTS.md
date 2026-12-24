# The four, one by one

What I wanted from each, written before I opened it: [01-EXPECTED.md](01-EXPECTED.md). *Drawn questions*: 300 different ones for each program, right and wrong evidence, answered by the evaluator and judged by plain Python of mine that shares nothing with the program ([checks/drawn.py](checks/drawn.py), [logs/drawn.txt](logs/drawn.txt)). Three faults planted in each program were all noticed ([logs/planted.txt](logs/planted.txt)). Everything is SOURCE unless marked.

| | Yes | No | Not a question | Wrong |
|---|---:|---:|---:|---:|
| A colours | 94 | 206, five kinds of answer | counted under No | 0 |
| B circuits | 125 | 59, each with an input that I checked | 116 | 0 |
| C 42 points | 39 | 100, each with points that I checked | 161 | 0 |
| D divisor | 122 | 178 | none drawn | 0 |

## A. A colouring that cannot be better: **on the shelf**

**The statement.** As I wanted it, with one condition more: k ≤ n, which every right input meets anyway. Rows must be a graph, both ways round, which I had asked for. The points must stand in rising order; nothing is lost by that.

**Proved of the program, now:** the delivery had proved the mathematics, and of the program only its smallest pieces; the loops were argued by hand. I proved the rest, about 600 lines of Lean. It covers every input of any kind.
**Beside it:** four colours are needed for Nevada and its neighbours, and no evidence of this kind can show it.
**Only tried:** that the evaluator follows the written rules. Prices are measured, not proved.

> If a run of the program answers 1 on the input (n, k, rows, colours, points), then the rows are a simple graph on n points whose chromatic number is k; the program answers 1 exactly if the colouring is proper with k colours and the k points are a clique, so for a graph whose chromatic number is larger than its largest clique it never does.

**Changed:** one form of the graph in place of two. The delivery's second form, a list of 0 and 1 for each row, paid more in all its runs. K4 as the example became ten countries of Europe, and C5 became Nevada.

## B. Two circuits, one function: **on the shelf**

**The statement.** As I wanted it, and better than most: yes and no are both proved, for every input, and an ill-formed circuit gets neither. One gap, closed: the delivery speaks of inputs j < 2ⁿ. That these are *all* choices of 0 and 1 for the n lines was not said; `every_input` proves it, and the theorem now speaks of all choices.

**Proved of the program:** all of it. I built it from nothing, without the delivery's price part, which needs a file (`CostRun623`) that isn't in the repository.
**Only tried:** the prices, and that the evaluator follows the rules.

> If a run answers circuit.0 on (n, A, B), then A and B are well-formed circuits of and, or, exclusive or and not, whose last gates compute the same function from {0,1}ⁿ to {0,1}; if it answers circuit.1(j), these functions differ at the binary digits of j; and every well-formed question with n ≥ 1 gets one of these answers when the allowance is large enough.

**"The run at 16 inputs didn't finish"** was the delivery's own limit of 60 seconds. It finishes here in 107 s, at exactly the price that was foretold: 22053327 work, 5314717 construction, a record of 52 MB.

**Changed:** the examples. A visitor now sees the carry of an addition, the school's way and the fast way, and one forgotten look: 5 + 1 gets a carry that isn't there. `run.py` answers up to 13 input lines; at 14 the numbers in the record pass Python's own limit for decimal digits, and only the evaluator without `run.py` goes on.

**Against it:** it is a cousin of program 18. Same trick, and 17 of its 24 definitions are 18's, of which it needs eight. I still take it, because the question is another one, everybody understands it, and the no names a sum that one can do in one's head.

## C. The 42 points with fewer steps: **not on the shelf**

**The statement.** The one I wanted isn't there. Proved is a lemma on graphs in general, and that the table of the three circles is complete, each beside the program. That the program does what the lemma says is argued by hand.

> On one graph with 42 points the program answered yes, and a yes is argued by hand, not proved, to mean that the graph has no five points all joined and no five without a join; that such a graph exists, so R(5, 5) ≥ 43, has been known since 1989, and is proved for the older program.

**Does the shortcut lose something?** Yes, three things. The program knows three circles (5, 17 and 43 points) with one size of set each (3, 4, 5), not any graph and any s, t. Another graph has to be written as changes of a circle. And above all it loses the proof about the program.

**If the table were wrong, who would notice?** I changed it ([logs/table-c.txt](logs/table-c.txt)).

| Wrong in the table | The 42-point run | Other graphs |
|---|---|---|
| a join of the circle | refuses, so everybody notices | refused too |
| a point of the set of five | **still says yes** | names five points that aren't all joined; who checks them notices |
| the mirror image of that set | **still says yes** | **says yes to a graph that has five points all joined** |

So the run that a visitor repeats doesn't show such a fault. Only a proof about the program does, or somebody who tries the right other graph. The table is right as delivered: my own search finds the same 43 sets of five, all turns of one, and none on the other side.

**Narrow and repeatable, or general and slow?** The choice isn't so hard, for the general program is repeatable too: the plain evaluator finishes the 42 points, in 150 s in `ramsey-compiled`'s run and in 220 s in mine, with other work beside. Only the visitors' script `stream-loop.py` stopped it, at 120 s. With a third argument, the seconds, everybody can run the program whose yes is proved. Nor does the narrow record fit `run.py`: 74 MB, and the limit is 64 MiB. So: the general one, and three minutes of patience.

**What is missing, if somebody wants it all the same:** a proof that the program's twelve definitions do what the lemma says: turning a set by shifts, the lowest digit by `and`, the search among the neighbours, the check of the changes. INFERENCE: 800 to 1200 lines of Lean, measured by A, which took 600 for simpler loops.

## D. The greatest common divisor with its reason: **not on the shelf**

**The statement.** As I wanted it, 0 and 0 included.

**Proved of the program:** nothing; the delivery says so. The mathematics beside it is complete and right. The program has no loop, so the proof about it would be short (INFERENCE: under 150 lines).

> For natural numbers it is proved that g = gcd(a, b) if g divides both and a·u and b·v differ by g in the direction that s states, and that such u, v exist for every a, b; that the program checks just this has been seen in runs, not proved.

**Is Euclid nine times cheaper? No.** That came from one pair, 2^63 + 2 and 2^63 + 1, which Euclid settles in two divisions, with a certificate far larger than needed (u = 2^63 + 2 where 1 does). I measured other pairs with the smallest certificates ([logs/euclid.txt](logs/euclid.txt)):

| Pairs | Euclid, divisions | Euclid, work | Certificate, work |
|---|---:|---:|---:|
| the delivery's pair | 2 | 1341 | 2706 |
| 100 drawn pairs of 64 binary digits, in the middle | 38 | 17934 | 11636 |
| neighbours in 1, 1, 2, 3, 5, 8, … of 64 digits | 91 | 38844 | 11652 |
| 30 drawn pairs of 8 digits | 6 | 844 | 859 |
| 30 drawn pairs of 1024 digits | 607 | 3418234 | 2144907 |

In all 100 the certificate was cheaper. **What is the evidence good for, then?** By hand it is a real help: two divisions and two products in place of 38 divisions. For a machine it saves about a third of the work on drawn pairs, up to 1024 digits, and nothing with small numbers; and whoever finds the certificate has to run Euclid first. That is an honest small use, not a reason to come and see. The shelf has eight better examples of a reason that one can check: 08, 09, 10, 11, 12, 16, 17 and now 21. So: dropped, but not for the reason that the question gave.

One oddity: the generator writes each no-branch twice, so many of the 178 written steps can never be reached. My first planted fault sat in such a copy and nobody could see it.

## What to keep of C and D

| What | Where | When |
|---|---|---|
| C: `clique_routes_iff` in `GraphEdits.lean`: a clique of a changed graph is one of the old graph that lost no join, or contains a new join | with the proof of program 20, as `Shelf4/Ramsey/Changed.lean`, without Loom | when that proof comes in from `dot/0612`; until then it stays on its branch |
| C: the lowest digit of c is `c and (c xor (c − 1))`, and its place is found by dividing by 53 | a note for a second version of program 20: it would serve every graph, and cut its calls from 28000 to about 11900 (`ramsey-compiled`, SHORTER.md, step 1) | if somebody wants the general run shorter |
| D: `sound` and `complete` in `Gcd629.lean` | nowhere now. It is the lemma that a program with inverses modulo m would need | with the first such program |
| D: the measurement above | here | |
| A: the second form of the graph; B: the price part | nowhere | |

The branches stay as they are, so nothing is lost by a no.
