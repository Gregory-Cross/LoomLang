# 1. When a state of the evaluator and a state of the compiled program belong together

PROPOSED as a definition. It is read off EDITION.md (E3-a to E3-e), `a1.h` and `a1_runtime.c` at 4f07c55f. It covers edition 3 without rules.

**Words.** A *binder* is a parameter, a let or a branch. *Reference* is the name that a record prints for a value: a label, a built-in or canonical name, or `["formed",k]`. The *supplier* of a value is what the record says gave it: the payment (site, visit, ordinal, activation), or for a bare none and for a branch's variable the analysis and its visit. A *cell* is one element of the array `frame` of a C function. It is *full* if its `box` isn't null. `i` is a node of the image, and `site(i)` the place of the program that its row names. `r` is the runtime's state.

**The evaluator's state E** is
a stack of activations α₁ … α_L; the balances (W,C); counters: commits n, activations a, formed values m, and visits V(s) of each site s; the open analyses; the text T written so far; the sampled pair, if the selected event has committed.
Each activation has its definition, its number, the commit that bound its parameters, its environment η (binder ↦ value, reference, supplier, prefix when bound), and its *waiting line*: the nodes on the way from the root of its body down to the place where it works now. A waiting node keeps the operands that it has obtained, in order, each with reference and supplier.

**The compiled state K** is the C functions that are active, F₁ = `root`, F₂, …, each with its array, its `activation` record and its next line; and `r` with its tables.

**R(E,K)** holds when all of this holds:

1. **What is still to be done.** L functions are active. F_k is the body of α_k's definition, and its next line is the line that belongs to α_k's place: the lines before it are those of the tree walk up to this place, the lines after it those of the rest of the walk (`Text.value`). Each F_k with k < L stands in the call of the node where α_k waits.
2. **Values and names.** The full cells of F_k are exactly: the cell of each binder in η of α_k, and `dest` of each operand that a waiting node of α_k has obtained. They are pairwise different. Each holds a live block with the value's kind, contents, width and reference. *Nothing else is full.* (Between the payment of a call and `a1_close` the arguments are the callee's.)
3. **Who holds what.** Full cells and live tickets are in bijection, apart from `*r->result`, which is empty until the end. The ticket of a cell names that cell, its block, its generation, the number of α_k, and the supplier. For a let's variable `bound`, for a branch's variable `bound`, `origin` and `subject`, for a parameter `payer` are what E has. The owner count of a block is the number of its tickets, plus the slots of live blocks that hold it, plus one if the pool does. A block without an owner is freed, and nothing that is freed is named.
4. **Open calls and analyses.** `sets[0 … r->depth-1]` are the waiting calls, outermost first, across all α_k. Place j of a set has the ordinal of the payment of argument j if it is obtained. `subjects[0 … r->open-1]` are the analyses whose subject is running, each with activation, visit and prefix.
5. **The activations.** For each k: `number` and `bound` are those of α_k, `level` = k, `caller` = F_{k-1}, `call` is the node where α_{k-1} waits, `origin` the payment of that call. A call of itself in last place changes `number` and `bound` only.
6. **The two balances.** W = grant.W − `r->spent.w` and C = grant.C − `r->spent.c`. `r->latest` is the last debit.
7. **The counters.** `r->prefix` = n, `r->activation` = a, `r->formed` = m. For each i, `visits[first(i)]` = V(site(i)). While the event of node i is made, and for a call until its function has begun, `visits[i]` is the same number.
8. **What has been written.** The bytes accepted by the sink are T. No line is pending. `r->stop` = PAID, and `fault`, `resource` and `transport_stop` are not set. `sampled` and the sample are E's.
9. **Room.** The number of live tickets, open sets, places and subjects, and what the rest of the walk can add, fit the tables, as long as no more than 64 functions are active.

**R_stop(E,K)**, after the run has stopped: E has ended with a cut or a scheduled stop, and T has the line of the stop and one line for each open analysis; the bytes accepted are T; `r->stop` ≠ PAID and `r->cause` name the stop; 6 and 7 hold; every F_k that is still active stands at its label `stop`; each cell is full with a good ticket or empty. Only the projection is still to be written.

**R_end(E,K)**: the bytes accepted are the whole record, all cells and `*r->result` are empty, and the exit is 0.

## Why each part is there

| Left out | A wrong text that would pass |
|---|---|
| 1 | two steps exchanged |
| 2, "exactly" | a value released too early (the next `pending` list lacks it), or too late (no record shows it; the count of memory does) |
| 2, "pairwise different" | two values in one cell. The record stays right until the first is read |
| 3, supplier | a value taken from another equal value: same contents, other history |
| 5, `level` | a call in last place that takes a frame. Right for 63 turns, wrong at the 64th |
| 7, `first` | a shared operand counted as two sites. Wrong only at the second visit |
| 8, sample | wrong under one observer only |
| 9 | a table that is one too small. Wrong at one depth only |

**What R leaves free**, because no line and no count depends on it: which cell, which ticket index, the generations, the addresses, the numbers of the functions, the order in which a stop empties cells, and how much larger than needed a table is.

**64.** The evaluator has no limit for waiting calls. The compiled program stops the 65th activation with the cause `stack guard`. No state of E belongs to that stop. CONFORMANCE.md calls such a run incomplete, not wrong. The theorem says so too.
