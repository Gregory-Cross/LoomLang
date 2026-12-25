# Check a solution of your own

*I have a problem and a solution, perhaps from another program. Is the solution right?*

A Loom program can check a **certificate**: a few numbers from which the claim follows. It doesn't search. This page does it for one question, **is this the cheapest walk from one point to another?**, with program [09-shortest-walk](../../examples/09-shortest-walk/README.md) of the shelf. You need the evaluator from [page 1](RUN.md#the-reference-evaluator-on-linux). Type everything in the folder `LoomLang`.

## 1. Write one file

Number your points from 1. Copy [own/walk.json](own/walk.json) to `my-walk.json` and change the copy:

```sh
cat docs/start/own/walk.json
```

```json
{
"data": {
  "question": {
    "n": 4, "s": 1, "t": 4,
    "edges": [
      [1, 2, 2],
      [1, 3, 5],
      [2, 3, 1],
      [2, 4, 7],
      [3, 4, 3]],
    "claim": "distance", "distance": 6},
  "evidence": {
    "P": [0, 2, 3, 6],
    "path": [1, 3, 5],
    "S": [1, 1, 1, 1],
    "T": [1, 1, 1, 1]}},
"grant": {"W": 10000000, "C": 10000000}
}
```

| Member | What to write |
|---|---|
| `n`, `s`, `t` | how many points; the start; the end |
| `edges` | `[1, 2, 5]` leads from 1 to 2 and costs 5. **A road for both ways takes two lines.** Costs are whole numbers and may be negative. (If a walk from the start to the end can pass a round trip that costs less than 0, no walk is cheapest, and no certificate exists.) |
| `distance` | what the cheapest walk costs, by your solution |
| `P` | for each point, in order, the least cost from the start to it. Most programs that find cheapest walks give you these numbers. They are the certificate: if along no edge the number grows by more than the edge costs, no walk is cheaper |
| `path` | the walk, as **the places of its edges in the list**, counted from 1, not as points. Here 1, 3, 5: from 1 to 2, from 2 to 3, from 3 to 4. If the start is the end, write `[]`. Leave out round trips that cost 0: the walk may have at most `n` − 1 edges. If no walk leads to the end, this page can't show that |
| `S` | a 1 for each point that can be reached from the start. For any other point write 0 here and 0 at its place in `P` |
| `T` | a 1 for each point. (Only if a round trip that costs less than 0 can be reached from the start: write 0 here, and 0 in `P`, for each point from which no walk leads to the end) |

Leave `claim` and `grant` as they are.

## 2. Hold it against your problem

**The checker sees only this file.** It can't know what you meant. A road that you forgot, typed one way only or gave a wrong cost still gets its `shown`, for the wrong map. So before you run it:

- Count: a map of 12 roads for both ways has 24 lines.
- Read each line aloud with the names of its points, beside the map and not beside the program that made the solution.
- Do the same with the edges that `path` names.

## 3. Run the checker

```sh
python3 examples/run.py 09-shortest-walk --input docs/start/own/walk.json
```

```text
09-shortest-walk walk.json | Result: shortest.0(⟨6,0⟩) | 10406 work and 638 construction | shown
```

For your own file, write `my-walk.json` at the end.

| The line ends with | Meaning |
|---|---|
| `shown` | In the file as you wrote it, no walk from `s` to `t` costs less than `distance`, and one costs just that, if the checker is right and the evaluator ran it correctly. That the program is right is [proved](../../reference/lean/E3-shelf/README.md) by the written rules; that `run.py` and the evaluator follow them is tested, not proved. |
| `not shown` | These numbers don't show the claim, and the program doesn't say which of them is at fault. The claim may still be true. |
| `nothing shown` | The run gave no answer, or the numbers show another distance than you claimed. |

`Nothing compared:` means that nothing was run. The words after it say why: most often the file has another form than the one above.

Try a wrong claim: in a copy of `walk.json` write 5 for `distance` and 5 for the last number of `P`. The line then ends with `not shown`.

**How large?** From about 60 edges on, the line says `No answer: stdout-cap`: the record grew too long to keep. Then count it instead:

```sh
python3 examples/run.py 09-shortest-walk --input docs/start/own/walk.json --prepare --records my-start
python3 docs/start/stream-loop.py ../loom-linux my-start/09-shortest-walk-walk.start.json
```

For your own `my-walk.json` the second name ends with `-my-walk.start.json`. Take a new folder in place of `my-start` each time. This prints the result without `shown`. `shortest.0(⟨a,b⟩)` says that the cheapest walk costs a − b: compare that with your claim. (b is 0 unless the cost is negative.) `stream-loop.py` ends a run after 120 seconds. In our trial a map of 60 points and 539 edges took 16.

## Another question?

Programs 08 to 13, 16, 17, 21 and 23 to 25 of [the shelf](../../examples/README.md) take other certificates in the same way: the page of each says what its numbers mean, and its `input-1.json` is a file to copy. For a problem that has no checker yet, [write one](WRITE.md). A good checker says no to everything that isn't a right certificate, also to a list that is too short or names a place twice.
