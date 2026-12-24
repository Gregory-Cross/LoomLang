# The largest matching

Take two sets of places, left and right. Places are numbered from 0 on each side. An edge [i,j] joins left i to right j. A *matching* is a collection of edges that share no left or right place. We want as many edges as possible.

A *cover* is a set of places on the two sides together, touching every edge. Any matching has at most as many edges as there are places in a cover: choose one covered end of each matched edge, and no two choices can be the same.

So the program takes a graph, a proposed matching and a proposed cover. If all are right and the two sizes agree, the matching cannot be made larger. The program doesn't search for it.

## Write a claim

```json
{
  "left": 2, "right": 2,
  "edges": [[0,0],[0,1],[1,0]],
  "matching": [[0,1],[1,0]],
  "left_cover": [0,1], "right_cover": []
}
```

All numbers are natural. Edge pairs have exactly two numbers in range. Repeating a graph edge doesn't change the graph. Repeated matching endpoints are not allowed; cover lengths count written positions. The check includes every graph edge and every claimed position, and checks equality of the two sizes. Empty graph with empty certificates works, even if either side is empty. The converter only writes the six named fields as a Loom tuple (arrays are tuples). Missing key or value that isn't a natural or array is a converter error; invalid edge shape/range inside a converted value is checked by Loom.

Save the claim as claim.json. With the E4 Linux evaluator built in ../loom-linux from the named edition changes, run from LoomLang root:

```sh
python3 examples/15-largest-matching/start.py claim.json my-start.json
python3 reference/ocaml/linux-quickstart.py ../loom-linux run my-start.json
```

Result 1 says the submitted matching is maximum. Result 0 says the graph or certificate has not passed the checks, not that the graph lacks a large matching. A cut, interruption or refused start isn't a no. The two allowances are separate.

## Find the claim

Save only left, right and edges to graph.json. Then:

```sh
python3 examples/15-largest-matching/finder.py graph.json claim.json
```

The Python finder follows paths that add an edge to the matching without losing its matching property. When none can be found, the reachable places identify a cover. It is an untrusted helper; Loom checks its result. The finder is limited to 10,000 total vertices and 100,000 listed edges; evaluator document, stack, allowance and record limits are separate.

The proof uses explicit arrays to keep sites and indices easy to follow. The new E4 bitwise and/or operations combine the natural 0/1 tests. No shortest price representation or compiler optimization is claimed.

The two supplied claims are [input-1](input-1.json), result1 at 6042 work/359 construction, and [input-2](input-2.json), result1 at 7253/429. [Wrong certificates](wrong-certificates.json) contains labelled examples that must return0; copy the input member of any one into claim.json. The [empty graph](graph-empty.json) has a matching and cover of size0. [Answers](answers.json) binds the two examples. Work and construction count logical events, not time or memory. The page's own quickstart helper keeps a record of at most 64MB; larger author panel runs were streamed and are not promised to finish through this helper.
