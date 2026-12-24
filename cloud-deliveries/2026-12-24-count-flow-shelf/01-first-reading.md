# First reading: the programs only

SOURCE for what the programs say, INFERENCE for the mathematics. Written from the program files alone. Before this I had seen the task, file names, the subjects of commits, and the scripts that generate the programs. No report, page, table, statement or proof of A, B or C was open. (The three commit subjects do tell something: "arbitrary runs proved", "56 exact observed panel", "4000 exact drawn pairs".)

## A, how many primes below N

**The program** (`packed`: 10 definitions, 126 sites). Bit k of one number stands for k. `all` is 2^N − 1. It starts from `all − 3`, so bits 0 and 1 are out. For p = 2, 3, 4, … while p·p < N it strikes out 2p, 3p, 4p, … . Then it counts the bits in halves: fields of 1, 2, 4, … bits are added in pairs.

**The mathematics, done by myself.**

- *From which multiple?* 2p. Right, but more than needed: a composite k = p·m with m < p was struck by a factor of m before. p·p would do.
- *Up to where?* p·p < N is just enough. A composite k < N has a least divisor q ≥ 2 with q·q ≤ k < N, so q gets its turn. Squares of primes are the tight case: for N = p² the number p² isn't asked for, and p has no turn; for N = p² + 1 it is, and p has one. With p·p ≤ N there would be one useless turn, with p·p < N − 1 a wrong answer at N = p² + 1.
- *Every p, not only primes.* A composite p strikes only numbers that are already out. Harmless, but dear.
- *Nothing prime is struck:* 2p, 3p, … are composite for p ≥ 2.
- *The row of multiples* is made by doubling: a row that is right for a span is or-ed with itself, shifted by the span, until the span is ≥ N. The bits beyond N − 1 are cut by `and`.
- *The count:* a field of h bits holds at most h, two of them at most 2h < 2^(2h). So no carry leaves a field. It stops when h ≥ N: one field is left.
- N = 0, 1, 2: `pack` gives 0 for N < 2 at once. N = 2: `all` = 3, 3 − 3 = 0, no turn, one round of counting, 0. N = 3: 1. All right.
- An input that isn't a number: `compare` gives the bare none, the last rule takes it, and the answer is `truth.0(⟨⟩)`. No loop is entered.

**The answer must mean:** for every natural N the number of primes p with p **< N**, not ≤ N. For anything else `truth.0(⟨⟩)`, which here means "not a question", not "no".

**The theorem I'd ask for:** (1) for every allowance and schedule, a run on N that ends with a value ends with that number, *prime* being the usual word; (2) such a run exists for each N, given enough allowance, else (1) could be true of nothing; (3) what happens for other inputs.

**The second program** (`trial`: 7 definitions, 65 sites). For k from 2 to N − 1 it tries p = 2, 3, … while p·p ≤ k. The bound is right: it says prime once k < p·p. Same three statements.

**Doubt before measuring:** `lt` and `eq` go through two calls and a rule each, where a `case` on `compare` is free. And "trial division" that starts at 2 for each k and tries every p is a weak rival.

## B, the largest flow

**The program** (12 definitions, 372 sites). Input ⟨n, s, t, edges, cut, v⟩, an edge being ⟨from, to, capacity, flow⟩, the cut a number whose bit i says that point i is on the source's side. It answers with the plain number 1 or 0. It asks: six fields; s, t < n and different; v is a number; the cut has no bit from n on, has s and not t; each edge has four fields, ends below n, and flow ≤ capacity; out = in at each point, but out = in + v at s and in = out + v at t; and the capacities of the edges that leave the cut add up to v.

**Yes must mean:** the numbers in the edges are a flow from s to t of value v, and no flow through the same edges has a greater value. INFERENCE: this follows since every flow is at most every cut. An edge that comes back into the cut needn't be asked about: if it carried something, v would be below the cut. Loops at a point and several edges between two points are allowed. Points on no edge are allowed.

**The theorem I'd ask for:** for every input, allowance and schedule, a yes gives the shape, the flow's rules one by one, and "≥ every other flow"; the other direction, that a right pair of flow and cut gets the yes; and that every network has such a pair is mathematics that the program doesn't need. The word *flow* must be defined so that the zero flow is one, or the maximum would be over nothing.

**Doubts:** `v = v` is a test for a number, `m = m` is always true. The program walks through all edges twice for each point, n·m steps. A yes that is a bare 1 doesn't look like the shelf's other certificates, whose yes has a name.

## C, four programs written anew

- **03:** n + (n−1) + … becomes n(n+1)/2 by one product and one shift. Same number for every n. But the shelf has 03 as *a definition that calls itself*, and the new one calls nothing of its own: it no longer shows what its page is about. For an input that isn't a number the two differ: the old one goes on without end, the new one gives a bare none.
- **08:** `mul`, `mmul`, `pow` become product, division with remainder, and halving the exponent. **The old helpers `addmod`, `mulstep`, `mmstep`, `powstep` are still in the file, called by nobody.** Apart from them and from the names of parameters it is, read side by side, the program in `reference/lean/E4-shelf/data/08-prime-proof-tree.json`, which is proved.
- **10:** `mul` becomes a product, `ladder` stays in the file unused. Apart from that it is `data/10-pell-least-solution.json`, proved too.
- **12:** three of 53 definitions: the product, the remainder, the product with remainder. To be asked: division by 0, where the old and the new helper need not agree, and what is asked of them there.

**Yes must mean** in each what it means on the shelf now, for the same inputs. **I'd ask for:** the same yes to the same inputs, for all inputs; draws can't show that.
