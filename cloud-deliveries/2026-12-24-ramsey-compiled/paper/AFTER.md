# B's theorem against the paper

[BEFORE.md](BEFORE.md) was committed before B's program and proofs were opened. SOURCE below: B's files under `proof/`, read in full except RamseyFrames and the generated program text, and rebuilt here.

**Every definition unfolded** (`proof/RamseyMath.lean`, `RamseyThreshold.lean`)

| B's word | Unfolded | A mathematician's? |
|---|---|---|
| `Graph n rs` | a list of n numbers below 2^n; digit i of row i is 0; digit j of row i = digit i of row j | yes: a simple graph on 0…n−1 |
| `permitted rs mode i j` | mode 0: joined; any other mode: not joined | yes |
| `Spoil n rs mode k xs` | xs has length k, all entries below n, and for each earlier a and later b: a < b and `permitted` | yes: k distinct points, once each, in rising order |
| `Bad n s t rs` | no `Spoil` of size s in mode 0 and none of size t in mode 1 | yes. The name is unlucky: it is the *good* graph |
| `RamseyProperty s t n` | every `Graph n rs` has one of the two | yes, for graphs written as rows |
| `IsRamseyNumber s t r` | `RamseyProperty s t r`, and for no smaller q | yes: the least such r |

**Is Ramsey's number defined as a mathematician would?** Yes, up to one step that B doesn't state: its graphs are lists of numbers, not relations.
I closed it: [Plain.lean](Plain.lean) defines the number with any symmetric relation on `Fin n` and an injective choice of points, no digits anywhere, and
proves `ramsey55 : Least 5 5 r → 43 ≤ r` from B's lemmas. It compiles with Lean 4.34.0; axioms propext, Classical.choice, Quot.sound; no `sorry`.

**Does the theorem need that the number exists?** No. It says: *if* r is the Ramsey number, then n < r. B's stronger lemma `lower_bound` says it for every order with the property.
There is no `sInf`, so no trap with an empty set. If no such number existed, the statement about r would be empty; that it exists is Ramsey's theorem, and B says so on its page but doesn't prove it.
PROPOSED: state `run_answer` with "every r with the property" in place of "every Ramsey number"; it's the lemma that B already has, and is never empty for that reason.

**What the program checks, against my list**

| My list | B |
|---|---|
| the input is a graph | yes, all of it: length, width, diagonal, symmetry; and proved for *any* input, also one that isn't made of numbers |
| each five-set, both kinds | yes, by include/skip over rising points; dead prefixes are left out, as allowed |
| s, t above 0 | yes |
| a no names real points | yes, proved: the mask is exactly that of a `Spoil` list |
| what a yes gives | `Bad` and the bound; no more is claimed |

It doesn't say, and I add: a yes with `n = 0` or small n is right and useless.

**Rebuilt here** (SOURCE, Lean 4.34.0): all of B's 18 modules that its last theorems use, over base + eight patches + the eleven Lean patches B names. All pass. `run_answer`, `typed_returns`, `logical42`
use propext, Classical.choice, Quot.sound; no `sorry`. The program in the proofs is the program that ran: my own writer
([same_program.py](../tools/same_program.py)) prints the start's program in the form of `GraphDump612.lean`, 420 lines, equal; with one `sub` changed to `add` it differs.
The rows in `Graph42.lean` are the rows of the start and those of my own graph.

**What `logical42` already gave.** The model answers yes on this very input. So the run adds no mathematics; it shows that the evaluator and the compiled program do what the model says, here.
