# Conditions that nothing can satisfy

`1` means: no choice of true and false satisfies all the conditions.

Nevada and the five states around it need four colours. [Program 21](../21-colours/README.md) can't show that three don't do: no four of these states all have common borders, so its kind of evidence doesn't exist. Here is another kind, and it exists whenever something is impossible.

**The conditions.** A variable is true or false. A condition is a list of variables, some with a *not*, and says that at least one of them is right. For the map there are 18 variables: variable 3i + c + 1 says that state i has colour c, for the states 0 to 5 (Nevada, California, Oregon, Idaho, Utah, Arizona) and the colours 0, 1, 2. The first condition, `[1, 2, 3]`, says that Nevada has a colour. `[-1, -4]` says that Nevada and California don't both have colour 0: not 1, or not 4. There are 36 in all. Many puzzles, timetables and circuits can be written like this.

**The evidence** is a list of steps. Each step is a new condition that follows from earlier ones, and the last is the empty list `[]`. An empty condition is never satisfied. So if every step follows, all the conditions together can't be satisfied either.

**How a step is checked,** with a small example. These four conditions in two variables can't all hold; they are numbered from 0:

| Number | Condition | Why |
|---|---|---|
| 0, 1, 2, 3 | `[1, 2]`, `[-1, 2]`, `[1, -2]`, `[-1, -2]` | given |
| 4 | `[2]` | `[0, 1]`: suppose not 2. Then 0 needs 1 to be true. Then nothing in condition 1 is right |
| 5 | `[]` | `[4, 2, 3]`: 4 needs 2 to be true. Then 2 needs 1 to be true. Then nothing in 3 is right |

A step is the new condition with the numbers behind it: here `[[2], [0, 1]]` and `[[], [4, 2, 3]]`. The program supposes that the new condition fails, so that everything in it is wrong. Then it goes through the numbers in the order in which they stand. Each condition named must have just one entry left that isn't wrong yet; that one must then be right. When a condition has none left, that is a contradiction, and the step follows; numbers after that one aren't looked at. A number that is used must belong to a condition before the step.

The whole file for this example:

~~~json
{"data": {"question": {"clauses": [[1, 2], [-1, 2], [1, -2], [-1, -2]]},
          "evidence": {"steps": [[[2], [0, 1]], [[], [4, 2, 3]]]}},
 "grant": {"W": 100000, "C": 10000}}
~~~

`grant` is the allowance, *W* for work and *C* for construction, the two things that a run pays with. The steps are numbered on from the conditions: here there are 4, so the first step has number 4.

| Answer | What it means |
|---|---|
| `1` | the steps are right up to the first empty one: the conditions can't all be satisfied |
| `⟨k⟩` | the step with number k doesn't follow as the evidence says; or all steps follow, none is empty, and k is the number that the next would have |

`⟨k⟩` says nothing about the conditions. In the second input one number is left out of a step, and the map still has no such colouring.

**A yes speaks of the conditions that were handed in,** not of the map. That these 36 say what a colouring with three colours is, you check yourself. Leave one out by mistake, and a yes still holds for the map; put a wrong one in, and it doesn't.

## Six people

Among six people there are always three who all know each other, or three of whom no two do. The third input shows it, with one variable for each of the 15 pairs. For each three people one condition says that they don't all know each other, and one that some two of them do: 40 conditions. In 32 steps they come to a contradiction. With five people it can be avoided, so then there is no evidence.

## Evidence from a solver

To find the steps is the hard part, and programs called *SAT solvers* do it. They read conditions from a file in DIMACS form and can write a proof, as DRUP, DRAT or LRAT. A script turns such files into an input:

```sh
python3 examples/23-refutation/from_solver.py examples/23-refutation/eight.cnf examples/23-refutation/eight.lrat > my-input.json
python3 examples/run.py 23-refutation --input my-input.json
```

The answer is `1`. `eight.cnf` is an example of the DIMACS form: a line `p cnf`, the numbers of variables and of conditions, then each condition with a 0 after it. In an LRAT proof each step has a number, its condition, and the numbers behind it. These files count conditions from 1; the script changes that. `eight.drup` is the same proof without the numbers behind each step; the script then looks for them. A solver may also use steps of the kind RAT, which can take solutions away as long as one is left. Those don't follow from the conditions, and the script refuses them. Many solvers have a setting that avoids them.

**How large?** `run.py` keeps a record of 64 MiB at most. That is enough for about 350 numbers of conditions, counted over all steps; the map has 94, the six people 111. Without that limit the evaluator gets through some 8,000 in a minute. Proofs from real solvers often have millions: this program is for small ones.

## What is proved

With the proof checker Lean ([reference/lean/E4-shelf](../../reference/lean/E4-shelf/README.md)), if the program is run by the rules of edition 4 as they are written down there: if a run answers `1`, no choice of true and false satisfies the conditions, whatever the input and the allowance. If the steps are right, the answer is `1` when the allowance is large enough. That the evaluator follows the rules has been tested, not proved. That `run.py` hands over your conditions as they stand in the file has been tested too; for the program it turns each condition into two numbers, whose binary digits say which variables stand in it, plain and with a *not*.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json), three colours for Nevada and its neighbours | `Result: 1` | 63368 work and 5948 construction |
| [input-2.json](input-2.json), one number left out | `Result: ⟨38⟩` | 26590 work and 2587 construction |
| [input-3.json](input-3.json), six people | `Result: 1` | 63984 work and 5360 construction |

```sh
python3 examples/run.py 23-refutation
```

**Your own:** copy `input-1.json` to `my-input.json`, change it, and run it in the folder `LoomLang` with `python3 examples/run.py 23-refutation --input my-input.json`. Variables are numbered from 1, conditions from 0. The program is written for [edition 4](../../docs/start/EDITION-4.md); `run.py` sees to that. If work or construction runs out, raise `W` or `C`; how far at most, the next section says.

## How much to allow

The script works it out before the run:

```sh
python3 examples/run.py 23-refutation --cap
```

By hand: *digits* are binary digits. Let there be m conditions, not counting the steps, and s steps. Behind each step stands a list of numbers; let r be the lengths of these lists added up. Let B be the largest of: 2; the highest variable, 7 if x₇ is the last that you use; the digits of m + s; the digits of the greatest number in these lists; the digits of (the length of the longest of these lists + 2). Let p be the digits of 4B + 4. No run pays more than this, and this much is always enough:

- work: (m + 1) · (25B + 20p + 38) + (r + s + 1) · (54B + 48p + 68) + (s + 1) · (17B + 12p + 40) + 9B + 4p + 29
- construction: (m + 1) · (3B + 6) + (r + s + 1) · (8B + 8) + (s + 1) · (2B + 4) + B + 2

It holds for right steps and for wrong ones, for every question that `run.py` takes. That is [proved](../../reference/lean/E4-shelf/README.md) (`RefuteCap.capped`), for runs that nobody interrupts, by the written rules of edition 4. It says that the run ends with an answer, not that the answer is yes. It says nothing about seconds, memory or the length of the record, nor whether the evaluator follows the rules. For an input of another form, which `run.py` never makes, nothing is proved about the price.

For the small example above m = 4, s = 2 and r = 5, so B = 3 and p = 5: 5354 work and 366 construction. The map pays about a third of its cap. The greatest variable counts most: if you use 1, 2 and 1000, number them 1, 2 and 3.

Back to [the shelf](../README.md).
