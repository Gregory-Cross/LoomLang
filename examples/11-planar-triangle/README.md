# A certificate that a graph can be drawn without crossings

`planar.0(⟨⟩)` means: the graph of the question can be drawn in the plane without crossings.

The graph is a triangle with the points 0, 1, 2 and the edges [0,1], [1,2], [2,0]. Here everything is counted from 0. Each edge e has two directions, called *darts*: number 2e runs from the point written first to the other, and 2e + 1 runs back. The certificate has these parts:

- `rotations`: for each point, the darts that leave it, in the order in which they stand around it.
- `faces`: the darts around each face, the outer one included. After a dart comes this one: take its opposite dart, and then the next in the rotation where that stands. Here the faces are [0, 2, 4] and [1, 5, 3]. If the graph has several parts, list an outer face for each part that has an edge. A point without edges has an empty rotation and no face.
- `darts`: for each dart five numbers: its point, its place in the rotation, its face, its place in the face, and its opposite dart.
- `forest`: a tree in each connected part, with three numbers for each point: the root of its tree, the number of steps to the root, and the edge towards the root. For a root the last number is the number of all edges, here 3.

The program checks that the lists fit together and counts points − edges + faces, here 3 − 3 + 2 = 2. It does this for each connected part that has an edge. The number is 2 exactly when the order of the darts belongs to a drawing without crossings.

In the second input a dart is missing from a face. It is rejected, and the triangle can still be drawn.

Try 5 in place of the last 4 in the first face: not shown.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: planar.0(⟨⟩)` | 11210 work and 694 construction |
| [input-2.json](input-2.json) | `Result: truth.0(⟨⟩)` | 4815 work and 322 construction |

```sh
python3 examples/run.py 11-planar-triangle
```

Only something about the lists of the certificate is proved, [not that the graph can be drawn](../../reference/lean/E3-shelf/README.md#the-step-that-isnt-in-lean).

Back to [the shelf](../README.md).
