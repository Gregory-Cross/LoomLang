# How many colours does a graph need?
The complete graph K4 has four vertices, every pair joined. Colour vertices 0,1,2,3. This uses four colours, so four are enough. Every pair is joined, so any proper colouring must give all four distinct colours: three cannot suffice. The colouring and joined set together certify the exact number, without finding a colouring.

Give Loom [n,k,rows,colours,clique]. For K4 that is [4,4,[14,13,11,7],[0,1,2,3],[0,1,2,3]] when rows are packed bits, or give four rows as lists of four 0/1 values. For each row validate length/range, no self-join and symmetry. Then check every colour is below k, every joined pair has different colours, and the k sorted clique vertices are distinct, in range and all joined.

Answer 1 means both witnesses pass. Code 2 is malformed, 3 invalid graph, 4 invalid colouring, 5 invalid clique; the first failing phase supplies the code. A stop for insufficient grant means no answer. The odd five-cycle needs three colours but has no triangle: this particular kind of certificate cannot establish its exact number. It is a verifier, not a solver.

The bound E4 draft checker runs with an exact pair of paid work/construction costs. Packed rows and plain rows give equivalent evidence, but prices vary with the instance. “No” to witness is not “no” to graph chromatic number. The mathematical upper/lower proof passed Lean; the complete universal link to actual recursive executions is presently a hand proof, not full kernel replay.
