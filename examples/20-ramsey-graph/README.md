# A graph with no five points all joined or all apart

`ramsey.0(⟨⟩)` means: the graph of the input has no s points that are all joined to each other and no t points of which no two are joined. So R(s, t) is greater than n, its number of points.

R(s, t) is the least n for which *every* graph on n points has such s or such t points. One graph without them settles all smaller n too: take away points.

An input is `[n, s, t, rows]`. Row i is a number whose binary digit j, counted from the right and from 0, is 1 if the points i and j are joined. [input-1.json](input-1.json) is the pentagon: 5 points, s = t = 3, rows 18, 5, 10, 20, 9. It has no triangle and no three points apart, so R(3, 3) is at least 6. In [input-2.json](input-2.json) the points 0 and 2 are joined as well.

The program first checks the rows: there are n, each below 2^n, no point is joined to itself, and i is joined to j as j to i. It also asks that s and t are at least 1. If not, the answer is `truth.0(⟨⟩)`, or `option.0(⟨⟩)` for something other than numbers in the right places. Neither says anything about a graph. Then it goes through the points in rising order and keeps, as one number, the points that fit all those chosen so far: each choice takes the `and` of that number and a row, or, for points that are apart, what the row leaves out.

The other two answers name the points, as binary digits. `ramsey.1(7)` names 0, 1 and 2, since 7 is 111 in binary: they are all joined. `ramsey.2(…)` names points that are all apart. Such an answer is about this graph only. R(3, 3) stays at least 6.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: ramsey.0(⟨⟩)` | 24442 work and 1709 construction |
| [input-2.json](input-2.json) | `Result: ramsey.1(7)` | 11505 work and 774 construction |

```sh
python3 examples/run.py 20-ramsey-graph
```

## 42 points

> R(5, 5) ≥ 43 has been known since Exoo's colouring of 1989. This run checks one such graph on 42 points once more, by a program whose answer `ramsey.0` is proved to be right in a model of Loom's rules; it says nothing about graphs on 43 points, gives no upper bound, and doesn't determine R(5, 5).

[graph-42.start.json](graph-42.start.json) holds the graph. It comes from 43 points on a circle, joined if their distance along the circle is 1, 2, 7, 10, 12, 13, 14, 16, 18, 20 or 21. Point 0 is taken away, and so are 16 joins: 4–5, 5–6, 6–7, 7–8, 13–14, 14–15, 15–16, 16–17, 23–24, 24–25, 30–31, 33–34, 39–40, 40–41, 41–42 and 11–32. Then each number is lowered by 1. (Exoo, *Journal of Graph Theory* 13, 1989, 97–98, as given by Ge and others, arXiv 2212.12630.)

The run pays 23,089,655 work and 2,194,134 construction, and its record has 6.5 GB, too much for `run.py`. We ran it twice on Linux: with the evaluator, and as a program that `compiler/linux-compile.py` made as a trial. Both wrote the same 6,460,543,317 bytes, with the answer `ramsey.0(⟨⟩)`. The evaluator needed about 150 seconds, the compiled program about 35. `python3 compiler/linux-compile.py examples/20-ramsey-graph/graph-42.start.json ../graph-42 --evaluator ../loom-linux/evaluator` does both runs again and keeps no record.

**You can repeat it** on Linux with the evaluator alone. This keeps no record and allows 900 seconds; in the folder `LoomLang`, type `python3 docs/start/stream-loop.py ../loom-linux examples/20-ramsey-graph/graph-42.start.json 900`. With other work on the machine it took us 220 seconds. It must end with `Result: ramsey.0(⟨⟩)`, 23089655 work and 2194134 construction.

**What is proved, and what isn't.** The proof is about the program and a model of edition 4 in Lean. It covers every input. It stands in [Shelf4/Graph](../../reference/lean/E4-shelf/Shelf4/Graph/Answered.lean): `graphRun` says what the answers mean, `returns42` that this graph gets its yes, and `Textbook.graph42` that a graph on fewer than 43 points need not have five points all joined or all apart. For the last two Lean's kernel did the search a second time, without Loom. [What is proved](../../reference/lean/E4-shelf/README.md#what-is-proved) says it in words. That the evaluator, the compiler, gcc and the machine follow the model isn't proved; the equal records are evidence for it. That a number R(5, 5) exists at all is Ramsey's theorem of 1930 and isn't shown here.

Back to [the shelf](../README.md).
