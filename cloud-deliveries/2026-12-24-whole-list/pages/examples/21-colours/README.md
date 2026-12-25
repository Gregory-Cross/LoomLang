⟦21⟧# How many colours does a map need?

`1` means: k colours are enough to give joined points different ones, and fewer are not.

Take ten countries of Europe. Two are joined if they have a common border in Europe, and joined countries must get different colours. Four colours are enough:

| Colour | Countries |
|---|---|
| 0 | Belgium, Switzerland, Spain |
| 1 | France, the Netherlands, Austria, Portugal |
| 2 | Germany, Italy |
| 3 | Luxembourg |

Would three do? No, and one look shows it: Belgium, France, Germany and Luxembourg all have borders with each other, so these four need four colours. **A colouring shows that k are enough, k points that are all joined to each other show that fewer aren't.** Neither shows the number alone. The program checks both and doesn't search for either.

An input is `[n, k, rows, colours, points]`. It stands in the file under `data`; `grant` is the allowance, W for work and C for construction. The countries are numbered from 0 in the order Belgium, France, Germany, Luxembourg, Netherlands, Switzerland, Austria, Italy, Spain, Portugal. Row i is a number whose binary digit j, counted from the right and from 0, is 1 if i and j are joined. Belgium's row is 30, in binary 11110: it is joined to 1, 2, 3 and 4. Then come the colour of each country, below k, and the k points that are all joined, in rising order.

The other answers say what was wrong first:

| Answer | What was wrong |
|---|---|
| `2` | not an input of this form, or k is larger than n |
| `3` | the rows aren't a graph: a digit too many, a point joined to itself, or i joined to j but not j to i |
| `4` | a colour isn't below k, or two joined points have the same one |
| `5` | the points aren't in rising order, or one isn't below n, or two of them aren't joined |

If several things are wrong, the program names the one it meets first: it looks at the rows, then the colours, then the points. None of these answers says anything about the number of colours.

## Where it doesn't help

The second input is Nevada with the five states around it: California, Oregon, Idaho, Utah, Arizona, numbered from 0 in this order, Nevada first. These five form a ring, and each has a border with Nevada. Two colours don't do for a ring of five, so it needs three, and Nevada a fourth. Four is right, and the colouring in the input is right too. But no four of these states are all joined. The program gets Nevada, California, Oregon and Idaho, finds that California and Idaho have no common border, and answers `5`. Any other four fail as well: for this map there is no evidence of this kind. ⟦!23⟧A search through all colourings would settle it, but this program makes none.⟦/⟧⟦23⟧A search through all colourings would settle it, but this program makes none. [Program 23](../23-refutation/README.md) checks evidence of another kind that three colours aren't enough here.⟦/⟧

## What is proved

With the proof checker Lean ([reference/lean/E4-shelf](../../reference/lean/E4-shelf/README.md)), if the program is run by the rules of edition 4 as they are written down there: if a run answers `1`, then k is the least number of colours, whatever the input and the allowance. Every input with right evidence gets `1`, if the allowance is large enough, and every other that the edition lets in gets `2`, `3`, `4` or `5`. Which of these four stands for what, as in the table above, has been tested, not proved. That Nevada's map needs four colours and has no such evidence is proved too. That the evaluator follows the rules has been tested, not proved; that the borders above are those on the map you can check yourself.

⟦8⟧**How much to allow.** For n points and k colours there is a proved number that is enough if the evidence is right:

| Points, colours | Work | Construction |
|---|---|---|
| 6, 4 | 22951 | 1379 |
| 10, 4 | 56013 | 3797 |
| 20, 4 | 231702 | 19800 |
| 50, 5 | 1899811 | 233531 |

With fewer points or colours, less is enough too. So if a run is allowed that much and says anything but `1`, also that it was stopped, the evidence isn't right. For wrong evidence it need not be enough: with a first row of four thousand binary digits the ten countries run out of it. The formula is `allowance` in [Allowance.lean](../../reference/lean/E4-shelf/Shelf4/Colours/Allowance.lean).

⟦/⟧| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json), ten countries | `Result: 1` | 35008 work and 2332 construction |
| [input-2.json](input-2.json), Nevada | `Result: 5` | 14904 work and 973 construction |

```sh
python3 examples/run.py 21-colours
```

**Your own map:** copy `input-1.json`, change it, and add `--input` with your file. It needs edition 4 (profile `a4-pair`), as `run.py` knows.

Back to [the shelf](../README.md).
⟦/⟧