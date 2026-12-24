# The largest flow

Imagine pipes with nonnegative whole-number capacities. A directed edge is [from,to,capacity]; a parallel edge is a separate pipe. A loop is permitted, as is a pipe entering the source or leaving the sink. A flow assigns a number no larger than capacity to every written edge. At each interior place the incoming and outgoing sums must agree. At the source, outgoing minus incoming is the value; at the sink incoming minus outgoing is the same value.

Use network.json: places 0..3, source 0, sink 3, edges 0→1(3), 0→2(2), 1→2(1), 1→3(2), 2→3(3). The flow [3,2,1,2,3] has value 5. Take the cut containing place 0 only, written as number 1. Its outgoing capacity is 3+2=5. Every flow has value at most the capacity across this cut, so the submitted flow is largest.

The submitted certificate is [n,source,sink,edges,cut,value], with each edge [from,to,capacity,flow]. The cut is a natural whose bit i indicates place i; bit 0 is low, no bit past n−1 is allowed, source bit 1 and sink bit 0. A repeated edge still needs its own flow. In cycle-certificate.json, the source has total outgoing 5 and incoming 2, the sink incoming 4 and outgoing 1, value 3, cut 3 (places 0,1), and the loop at1 carries 7 but cancels in the balance. Only 1→2 crosses from cut side to other; its capacity3 proves optimality.

From this directory, on the named E4 reference source:
```sh
python3 -B finder.py network.json > certificate.json
python3 -B start.py certificate.json > start.json
python3 -B /path/to/LoomLang/reference/ocaml/linux-quickstart.py /path/to/new-build build
python3 -B /path/to/LoomLang/reference/ocaml/linux-quickstart.py /path/to/new-build run start.json ordinary
```
Build once. Finder is untrusted Python augmenting-path code; Loom checks the submitted value and cut. A returned 1 means the exact submitted flow is legal, is balanced with the indicated net value, and no feasible flow on that network has larger value. A returned 0 means this certificate did not pass; a wrong-kind input can instead yield option.0. A stop or incomplete host run is not a mathematical answer. Try changing one flow from 3 to 4 (capacity exceeded), or change the cut to 3 for the first graph (outgoing cut capacity 2+1+2=5, still valid!); choose cut 7 instead (capacity2+3=5, also valid) or 5 (capacity3+3=6, wrong). Cut containing sink, oversized cut, or nonzero balance discrepancy must reject.

A bipartite matching becomes a flow: add a source and sink, edges from source to each left vertex, from each graph left to its right, then each right to sink, all capacity1. Each matching edge carries1 together with its incident source/sink edges; maximum integral flow gives a maximum matching because capacity1 restricts each endpoint to one. The graph may repeat an edge, but endpoint bottlenecks remain. Matching checker15 avoids extra vertices/edges and checks a small matching/cover directly, so compare work and construction on identical incidence graphs rather than assume general flow is cheaper.

## Bounded measured examples (added after the frozen novice read)

Run on Linux by Dot, exact R2 source, ordinary observer: first network certificate returned 1, paid 13,279 work/845 construction; cycle-certificate returned 1, paid 15,823 work/1,028 construction. These are actual measured prices for these starts, not a universal formula or installed/native run.
